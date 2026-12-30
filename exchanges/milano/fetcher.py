"""Scarica i listini settimanali dell'Associazione Granaria di Milano.

Il sito e' un WordPress: l'elenco dei file caricati si legge dalla sua interfaccia
pubblica, senza interpretare pagine.  Parte pero' dal 31 marzo 2026, quando il sito
e' stato rifatto.  I PDF di prima sono ancora al loro posto, a indirizzi regolari:
per ricostruire lo storico si provano i martedi', uno per uno.

Il sito blocca per un paio d'ore chi chiede troppi indirizzi che non esistono (503,
successo il 2026-12-30): non accorciare le pause.  I file gia' scaricati non si richiedono.

    python -m exchanges.milano.fetcher --dest data/milano
"""
from __future__ import annotations

import argparse
import re
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch

# shortcut: i 100 file piu' recenti, due anni di listini; bastano per aggiornare, ma
# dal 2028 una ricostruzione da zero dovra' leggere anche le pagine dopo (&page=2).
INDEX_URL = ("https://www.granariamilano.it/wp-json/wp/v2/media"
             "?search=quotazione-AGMI&per_page=100&_fields=id,source_url")
_OLD = "https://www.granariamilano.it/wp-content/uploads/{d:%Y/%m}/quotazione-AGMI-{d:%Y%m%d}{n}.pdf"
FIRST = date(2024, 1, 2)
_NAME = re.compile(r"/quotazione-AGMI-(\d{8})(?:-\d+)?\.pdf$", re.IGNORECASE)


def _bulletin(day: date, url: str) -> Bulletin:
    # Il listino non ha un numero ma riporta la settimana dell'anno.
    return Bulletin(day.isocalendar()[1], day, url)


def parse_index(media: list[dict]) -> list[Bulletin]:
    """I listini fra i file caricati, dal piu' vecchio.  Un listino corretto si ricarica
    con un nome nuovo ("…-1.pdf"): vale l'ultimo caricato."""
    found = {}
    for item in sorted(media, key=lambda m: m["id"]):
        m = _NAME.search(item["source_url"])
        if m:
            day = datetime.strptime(m[1], "%Y%m%d").date()
            found[day] = _bulletin(day, item["source_url"])
    return [found[d] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0) -> list[Bulletin]:
    resp = requests.get(INDEX_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return parse_index(resp.json())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=3.0)
    args = ap.parse_args()

    listed = list_bulletins()
    # Per settimana, gli indirizzi da provare: prima l'eventuale versione corretta.
    todo = [[b] for b in listed]
    day = FIRST
    while day < listed[0].date:
        todo.append([_bulletin(day, _OLD.format(d=day, n=n)) for n in ("-1", "")])
        day += timedelta(7)
    got, missing = 0, []
    for candidates in sorted(todo, key=lambda c: c[0].date):
        for b in candidates:
            status, path = fetch(b, args.dest)
            if status not in (200, 404):
                print(f"  ! {b.date}: stato {status}  {b.url}")
                return 1
            if path:
                got += 1
                break
            time.sleep(args.sleep)
        else:
            missing.append(b.date.isoformat())
    print(f"  listini: {got}; settimane senza listino: {', '.join(missing) or 'nessuno'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
