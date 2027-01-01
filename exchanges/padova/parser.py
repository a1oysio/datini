"""Da un listino PDF di Padova alle sue righe di prezzo.

Una voce sta su una riga: nome, unita' (``"`` ripete quella sopra) e prezzi.  Cereali e bovini
danno il minimo e il massimo del giorno e, nelle due colonne dopo, la variazione; i vini il
minimo e il massimo della rilevazione precedente e poi quelli del giorno.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Optional

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.padova.aliases import canonical

_PRICE = re.compile(r"\d+(?:[.,]\d{1,2})?")         # anche "4.25", e interi per cereali e uve
_CELL = re.compile(r"-?\d+(?:[.,]\d+)?|n\.q\.|-+")
_NOT_QUOTED = {"n.q.", "-", ""}
_DAY = re.compile(r"\bdel (\d{1,2})/(\d{1,2})/(\d{4})", re.IGNORECASE)
_TYPOS = {"04-giu-2018": "del 04/06/2018"}
# Bovini del 7 giugno 2021: la testata e' rimasta quella del 31 maggio, prezzi e variazioni no.
_OLD_HEADER = {date(2021, 6, 7): date(2021, 5, 31)}

UNITS = {"t": "EUR/t", "kg": "EUR/kg", "litro": "EUR/L", "ettogrado": "EUR/grado-hL",
         "100 kg": "EUR/100kg", "gr. Brix x 0,6": "EUR/grado-100kg"}
# Distanza fra l'inizio dell'unita' e il centro della prima colonna di prezzo: serve a non
# prendere per unita' il "kg" di "Vitelli Limousine 350 kg".
_UNIT_ZONE = {"cereali": 42, "bovini": 50, "vini": 88}

# Le intestazioni, con il percorso a cui portano; il resto della riga sono condizioni di vendita.
_BOVINI = "Bestiame bovino"
HEADINGS = {
    "cereali": {
        "Frumenti teneri nazionali": ("Cereali", "Frumenti teneri nazionali"),
        "Frumenti esteri": ("Cereali", "Frumenti esteri"),
        "Granoni nazionali": ("Cereali", "Granoni (mais) nazionali"),
        "Granoni esteri": ("Cereali", "Granoni (mais) esteri"),
        "Altri cereali": ("Cereali", "Altri cereali"),
        "Prodotti del grano tenero": ("Prodotti della macinazione", "Prodotti del grano tenero"),
        "Prodotti del granoturco": ("Prodotti della macinazione", "Prodotti del granoturco"),
        "Semi oleosi e proteici": ("Materie prime per mangimifici", "Semi oleosi e proteici"),
    },
    "vini": {"Uve": ("Uve",), "Vini": ("Vini",)},
    "bovini": {
        "Vitelloni Maschi:": (_BOVINI, "Da macello", "Vitelloni maschi"),
        "Vitelloni Femmine:": (_BOVINI, "Da macello", "Vitelloni femmine"),
        "Vitelli:": (_BOVINI, "Da macello", "Vitelli (carne bianca)"),
        "Vitelli (carne bianca):": (_BOVINI, "Da macello", "Vitelli (carne bianca)"),
        "Vacche:": (_BOVINI, "Da macello", "Vacche"),
        "Vitelli maschi:": (_BOVINI, "Da ristallo", "Vitelli maschi"),
        "Vitelli femmine:": (_BOVINI, "Da ristallo", "Vitelli femmine"),
        "Vitelli maschi da latte": (_BOVINI, "Da ristallo", "Vitelli maschi da latte"),
        "Vitelli femmine da latte": (_BOVINI, "Da ristallo", "Vitelli femmine da latte"),
        "Vitelli baliotti": (_BOVINI, "Da ristallo", "Vitelli baliotti"),
        "Vitelli bagliotti": (_BOVINI, "Da ristallo", "Vitelli baliotti"),
    },
}
# Nelle settimane in cui il listino ha due annate, la seconda; quando la vecchia esce, la nuova
# prende il suo posto in "Vini".
NEW_WINE = ("Vini", "Nuova annata")
# Testate, condizioni di vendita e note.
_TEXT = re.compile(
    r"Rilevazione prezzi|Variazione$|Minimo|Massimo$|EURO|Pag\. \d|COMPARTO |BESTIAME BOVINO$|[AB]\) DA |Produzione \d{4}$|"
    r"(?:ALTRI )?CEREALI$|GRANONI \(MAIS\)$|PRODOTTI (?:MACINAZIONE|GRANOTURCO)$|MATERIE PRIME|N\.B\.?:|\(\*\) |"
    r"\(?merce |I prezzi \(euro|sistema di rilevazione|\"n\.q\.\"|il prezzo\.|variazione è|venditore\)|magazzino venditore|"
    r"merci di importazione|ai sensi dei|a gradi|superiore a gradi|sono escluse|escluse IVA|IVA e provv|sono verificate|"
    r"verificate|condizioni per|l'impossibilità|web, arrot|arrotondata|(?:multiplo )?di 5 centesimi|multiplo di|più prossimo",
    re.IGNORECASE)


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _days(row: list[Word]) -> list[date]:
    text = _text(row)
    for wrong, right in _TYPOS.items():
        text = text.replace(wrong, right)
    return [date(int(y), int(m), int(d)) for d, m, y in _DAY.findall(text)]


def _heading(text: str, category: str) -> Optional[tuple[str, ...]]:
    for start, path in HEADINGS[category].items():
        if text == start or category != "vini" and text.startswith(start) and not text[len(start)].isalnum():
            return path
    return None


def _value(cells: list[Word], where: str) -> Optional[float]:
    text = "".join(w.text for w in cells)
    if text in _NOT_QUOTED:
        return None
    if not _PRICE.fullmatch(text):
        raise ValueError(f"{where}: prezzo illeggibile {text!r}")
    return float(text.replace(",", "."))


def parse_pages(pages: list[Page], category: str, name: str) -> tuple[FileMetadata, list[Entry]]:
    day = date.fromisoformat(name[:10])
    found: dict[tuple, Entry] = {}
    path, unit, wine = None, None, None
    days: list[date] = []
    cols: list[float] = []
    for page in pages:
        if {w.text for w in page.words if w.text.isalpha()} <= {"EURO", "Massimo", "Variazione"}:
            continue                    # il 23 maggio 2022 l'ultima colonna dei bovini, da sola
        if any(w.text == "Minimo" for w in page.words):
            days, cols = [], []         # altrimenti la pagina continua la tabella di quella prima
        for row in page.rows():
            text = _text(row)
            where = f"'{name}', pagina {page.number}, {text!r}"
            if text in ("NOTE", "UVE - VINI"):
                break
            if not cols:
                days += _days(row)
                if "Minimo" in text:
                    cols = [w.xc for w in row if w.text in ("Minimo", "Massimo")]
                    pairs = 2 if category == "vini" and len(cols) == 4 else 1
                    if len(days) != pairs or days[-1] not in (day, _OLD_HEADER.get(day)):
                        raise ValueError(f"'{name}', pagina {page.number}: il PDF e' del {', '.join(map(str, days)) or '?'}")
                continue
            cells = [w for w in row if w.x0 > cols[0] - 25 and _CELL.fullmatch(w.text)]
            left = [w for w in row if w not in cells]
            label = _text(left)
            if _heading(label, category):       # il 25 marzo 2024 "Vacche:" ha due variazioni accanto
                path = _heading(label, category)
                continue
            vintage = re.fullmatch(r"Produzione (\d{4})", text)
            if vintage and path == ("Vini",):
                # Fra settembre e novembre ci sono due tabelle: l'annata in corso e, dopo, la nuova.
                if wine and vintage[1] > wine:
                    path = NEW_WINE
                wine = wine or vintage[1]
            if _TEXT.match(text) or _days(row):
                continue

            zone = cols[0] - _UNIT_ZONE[category]
            mark = _text([w for w in left if w.x0 > zone])
            if not left:                        # le variazioni accanto a "Vacche:", una riga sotto
                if any(w.x0 < (cols[1] + cols[2]) / 2 for w in cells):
                    raise ValueError(f"{where}: prezzi senza nome")
                continue
            # Il 6 novembre 2026 una voce ha l'unita' ma nessun prezzo: non quotata.
            if not cells and mark != '"':
                raise ValueError(f"{where}: riga non riconosciuta")
            if mark not in ('"', ""):           # una riga sola, nei bovini, e' senza virgolette
                unit = UNITS.get(mark)
            if path is None or unit is None:
                raise ValueError(f"{where}: categoria o unita' sconosciuta")
            values: list[list[Word]] = [[] for _ in cols]
            for w in cells:
                values[min(range(len(cols)), key=lambda k: abs(cols[k] - w.xc))].append(w)
            prices = [_value(v, where) for v in (values if category == "vini" else values[:2])]
            label = canonical(path[0], _text([w for w in left if w.x0 <= zone]), unit)
            key = (path, label)
            if key in found:
                raise ValueError(f"{where}: voce doppia {label!r}")
            before = prices[:2] if len(prices) == 4 else [None, None]
            found[key] = Entry(page.number, path, label, unit, day, *prices[-2:],
                               days[0] if len(days) == 2 else None, *before)
    if not found:
        raise ValueError(f"'{name}': nessun prezzo")
    return FileMetadata(name, "PDF", int(re.search(r"_n(\d+)", name)[1]), day), list(found.values())


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino, ``<listino>/<data>_n<settimana>.pdf``.  Solleva ValueError se qualcosa
    non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.parent.name, path.name)
