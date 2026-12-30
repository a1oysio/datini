"""Da un listino PDF delle Marche alle sue righe di prezzo.

Una tabella sola: nome, minimo e massimo della settimana prima, minimo e massimo di questa, e la
differenza, che non serve.  Le colonne si ricavano dai "min" e "max" della testata.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna.fetcher import MONTHS
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.marche.aliases import canonical, to_quintale

_PRICE = re.compile(r"\d+(?:\.\d{3})*,\d{2}")
# Non quotato o quotato dalla CUN; "nominale" e il mese di consegna stanno al posto del minimo.
_BLANK = re.compile(rf"n\.?q\.?|#VALORE!|CUN|-|nominale|{'|'.join(MONTHS)}", re.IGNORECASE)
# "23-dic-26", "6 MAR 2019", "4-gen-23"
_DAY = re.compile(rf"(\d{{1,2}})[- ]({'|'.join(m[:3] for m in MONTHS)})[a-z]*[- ](\d{{4}}|\d{{2}})\b", re.IGNORECASE)
_MONTHS = {m[:3]: n for m, n in MONTHS.items()}


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _days(rows: list[list[Word]]) -> list[date]:
    return [date(int(y) % 100 + 2000, _MONTHS[m.lower()], int(d))
            for r in rows for d, m, y in _DAY.findall(_text(r))]


def _pair(low, high):
    # Con un prezzo solo ("Farine di soia convenzionale") minimo e massimo coincidono.
    return (high if low is None else low), (low if high is None else high)


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    rows = [r for p in pages for r in p.rows()]
    head = next((i for i, r in enumerate(rows)
                 if [w.text.lower() for w in r].count("min") == 2 == [w.text.lower() for w in r].count("max")), None)
    if head is None:
        raise ValueError(f"'{name}': testata non trovata")
    days = sorted(_days(rows[:head]))       # il 10 luglio 2019 le due date sono scambiate, i prezzi no
    if len(days) != 2 or days[0] == days[1]:
        raise ValueError(f"'{name}': date delle colonne {list(map(str, days))}")
    prev_day, day = days
    if not name.startswith(day.isoformat()):
        raise ValueError(f"'{name}': il PDF e' del {day}")

    cols = [w.xc for w in rows[head] if w.text.lower() in ("min", "max")]
    step = cols[1] - cols[0]
    entries: dict[tuple, Entry] = {}
    for row in rows[head + 1:]:
        if _text(row).startswith("(Prezzi indicativi"):
            break
        label = [w for w in row if w.x0 < cols[0] - step / 2 and not _PRICE.fullmatch(w.text)]
        cells: list = [None] * 4
        for w in row:
            if w in label or w.xc > cols[3] + step / 2:
                continue                    # il nome, la differenza
            i = min(range(4), key=lambda k: abs(cols[k] - w.xc))
            if _PRICE.fullmatch(w.text):
                if cells[i] is not None:
                    raise ValueError(f"'{name}': due prezzi in una cella, {_text(row)!r}")
                cells[i] = float(w.text.replace(".", "").replace(",", ".")) or None
            elif not _BLANK.fullmatch(w.text):
                raise ValueError(f"'{name}': cella illeggibile {w.text!r} in {_text(row)!r}")
        text = _text(label)
        if not text:
            if any(cells):
                raise ValueError(f"'{name}': prezzi senza voce {_text(row)!r}")
            continue                        # "CUN", centrato fra le righe del grano duro
        path, voce, unit, declared = canonical(text)
        if (path, voce) in entries:
            raise ValueError(f"'{name}': voce doppia {voce!r}")
        if not declared:
            cells = [to_quintale(c) if c else None for c in cells]
        entries[path, voce] = Entry(1, path, voce, unit, day, *_pair(*cells[2:]), prev_day, *_pair(*cells[:2]))
    if not entries:
        raise ValueError(f"'{name}': nessun prezzo")
    return FileMetadata(name, "PDF", day.isocalendar()[1], day), list(entries.values())


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se qualcosa non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.name)
