"""Lettura dei CSV del portale.

Le prime righe sono titolo e data; poi, per ogni gruppo di prodotti, una testata che
dice che cosa c'e' nelle colonne.  Le colonne cambiano da una categoria all'altra (codice
di riga, unita' di misura, IVA, osservazioni, rilevazione precedente), quindi si leggono
sempre dalla testata del gruppo::

    ;ORZO;Unita' di misura;Prezzo minimo;Prezzo massimo;Prezzo minimo;Prezzo massimo;IVA;
    Granoturco  [Euro/t];PREZZO_MIN;PREZZO_MAX;PREZZO_MIN;PREZZO_MAX;

Con quattro prezzi i primi due sono della rilevazione precedente; con uno solo minimo e
massimo coincidono.
"""
from __future__ import annotations

import csv
import html
import re
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Optional

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.portale.fetcher import title_date

_PRICE = re.compile(r"min|max|mass|medio|marchiato|^euro$|^prezzo$|^d?a euro$", re.IGNORECASE)
_MISURA = re.compile(r"unit\S* (?:di )?misura", re.IGNORECASE)
_DAY = re.compile(r"rilevazione (\d{2})/(\d{2})/(\d{4})", re.IGNORECASE)
_NUMBER = re.compile(r"(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?")
_BRACKET = re.compile(r"(?:euro|€|\?)\s*/\s*(100 ?kg|cad|kg|t|l)\b", re.IGNORECASE)

_UNITS = {"t": "EUR/t", "al kg": "EUR/kg", "kg": "EUR/kg", "100 kg": "EUR/100kg",
          "100kg": "EUR/100kg", "capo": "EUR/pz", "cad": "EUR/pz", "l": "EUR/L",
          "q (100 kg)": "EUR/100kg", "q (100kg)": "EUR/100kg",
          "100 kg/gr": "EUR/grado-100kg", "100 kg/g": "EUR/grado-100kg", "ettolitro": "EUR/hL",
          "100 pezzi": "EUR/100pz", "ettogrado": "EUR/grado-hL",
          # Nocciole: euro al quintale per ogni punto di resa in sgusciato.
          "punto resa": "EUR/punto-100kg"}


def unit_of(text: str) -> str:
    # "?/l": il portale scrive "?" al posto dell'euro.
    text = " ".join(text.lower().replace(".", "").split()).removeprefix("?/")
    return _UNITS.get(text, "unknown")


def _clean(cell: str) -> str:
    # "Da macello finiti\"\"", "Varieta' &gt;80": virgolette ed entita' lasciate dal portale.
    return " ".join(html.unescape(cell).replace('"', " ").split())


def _price(cell: str, where: str) -> Optional[float]:
    if _NUMBER.fullmatch(cell):
        return float(cell.replace(".", "").replace(",", ".")) or None
    # "-9,99" e simili sono segnaposto della fonte, non prezzi.
    if cell.lower().rstrip(".") in ("", "-", "n.q", "nq") or re.fullmatch(r"-[\d.,]+", cell):
        return None
    raise ValueError(f"{where}: prezzo illeggibile {cell!r}")


def read_rows(path: Path) -> list[list[str]]:
    text = path.read_bytes().decode("cp1252", "replace")
    # Una virgoletta mai chiusa (Cuneo, uve del 2026) si porterebbe via le righe seguenti:
    # le celle non vanno mai a capo, quindi in quelle righe le virgolette si tolgono.
    lines = [x.replace('"', "") if x.count('"') % 2 else x for x in text.splitlines()]
    return [[_clean(c) for c in row] for row in csv.reader(lines, delimiter=";")]


def _header(row: list[str]) -> Optional[tuple[int, Optional[int], list[int]]]:
    """``(colonna del nome, colonna dell'unita', colonne dei prezzi)`` di una testata."""
    unit = next((i for i, c in enumerate(row) if _MISURA.fullmatch(c)), None)
    if unit is None and "PREZZO_MIN" not in row:
        return None
    name = 0 if unit is None else unit - 1
    return name, unit, [i for i, c in enumerate(row) if i > name and i != unit and _PRICE.search(c)]


