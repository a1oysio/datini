"""Indice e download dei listini CSV del portale.

Ogni categoria (cereali, bovini, vini…) e' una pagina che elenca **tutte** le sue
rilevazioni, ognuna con un numero e un titolo che ne dice la data; il numero e' anche
l'indirizzo del CSV.  I file finiscono in ``<archivio>/<categoria>/<data>_n<numero>.csv``:
la categoria serve al parser, la data tiene i nomi in ordine di tempo.
"""
from __future__ import annotations

import argparse
import html
import re
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from exchanges.bologna.fetcher import _HEADERS

_LIST = re.compile(r'listCategory=(\d+)"[^>]*>(.*?)</a>', re.DOTALL)
_MONTHS = ("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre "
           "ottobre novembre dicembre").split()
_DATE = re.compile(rf"(\d{{1,2}})\s*°?\s+({'|'.join(_MONTHS)})\s+(\d{{4}})", re.IGNORECASE)


@dataclass(frozen=True)
class Bulletin:
    number: int
    date: date
    category: str
    url: str

    @property
    def filename(self) -> str:
        return f"{self.category}/{self.date}_n{self.number}.csv"


def title_date(title: str) -> date:
    """L'ultima data del titolo: il giorno della commissione se c'e', se no la fine del
    periodo ("Rilevazione dal 9 al 22 novembre 2026 - Commissione del 23 novembre 2026")."""
    found = _DATE.findall(title)
    if not found:
        raise ValueError(f"titolo senza data: {title!r}")
    d, m, y = found[-1]
    return date(int(y), _MONTHS.index(m.lower()) + 1, int(d))


def parse_index(page: str, base: str, category: str) -> list[Bulletin]:
    return [Bulletin(int(n), title_date(html.unescape(label)), category,
                     f"{base}/dataentry/site/ingrosso/lists/download/csv?category={n}")
            for n, label in _LIST.findall(page)]


# Secondi fra una richiesta e l'altra: le borse del portale stanno su un server solo, di
# enti pubblici, e non abbiamo fretta.
PAUSE = 10.0

_session = None     # la connessione aperta; None finche' il server non ha risposto


def _get(url: str, timeout: float):
    """Una pagina, sempre sulla stessa connessione: dal 2026-12-31 il server, che e' uno
    solo per tutte le borse del portale, dopo una trentina di connessioni ravvicinate non
    ne accetta altre per qualche minuto.  Se succede si aspetta e si riprende da li'; un
    server che non ha mai risposto e' invece un guasto, e non si aspetta."""
    import requests
    global _session
    if _session is not None:
        time.sleep(PAUSE)
    for wait in (60, 180, None):
        session = _session or requests.Session()
        try:
            resp = session.get(url, headers=_HEADERS, timeout=timeout)
        except requests.RequestException as exc:
            if _session is None or wait is None:
                raise
            print(f"  ! {url}: {type(exc).__name__}, riprovo fra {wait} secondi", flush=True)
            time.sleep(wait)
        else:
            _session = session
            return resp


def list_bulletins(base: str, categories: dict[str, str], timeout: float = 30.0) -> list[Bulletin]:
    """I listini di tutte le categorie (numero -> sezione del sito), dal piu' vecchio."""
    out: list[Bulletin] = []
    for cat, section in categories.items():
        url = f"{base}/ingrosso/{section}/?category={cat}"
        resp = _get(url, timeout)
        resp.raise_for_status()
        found = parse_index(resp.text, base, cat)
        if not found:
            raise ValueError(f"nessun listino in {url}: la pagina e' cambiata?")
        out += found
    return sorted(out, key=lambda b: (b.date, b.number))


def fetch(b: Bulletin, dest: Path, overwrite: bool = False, timeout: float = 30.0):
    """``(stato, percorso)``; percorso None se il listino non e' arrivato."""
    import requests
    out = dest / b.filename
    if out.exists() and not overwrite:
        return 200, out
    try:
        resp = _get(b.url, timeout)
    except requests.RequestException:
        return 0, None
    # Un errore del portale arriva come pagina HTML, anche con stato 200.
    if not resp.ok or resp.content.lstrip()[:1] in (b"<", b""):
        return resp.status_code, None
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(resp.content)
    return resp.status_code, out


def main(list_all, doc: str) -> int:
    ap = argparse.ArgumentParser(description=doc)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=0.4)
    args = ap.parse_args()
    bulletins = list_all()
    todo = [b for b in bulletins if not (args.dest / b.filename).exists()]
    print(f"  listini in elenco: {len(bulletins)}, da scaricare: {len(todo)}", flush=True)
    failed = []
    for i, b in enumerate(todo):
        status, path = fetch(b, args.dest)
        if path is None:
            failed.append(b)
            print(f"  ! {b.date} n. {b.number}: stato {status}  {b.url}", flush=True)
        if i % 200 == 0:
            print(f"  {i}", flush=True)
        time.sleep(args.sleep)
    print(f"  non scaricati: {len(failed)}")
    return 1 if failed else 0
