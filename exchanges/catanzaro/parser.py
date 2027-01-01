"""Da un listino dell'olio della Calabria alle sue righe di prezzo.

Una tabella con sette voci, sempre le stesse: minimo e massimo della riunione prima, minimo e massimo
di questa, variazioni.  Il primo listino, del 26 ottobre 2023, ha una riunione sola.  Le voci con
l'acidita' stanno su due righe, con i prezzi a meta': si controlla che i nomi siano quelli attesi e si
abbinano alle righe di prezzi per ordine.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages

_PATH = ("OLIO DI OLIVA",)
_NAMES = ["OLIO EXTRAVERGINE DI OLIVA (acidità ≤ 0,4%)", "OLIO EXTRAVERGINE DI OLIVA (acidità ≤ 0,8%)",
          "OLIO EXTRAVERGINE BIOLOGICO", "OLIO DI CALABRIA IGP", "OLIO VERGINE DI OLIVA (acidità ≤ 2%)",
          "OLIO VERGINE LAMPANTE DI OLIVA (acidità max. 5%)", "OLIO DI SANSA DI OLIVA GREZZO"]
_DAY = re.compile(r"Riunione del (\d{1,2})/(\d{1,2})/(\d{4})")
_PRICE = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d{2})?")
_BLANK = re.compile(r"n\.?q\.?", re.IGNORECASE)

# Date sbagliate della riunione precedente: quella giusta e' del listino di quel giorno.
_TYPOS = {date(2024, 6, 14): date(2024, 6, 13)}


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _price(words: list[Word], name: str):
    text = "".join(w.text for w in words)
    if _BLANK.fullmatch(text):
        return None
    if not _PRICE.fullmatch(text):
        raise ValueError(f"'{name}': prezzo illeggibile {text!r}")
    return float(text.replace(".", "").replace(",", "."))


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    rows = [r for p in pages for r in p.rows()]
    days = [date(int(y), int(m), int(d)) for r in rows for d, m, y in _DAY.findall(_text(r))]
    days = [_TYPOS.get(d, d) for d in days]
    if len(days) not in (1, 2) or days != sorted(set(days)):
        raise ValueError(f"'{name}': date delle riunioni {list(map(str, days))}")
    if not name.startswith(days[-1].isoformat()):
        raise ValueError(f"'{name}': il PDF e' del {days[-1]}")

    head = next((i for i, r in enumerate(rows) if [w.text for w in r].count("prezzo") == 2 * len(days)), None)
    if head is None:
        raise ValueError(f"'{name}': testata non trovata")
    # "prezzo min." e "prezzo max." di ogni riunione, poi "min." e "max." delle variazioni.
    cols = [(a.x0 + b.x1) / 2 for a, b in zip(rows[head], rows[head][1:]) if a.text == "prezzo"]
    step = cols[1] - cols[0]
    labels: list[Word] = []
    prices = []
    for row in rows[head + 1:]:
        if re.match(r"Sa ?l", _text(row)):          # "Salva diversa indicazione", le note
            break
        labels += [w for w in row if w.x1 < cols[0] - step / 2]
        cells: list[list[Word]] = [[] for _ in cols]
        for w in row:
            i = min(range(len(cols)), key=lambda k: abs(cols[k] - w.xc))
            if abs(cols[i] - w.xc) < step / 2:
                cells[i].append(w)
        if any(cells):
            prices.append([_price(c, name) for c in cells])
    if "".join(w.text for w in labels) != "".join(_NAMES).replace(" ", ""):
        raise ValueError(f"'{name}': voci diverse dalle solite, {_text(labels)!r}")
    if len(prices) != len(_NAMES):
        raise ValueError(f"'{name}': {len(prices)} righe di prezzi per {len(_NAMES)} voci")
    prev = days[0] if len(days) == 2 else None
    entries = [Entry(1, _PATH, voce, "EUR/t", days[-1], *cells[-2:], prev, *(cells[:2] if prev else (None, None)))
               for voce, cells in zip(_NAMES, prices)]
    return FileMetadata(name, "PDF", days[-1].isocalendar()[1], days[-1]), entries


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se qualcosa non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.name)