def parse_file(path: Path, exchange: ModuleType, canonical) -> tuple[FileMetadata, list[Entry]]:
    """I prezzi di un CSV.  ``canonical(categoria, gruppo, nome, nota)`` restituisce gruppo e nome
    nella dicitura della borsa, o None per una riga da non tenere.  ``nota`` e' la colonna
    Osservazioni, che a volte e' la sola differenza fra due righe ("Rinfusa", "Sacco merce")."""
    category = path.parent.name
    rows = read_rows(path)
    if len(rows) < 3:
        raise ValueError(f"'{path.name}': CSV vuoto")
    day = title_date(rows[1][0])
    days = [date(int(y), int(m), int(d)) for r in rows[2:8] for c in r for d, m, y in _DAY.findall(c)]
    prev_day = days[0] if len(days) == 2 else None

    entries: list[Entry] = []
    group, sub, head = "", "", None
    section = ""    # "BLU BELGA": vale per tutte le testate che seguono, solo in SECTIONS
    title = ""      # l'ultimo titolo senza prezzi, "Cat. A - Animali maschi interi"
    for row in rows[2:]:
        found = _header(row)
        if found:
            head, group, sub = found, row[found[0]], ""
            # Le carcasse: sotto ogni categoria un'altra testata, con il codice "O5010".
            if re.fullmatch(r"O\d{4}", group):
                group = title
            title = group
            if len(head[2]) not in (1, 2, 4):
                raise ValueError(f"'{path.name}', {group!r}: {len(head[2])} colonne di prezzo")
            continue
        if head is None or sum(map(bool, row)) == 1:
            title = next(filter(None, row), title)
            # Tre celle (";LIMOUSINE;") invece delle sei di un titolo interno (";LIMOUSINE;;;;").
            if len(row) == 3 and row[1] and category in getattr(exchange, "SECTIONS", ()):
                section, head = row[1], None
                continue
        if head is None:
            continue
        name_col, unit_col, cols = head
        name = row[name_col] if len(row) > name_col else ""
        if not name:
            continue
        # Un titolo interno ("Vitelloni:") ha solo il nome, e meno celle.
        if len(row) <= max(cols) or (unit_col is not None and not any(row[unit_col:max(cols) + 1])):
            sub = name.rstrip(" :")
            continue
        where = f"'{category}/{path.name}', {name!r}"
        prices = [_price(row[c], where) for c in cols]
        if len(prices) == 1:
            prices *= 2
        low, high = prices[-2:]
        prev = prices[:2] if len(prices) == 4 else (None, None)
        unit = unit_of(row[unit_col]) if unit_col is not None else "unknown"
        if "punto resa" in name.lower():
            unit = "EUR/punto-100kg"
        if unit == "unknown":
            m = _BRACKET.search(group) or _BRACKET.search(rows[0][0])
            unit = unit_of(m[1]) if m else exchange.UNITS.get(category, "unknown")
        # L'annata di un vino sta in una colonna sua, dopo i prezzi.
        after = row[max(cols) + 1] if len(row) > max(cols) + 1 else ""
        if re.fullmatch(r"(?:19|20)\d\d", after):
            name = f"{name} {after}"
        note = row[max(cols) + 2] if len(row) > max(cols) + 2 else ""
        fixed = canonical(category, " > ".join(filter(None, (section, group, sub))), name, note)
        if fixed is None:
            continue
        entries.append(Entry(0, tuple(filter(None, (exchange.ROOTS.get(category, "") + " > " + fixed[0]).split(" > "))),
                             fixed[1], unit, day, low, high, prev_day, *prev))
    if not entries:
        raise ValueError(f"'{path.name}': nessun prodotto")
    return FileMetadata(path.name, "CSV", int(path.stem.split("_n")[1]), day), entries
