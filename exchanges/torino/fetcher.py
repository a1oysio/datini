"""Scarica i listini settimanali della Borsa Merci di Torino (CCIAA di Torino).

L'elenco e' una sola pagina statica, senza paginazione, che riporta tutti i
listini dal n. 1 del 13/01/2011: ogni voce e' un link al PDF con per testo la
data ("46 del 03/12/2026", "33 BIS del 03/09/2026", "13.01.2011").  Gli indirizzi
sono irregolari ("609%20BM_35_2023.pdf", "573_BM_46_2022_.pdf",
"762_BM_42_2026_lavoro.pdf") e quasi tutti in ``/prezzi-merci/``, ma due stanno
nella cartella sopra: non si costruiscono, si seguono i link.  Ogni link compare
due volte nella pagina.

    python -m exchanges.torino.fetcher --dest data/torino
    python -m exchanges.torino.fetcher --dest data/torino --from 2026-01-01
"""
from __future__ import annotations

import argparse
import html
import re
import time
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, fetch

INDEX_URL = "https://www.to.camcom.it/borsa-merci-di-torino"

_LINK = re.compile(r'<a\b[^>]*\bhref="([^"]+\.pdf)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)
# Un listino ha il nome che comincia per tre cifre e contiene "BM"; il
# regolamento e la domanda di ammissione no.
_NAME = re.compile(r"^\d{3}.*BM[_\- ]+0*(?P<num>\d+)", re.IGNORECASE)
# Il n. 10 del 2019 e il n. 22 del 2021 hanno due PDF con la stessa data: il
# secondo ("…_10b_…", "…_BIS") rifa' il listino correggendo qualche prezzo.
_REISSUE = re.compile(r"BIS|\d+b_", re.IGNORECASE)
_DATE = re.compile(r"(?P<d>\d{1,2})[./](?P<m>\d{2})[./](?P<y>\d{4})")


def parse_index(page: str, base: str = INDEX_URL) -> list[Bulletin]:
    """I listini elencati nella pagina, dal piu' vecchio, uno per data.

    Il testo del link puo' sbagliare la data (il n. 24 del 2012 e' elencato sia
    al 7 sia al 14 giugno): si tiene la prima, e quella che finisce nel dataset
    la legge il parser dal PDF."""
    found: dict[str, Bulletin] = {}
    for href, label in _LINK.findall(page):
        href = html.unescape(href)
        name = unquote(href.rsplit("/", 1)[-1])
        n = _NAME.match(name)
        d = _DATE.search(re.sub(r"<[^>]+>", " ", html.unescape(label)))
        if not (n and d):
            continue
        try:
            day = date(int(d["y"]), int(d["m"]), int(d["d"]))
        except ValueError:
            continue
        url = urljoin(base, href)
        found.setdefault(url, Bulletin(int(n["num"]), day, url))
    one: dict[date, Bulletin] = {}
    for b in found.values():
        old = one.get(b.date)
        if old is None or (_REISSUE.search(b.url) and not _REISSUE.search(old.url)):
            one[b.date] = b
    return sorted(one.values(), key=lambda b: b.date)


def list_bulletins(timeout: float = 30.0) -> list[Bulletin]:
    resp = requests.get(INDEX_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    return parse_index(resp.text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--from", dest="start", type=date.fromisoformat, default=None,
                    help="solo i listini da questa data (YYYY-MM-DD)")
    ap.add_argument("--sleep", type=float, default=1.0,
                    help="pausa fra un download e l'altro, in secondi")
    args = ap.parse_args()

    todo = [b for b in list_bulletins() if args.start is None or b.date >= args.start]
    failed = 0
    for b in todo:
        present = (args.dest / str(b.date.year) / b.filename).exists()
        status, _ = fetch(b, args.dest)
        if status != 200:
            failed += 1
            print(f"  ! {b.date} n. {b.number}: stato {status}  {b.url}")
        if not present:
            time.sleep(args.sleep)
    print(f"  listini in elenco: {len(todo)}, non scaricati: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
