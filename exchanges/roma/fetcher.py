"""Scarica i listini settimanali della Borsa Merci di Roma.

L'archivio ha una pagina per anno, dal 1998, e nomi regolari ("Listino n. 48 del
29-12-2004.pdf").  La cartella nell'indirizzo e' l'anno del caricamento, non del listino.

Il server manda solo il proprio certificato, senza quello intermedio che lo lega a una
radice nota: i browser lo recuperano da soli, ``requests`` no.  Lo si scarica
dall'indirizzo scritto nel certificato stesso, come fanno i browser, e lo si accetta solo
se ``openssl`` lo riconduce alle radici di sistema.  Mai ``verify=False``.

    python -m exchanges.roma.fetcher --dest data/roma
"""
from __future__ import annotations

import argparse
import atexit
import re
import ssl
import subprocess
import tempfile
import time
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Optional
from urllib.parse import unquote, urljoin

import requests

from exchanges.bologna.fetcher import _HEADERS, Bulletin, log_if_empty
from exchanges.bologna.fetcher import fetch as _fetch
from exchanges.roma import SOURCE_URL

# Prima i prezzi sono in euro al chilo con due decimali ("0.13 €"), un arrotondamento di 10
# euro a tonnellata; il 6 maggio 1999 e' tutto al quintale, anche salumi e formaggi.
FIRST_DAY = date(1999, 5, 13)

_HREF = re.compile(r'href="([^"]*/Listino[^"]*\.pdf)"', re.IGNORECASE)
_NAME = re.compile(r"Listino n\. *(\d+) del (\d{2})-(\d{2})-(\d{4})(?:_(\d+))?\.pdf$", re.IGNORECASE)
_ISSUER = re.compile(rb"http://[a-z0-9.-]+\.i\.lencr\.org/")


def _openssl(*args: str, stdin: Optional[bytes] = None) -> bytes:
    return subprocess.run(["openssl", *args], input=stdin, capture_output=True, check=True).stdout


@lru_cache(maxsize=1)
def _bundle() -> str:
    """Le radici di ``requests`` piu' gli intermedi del sito, in un file temporaneo."""
    tmp = tempfile.TemporaryDirectory()
    atexit.register(tmp.cleanup)
    roots = Path(requests.certs.where())
    der = ssl.PEM_cert_to_DER_cert(ssl.get_server_certificate(("www.borsamerciroma.com", 443), timeout=30))
    chain: list[Path] = []
    # Intermedio e radice nuova firmata dalla vecchia: due passi bastano, il terzo e' di scorta.
    for i in range(3):
        found = _ISSUER.search(der)
        if found is None:
            break
        resp = requests.get(found[0].decode(), headers=_HEADERS, timeout=(5, 30))
        resp.raise_for_status()
        der = resp.content
        path = Path(tmp.name) / f"{i}.pem"
        path.write_text(ssl.DER_cert_to_PEM_cert(der))
        chain.append(path)
        untrusted = Path(tmp.name) / "chain.pem"
        untrusted.write_text("".join(p.read_text() for p in chain))
        try:
            # Arrivano in http: valgono solo se firmati fino a una radice che gia' conosciamo.
            for p in chain:
                _openssl("verify", "-CAfile", str(roots), "-untrusted", str(untrusted), str(p))
        except subprocess.CalledProcessError:
            continue
        bundle = Path(tmp.name) / "bundle.pem"
        bundle.write_text(roots.read_text() + "\n" + untrusted.read_text())
        return str(bundle)
    # Catena non verificata: si prova con le sole radici, e se non basta requests rifiuta.
    return str(roots)


def _get(url: str, **kwargs) -> requests.Response:
    return requests.get(url, verify=_bundle(), **kwargs)


def parse_index(page: str) -> list[Bulletin]:
    """I listini di una pagina dell'archivio, dal piu' vecchio."""
    found: dict[date, tuple[int, Bulletin]] = {}
    for href in _HREF.findall(page):
        m = _NAME.search(unquote(href))
        if m is None:
            raise ValueError(f"nome di listino inatteso: {unquote(href)!r}")
        day = date(int(m[4]), int(m[3]), int(m[2]))
        # "…2025_0.pdf": lo stesso nome caricato una seconda volta; vale l'ultimo.
        copy = int(m[5]) + 1 if m[5] else 0
        if day not in found or copy > found[day][0]:
            found[day] = copy, Bulletin(int(m[1]), day, urljoin(SOURCE_URL, href))
    return [found[d][1] for d in sorted(found)]


def list_bulletins(timeout: float = 30.0, first_year: Optional[int] = None) -> list[Bulletin]:
    """I listini dell'anno in corso e del precedente, o da ``first_year``."""
    this = date.today().year
    out: list[Bulletin] = []
    for year in range(first_year or this - 1, this + 1):
        resp = _get(f"{SOURCE_URL}?anno={year}", headers=_HEADERS, timeout=timeout)
        resp.raise_for_status()
        found = parse_index(resp.text)
        out += log_if_empty(found, resp) if year < this else found      # a gennaio puo' mancare
        time.sleep(0.3)
    return sorted((b for b in out if b.date >= FIRST_DAY), key=lambda b: b.date)


def fetch(b: Bulletin, dest: Path, overwrite: bool = False,
          timeout: float = 60.0) -> tuple[int, Optional[Path]]:
    return _fetch(b, dest, overwrite, timeout, get=_get)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--sleep", type=float, default=1.0)
    args = ap.parse_args()

    todo = list_bulletins(first_year=FIRST_DAY.year)
    failed = streak = 0
    for b in todo:
        present = (args.dest / str(b.date.year) / b.filename).exists()
        status, _ = fetch(b, args.dest)
        if status != 200:
            failed += 1
            streak += 1
            print(f"  ! {b.date} n. {b.number}: stato {status}  {b.url}")
            if streak == 5:
                print("  il sito non risponde: riprovare fra un po', riparte da qui")
                break
        else:
            streak = 0
        if not present:
            time.sleep(args.sleep)
    print(f"  listini in elenco: {len(todo)}, non scaricati: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
