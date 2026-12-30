"""Indice e download dei listini PDF della Borsa Merci di Bari.

Quattro listini a settimana, ognuno con una pagina per anno che elenca i suoi PDF.  I file
finiscono in ``<archivio>/<listino>/<data>_n<settimana>.pdf``: il nome della cartella dice
al parser quale listino e', la data viene dal nome del file.

    python -m exchanges.bari.fetcher --dest data/bari
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional

import requests

from exchanges.bari import FIRST_YEAR, LISTS
from exchanges.bologna.fetcher import _HEADERS
from exchanges.portale import fetcher as portale

_LINK = re.compile(r"//www\.ba\.camcom\.it(/articoli/allegato/[^\"]+\.pdf)")
# Nella pagina dell'ortofrutta, ma dentro c'e' il listino dei cereali dello stesso giorno.
_WRONG = {("ortofrutta-e-mandorle", date(2025, 4, 15))}
_MONTHS = [m[:3] for m in portale._MONTHS]
# "13.01.2026", "11-08-2020", "09.08.22", "02aprile2020", "11agosto22"
_DATE = re.compile(r"(\d{2})[.-]?(\d{2}|[a-z]{4,9})[.-]?(20\d{2}|\d{2})(?!\d)")


@dataclass(frozen=True)
class Bulletin:
    date: date
    category: str
    url: str

    @property
    def number(self) -> int:
        # I listini non hanno un numero: vale la settimana dell'anno.
        return self.date.isocalendar()[1]

    @property
    def filename(self) -> str:
        return f"{self.category}/{self.date}_n{self.number:02d}.pdf"


def name_date(url: str) -> Optional[date]:
    m = _DATE.search(url.rsplit("/", 1)[-1])
    if not m:
        return None
    month = int(m[2]) if m[2].isdigit() else _MONTHS.index(m[2][:3]) + 1
    return date(2000 + int(m[3][-2:]), month, int(m[1]))


def parse_index(page: str, category: str) -> list[Bulletin]:
    """I listini di una pagina, dal piu' vecchio.  Uno senza data nel nome e' un errore: a
    saltarlo resterebbe un buco muto."""
    found = {}
    for path in _LINK.findall(page):
        day = name_date(path)
        if day is None:
            raise ValueError(f"data non trovata nel nome {path!r}")
        if (category, day) not in _WRONG:
            found[day] = Bulletin(day, category, "https://www.ba.camcom.it" + path)
    return [found[d] for d in sorted(found)]


def list_bulletins(first_year: Optional[int] = None, timeout: float = 60.0,
                   sleep: float = 0.5) -> list[Bulletin]:
    """I listini dall'anno dato, o dall'anno scorso, dal piu' vecchio."""
    this_year = date.today().year
    out = {}
    for year in range(first_year or this_year - 1, this_year + 1):
        for category in LISTS:
            url = f"https://www.ba.camcom.it/info/listino-{category}-{year}"
            resp = requests.get(url, headers=_HEADERS, timeout=timeout)
            resp.raise_for_status()
            found = parse_index(resp.text, category)
            # A inizio gennaio la pagina dell'anno nuovo non c'e' ancora.
            if not found and year < this_year:
                raise ValueError(f"nessun listino in {url}: la pagina e' cambiata?")
            out.update({(b.date, b.category): b for b in found})
            time.sleep(sleep)
    return [out[k] for k in sorted(out)]


def fetch(b: Bulletin, dest: Path, overwrite: bool = False, timeout: float = 60.0):
    """``(stato, percorso)``; percorso None se il listino non e' arrivato."""
    out = dest / b.filename
    if out.exists() and not overwrite:
        return 200, out
    try:
        resp = requests.get(b.url, headers=_HEADERS, timeout=timeout)
    except requests.RequestException:
        return 0, None
    if resp.status_code != 200 or not resp.content.startswith(b"%PDF"):
        return resp.status_code, None
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(resp.content)
    return 200, out


if __name__ == "__main__":
    raise SystemExit(portale.main(lambda: list_bulletins(FIRST_YEAR), __doc__))
