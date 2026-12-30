"""Scarica i listini settimanali della Borsa Merci di Perugia.

Il sito e' un Plone: ``/++api++/`` davanti all'indirizzo della pagina restituisce l'elenco in
JSON.  Online restano solo gli ultimi due anni: i PDF gia' scaricati vanno tenuti.

    python -m exchanges.perugia.fetcher --dest data/perugia
"""
from __future__ import annotations

import re
import sys
from datetime import date
from urllib.parse import urlsplit

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch
from exchanges.perugia import SOURCE_URL
from exchanges.portale import fetcher as portale

_SITE = "https://www.umbria.camcom.it"
# "n. 23 del 23 giugno 2026", "n.14 dell'8 aprile 2025", "n. 44 del 1° dicembre 2026"
_TITLE = re.compile(rf"n\. ?(\d+) del\D{{1,3}}(\d{{1,2}})°? ({'|'.join(portale._MONTHS)})(?: (20\d\d))?", re.IGNORECASE)


def parse_index(items: list[dict]) -> list[Bulletin]:
    """I listini dell'elenco, dal piu' vecchio.  Un titolo senza anno ("n. 6 del 17 febbraio")
    ha quello del listino dopo: l'elenco va dal piu' recente."""
    out, year = [], None
    for item in items:
        if not item["title"].lower().startswith("listino"):
            continue            # la cartella "Multimedia"
        m = _TITLE.search(item["title"])
        if not m or not (m[4] or year):
            raise ValueError(f"titolo non riconosciuto: {item['title']!r}")
        year = int(m[4] or year)
        day = date(year, portale._MONTHS.index(m[3].lower()) + 1, int(m[2]))
        path = urlsplit(item["@id"]).path.replace("/++api++", "")
        out.append(Bulletin(int(m[1]), day, f"{_SITE}{path}/@@download/file_principale"))
    return sorted(out, key=lambda b: b.date)


def list_bulletins(timeout: float = 60.0) -> list[Bulletin]:
    resp = requests.get(SOURCE_URL.replace(_SITE, _SITE + "/++api++"),
                        headers={**_HEADERS, "Accept": "application/json"}, timeout=timeout)
    resp.raise_for_status()
    body = resp.json()
    if body.get("items_total", 0) > len(body["items"]):
        raise ValueError("l'elenco e' diventato a piu' pagine")
    return parse_index(body["items"])


def main() -> int:
    import argparse
    import time
    from pathlib import Path
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=0.5)
    args = ap.parse_args()
    failed = 0
    for b in list_bulletins():
        if (args.dest / str(b.date.year) / b.filename).exists():
            continue
        status, path = fetch(b, args.dest)
        if path is None:
            failed += 1
            print(f"  ! {b.date} n. {b.number}: stato {status}  {b.url}", file=sys.stderr)
        time.sleep(args.sleep)
    print(f"  non scaricati: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
