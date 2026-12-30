"""Da un listino PDF della CUN del grano duro alle sue righe di prezzo.

Una pagina, quattro zone numerate ("1. FRUMENTO DURO PRODUZIONE NORD ITALIA") con le
loro qualita' ("1.1. Fino alto proteico (prot.15% min-…)"), e a destra minimo e massimo
della riunione precedente, della corrente e le variazioni, che si scartano.

* **Ogni prezzo va alla voce numerata piu' vicina in verticale**, non a quella sulla
  stessa riga: dove le specifiche vanno a capo il prezzo e' centrato sul blocco e cade
  sotto il nome.  La scala della pagina cambia da un PDF all'altro (595 punti o 3221),
  quindi le distanze si misurano sul passo fra le voci, mai in punti.
* **"Non Formulato"** e' un prezzo assente.  Sta su due righe, a cavallo del nome.
* **Il nome e' la sola qualita'** ("Fino proteico").  Le specifiche fra parentesi sono
  state ritoccate nelle prime riunioni e scritte in modi diversi: metterle nel nome
  spezzerebbe la serie di quella che per la CUN e' la stessa voce.
* Il primo listino ha la sola riunione corrente: due colonne invece di sei.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Optional

from exchanges import FileMetadata
from exchanges.bologna.fetcher import _month
from exchanges.bologna.layouts.base import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.bologna.table import parse_number

_ZONE = re.compile(r"^\d\.\s+FRUMENTO DURO PRODUZIONE\s+(NORD|CENTRO|SUD|ISOLE)\b")
_ITEM = re.compile(r"^\d\.\d\.?\s+([^(]+)")
_DAY = re.compile(r"\b(\d{1,2})°?\s+([a-zà]+)\s+(20\d{2})\b", re.IGNORECASE)
_PRICE = re.compile(r"^\d[\d.]*,\d{2}$")
_ZONES = {"NORD": "Nord Italia", "CENTRO": "Centro Italia", "SUD": "Sud Italia", "ISOLE": "Isole"}


def _days(text: str) -> list[date]:
    return [date(int(y), _month(m), int(d)) for d, m, y in _DAY.findall(text) if _month(m)]


def _text(row: list[Word]) -> str:
    return " ".join(w.text for w in row)


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se non trova data, colonne o voci, se le
    colonne dicono un'altra riunione o se un prezzo resta senza posto."""
    return parse_pages(read_pages(path), path.name)


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    """Come ``parse_file``, dalle pagine gia' estratte."""
    for page in pages:
        rows = page.rows()
        head = next((i for i, r in enumerate(rows)
                     if [w.text.lower() for w in r][:2] == ["min", "max"]), None)
        if head is not None:
            return _read(page, rows, head, name)
    raise ValueError(f"'{name}': testata Min/Max non trovata")


def _read(page: Page, rows: list[list[Word]], head: int, name: str
          ) -> tuple[FileMetadata, list[Entry]]:
    issue = next((d[0] for d in map(_days, map(_text, rows[:head])) if d), None)
    # Le date delle colonne: la riga con una data piu' vicina alla testata.
    days = next((d for d in map(_days, map(_text, reversed(rows[:head]))) if d), [])
    cols = [w.xc for w in rows[head]]
    if issue is None or len(cols) not in (2, 6) or len(days) != min(len(cols) // 2, 2):
        raise ValueError(f"'{name}': date o colonne non riconosciute")
    if days[-1] != issue:
        raise ValueError(f"'{name}' e' del {issue} ma le colonne dicono {days[-1]}")

    zone = ""
    items: list[tuple[float, str, str]] = []        # ordinata, zona, qualita'
    left = cols[0] - (cols[1] - cols[0]) / 2
    for row in rows[head + 1:]:
        text = _text([w for w in row if w.x0 < left])
        z, item = _ZONE.match(text), _ITEM.match(text)
        if z:
            zone = _ZONES[z[1]]
        elif item and zone:
            items.append((row[0].y, zone, item[1].strip()))
    if len(set(items)) < 2 or len({i[1:] for i in items}) < len(items):
        raise ValueError(f"'{name}': voci mancanti o doppie")
    step = min(b[0] - a[0] for a, b in zip(items, items[1:]))

    cells: dict[tuple[int, int], float] = {}
    for w in (w for row in rows[head + 1:] for w in row if w.x0 > left and _PRICE.match(w.text)):
        col = min(range(len(cols)), key=lambda i: abs(w.xc - cols[i]))
        i = min(range(len(items)), key=lambda i: abs(w.y - items[i][0]))
        if col >= 4:
            continue                                # variazione
        if abs(w.y - items[i][0]) > step / 2 or (i, col) in cells:
            raise ValueError(f"'{name}': il prezzo {w.text} non ha una voce sua")
        cells[i, col] = parse_number(w.text) or None

    previous: Optional[date] = days[0] if len(days) == 2 else None
    first = 0 if previous is None else 2            # dove comincia la riunione corrente
    entries = [
        Entry(page.number, ("FRUMENTO DURO", zone), quality, "EUR/t",
              issue, cells.get((i, first)), cells.get((i, first + 1)),
              previous, *((cells.get((i, 0)), cells.get((i, 1))) if previous else (None, None)))
        for i, (_, zone, quality) in enumerate(items)]
    return FileMetadata(name, "PDF", issue.isocalendar()[1], issue), entries
