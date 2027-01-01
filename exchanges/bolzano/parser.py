"""Da un listino mensile di Bolzano alle sue righe di prezzo.

Ogni voce ha una riga col codice ("1.4.5.110"), una col nome, l'unita', minimo, massimo e media, e
a volte il seguito del nome sotto.  Il codice dice in che sezione sta la voce.  A sinistra il PDF ha
anche i numeri di riga del foglio di partenza ("###" se non ci stanno), che si scartano.

I listini di marzo e maggio 2026 hanno di testo solo quei numeri, il resto e' disegnato: la pipeline
li salta con un avviso.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.bolzano.fetcher import month_end

_ISSUE = re.compile(r"\bN\. ?(\d{1,2})/(\d{4})\b")
_CODE = re.compile(r"(\d)\.(\d)\.(\d)\.\d{3}")
_SECTION = re.compile(r"\d(?:\.\d){0,2}")
_PRICE = re.compile(r"\d+(?:\.\d{3})*,\d{2}")
# Testata, pie' di pagina e un avviso: non sono voci ne' seguito di un nome.
_NOTE = re.compile(r"Variazione rispetto|^Unità di$|^Codice e denominazione|^misura$|IRE Listino prezzi|^A partire dal ")
_MARGIN = 34        # a sinistra di qui ci sono solo i numeri di riga

# Unita' del listino -> unita' del dataset, e che cosa aggiungere al nome perche' "al pezzo" sia chiaro.
_UNITS = {"kg": ("EUR/kg", ""), "l": ("EUR/L", ""), "q.le": ("EUR/100kg", ""), "t": ("EUR/t", ""),
          "m3": ("EUR/m3", ""), "mst": ("EUR/mst", ""), "0,75 l": ("EUR/pz", ", bottiglia da 0,75 l"),
          "cassa": ("EUR/pz", ", cassa"), "Sacco": ("EUR/pz", ", sacco"),
          "": ("EUR/mst", "")}      # la segatura: casella vuota dal febbraio 2025, prima era mst


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _price(text: str, name: str):
    if text == "-":
        return None
    if not _PRICE.fullmatch(text):
        raise ValueError(f"'{name}': prezzo illeggibile {text!r}")
    return float(text.replace(".", "").replace(",", ".")) or None


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    issue = _ISSUE.search(" ".join(_text(r) for p in pages[:1] for r in p.rows()))
    if not issue:
        raise ValueError(f"'{name}': numero del listino non trovato")
    number, day = int(issue[1]), month_end(int(issue[2]), int(issue[1]))
    if not name.startswith(day.isoformat()):
        raise ValueError(f"'{name}': il PDF e' di {number}/{issue[2]}")

    sections: dict[str, str] = {}
    found: list[list] = []          # sezione, nome, unita', minimo, massimo
    code = None                     # il codice che aspetta la sua riga, a volte in cima alla pagina dopo
    cols: list[float] = []          # dove cominciano unita', minimo, massimo, media e variazioni
    for page in pages[2:]:          # prima ci sono copertina e avvertenze
        last = None                 # la voce che puo' continuare sotto
        for row in page.rows():
            row = [w for w in row if w.x1 > _MARGIN or not re.fullmatch(r"\d+|#+", w.text)]
            if not row:
                continue
            text, first = _text(row), row[0].text
            if _NOTE.search(text):
                continue
            if _CODE.fullmatch(first):
                if code:
                    raise ValueError(f"'{name}': {code} senza prezzi")
                code, last = first, None
            elif "minimo" in text and "massimo" in text:
                x = {w.text: w for w in row}
                step = x["massimo"].xc - x["minimo"].xc
                cols = [x["minimo"].xc - 1.5 * step, *(x[k].xc - step / 2 for k in ("minimo", "massimo", "media")),
                        x["media"].xc + step / 2]
            elif code and cols:
                cells: list[list[Word]] = [[] for _ in range(6)]
                for w in row:
                    cells[sum(w.xc > c for c in cols)].append(w)
                voce, unit, low, high, mean, _ = map(_text, cells)
                if not voce or unit not in _UNITS:
                    raise ValueError(f"'{name}': voce o unita' illeggibile {text!r}")
                last = [code, voce, unit, _price(low, name), _price(high, name)]
                if (low == "-") != (mean == "-"):
                    raise ValueError(f"'{name}': prezzi incompleti {text!r}")
                found.append(last)
                code = None
            elif _SECTION.fullmatch(first) and len(row) > 1:
                sections[first], last = _text(row[1:]), None
            elif _PRICE.search(text):
                raise ValueError(f"'{name}': prezzi senza codice {text!r}")
            elif last:
                last[1] += " " + text
    if code:
        raise ValueError(f"'{name}': {code} senza prezzi")
    if not found:
        raise ValueError(f"'{name}': nessun prezzo")

    entries: dict[tuple, Entry] = {}
    for code, voce, unit, low, high in found:
        a, b, c = _CODE.fullmatch(code).groups()
        try:
            levels = [sections[a], sections[f"{a}.{b}"], sections[f"{a}.{b}.{c}"]]
        except KeyError as exc:
            raise ValueError(f"'{name}': sezione {exc} non trovata per {code}") from exc
        path = tuple(dict.fromkeys(levels))         # "Sementi > Sementi" e' un livello solo
        unit, note = _UNITS[unit]
        voce += note
        if (path, voce) in entries:
            raise ValueError(f"'{name}': voce doppia {voce!r}")
        entries[path, voce] = Entry(1, path, voce, unit, day, low, high, None, None, None)
    return FileMetadata(name, "PDF", number, day), list(entries.values())


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se qualcosa non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.name)
