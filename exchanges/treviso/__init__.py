"""Borsa Merci di Treviso (Camera di Commercio di Treviso - Belluno): indice,
download e lettura degli XML.

Il portale e' parente di quello di Verona e gli XML hanno la stessa forma, con un
codice stabile per prodotto: li legge ``exchanges.verona.parser``.  Tre listini:
cereali, farine e mangimi il mercoledi'; vini e pollame il martedi'; mosti e uve
durante la vendemmia.  Lo stesso contatore numera anche i prodotti petroliferi, quindi
i numeri si prendono dalle pagine dell'archivio guardando a quale listino appartengono.

L'unita' di misura nell'XML non c'e'; c'e' nei PDF, riga per riga: vedi ``unit_of``.

    python -m exchanges.treviso --dest data/treviso     # tutto l'archivio
"""
from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path
from typing import Iterable, Optional

from exchanges.verona import energia
from exchanges.verona.energia import is_empty  # noqa: F401  (per pipeline.energia.Source)
from exchanges.verona.parser import parse_xml_file

CODE = "TV"
NAME = "Borsa Merci di Treviso"
SLUG = "treviso"
SOURCE_URL = "https://portaleprezzitrevisobelluno.it/it/borsa-merci/borsa-merci"
# La licenza che la Camera dichiara per il sito (www.tb.camcom.gov.it, note legali).
LICENSE = "CC BY-NC-ND 3.0 IT, Camera di Commercio di Treviso - Belluno"

FIRST_YEAR = 2018       # prima l'archivio ha solo i petroliferi
XML_URL = "https://portaleprezzitrevisobelluno.it/it/borsa-merci/download/report/xml/{num}"

_LINK = re.compile(r'<a\b[^>]*href="[^"]*/download/report/pdf/(\d+)"[^>]*>(.*?)</a>',
                   re.IGNORECASE | re.DOTALL)
_NOTICE = re.compile(r"\s*Si precisa che\b.*", re.DOTALL)
_LISTS = re.compile(r"^(Cereali|Vini|Mosti)\b")

# Per ramo, dalla colonna "Unita' di misura" dei PDF; le eccezioni sono in ``unit_of``.
# Un ramo nuovo resta "unknown" finche' non lo si aggiunge qui.
_UNITS = {
    "CEREALI E SEMI OLEOSI": "EUR/t",
    "FARINE, SFARINATI E PROTEICI": "EUR/t",
    "PRODOTTI DELLA MOLITORIA": "EUR/t",
    "PRODOTTI ALIMENTAZIONE BESTIAME": "EUR/t",
    "VINI (CONVENZIONALI)": "EUR/L",
    "VINI (BIOLOGICI)": "EUR/L",
    "UVE DA VINO": "EUR/kg",
    "POLLAME VIVO (alla produz.)": "EUR/kg",
    "POLLAME MACELLATO NAZ.": "EUR/kg",
}


_GRADO = {"CHARDONNAY", "PINOT BIANCO", "VERDUZZO", "TAI", "BIANCO", "MERLOT", "CABERNET",
          "PINOT NERO", "REFOSCO DAL PEDUNCOLO ROSSO", "RABOSO", "ROSATO o ROSE'", "ROSSO"}
_LITRO = {"SAUVIGNON", "MANZONI BIANCO", "GLERA", "VINO NOVELLO"}


def parse_index(page: str) -> list[int]:
    """I numeri dei listini della borsa in una pagina dell'archivio, senza i petroliferi."""
    return [int(n) for n, label in _LINK.findall(page)
            if _LISTS.match(html.unescape(re.sub(r"<[^>]+>", "", label)).strip())]


def list_numbers(timeout: float = 20.0, years: Optional[Iterable[int]] = None) -> list[int]:
    """I numeri pubblicati, in ordine crescente: quest'anno e l'anno scorso, che bastano
    per aggiornare, o gli anni chiesti."""
    import requests
    today = date.today().year
    numbers: set[int] = set()
    for year in years or (today - 1, today):
        resp = requests.get(f"{SOURCE_URL}/{year}", headers=energia._HEADERS, timeout=timeout)
        # Nei primi giorni di gennaio la pagina dell'anno nuovo puo' non esserci ancora.
        if year != today:
            resp.raise_for_status()
        numbers.update(parse_index(resp.text))
    if not numbers:
        raise ValueError(f"nessun listino nell'indice {SOURCE_URL}: la pagina e' cambiata?")
    return sorted(numbers)


def fetch(num: int, dest: Path, timeout: float = 20.0) -> Path:
    return energia.fetch(num, dest, timeout, XML_URL)


def _path(path: tuple[str, ...]) -> tuple[str, ...]:
    """Il percorso senza l'avviso che qualche volta la borsa scrive nel titolo ("… Si
    precisa che i prezzi sono stati forniti in via presuntiva…"), e con il titolo delle
    uve, che c'e' solo nel PDF: il loro XML comincia da "CONVENZIONALI"."""
    root = _NOTICE.sub("", path[0]).strip()
    head = ("UVE DA VINO", root) if root in ("CONVENZIONALI", "BIOLOGICI") else (root,)
    return head + path[1:]


def unit_of(path: tuple[str, ...], name: str) -> str:
    """L'unita' di una voce, come la dice il PDF: T, LT, KG e tre eccezioni."""
    if path[0].startswith("VINI"):
        if "MOSTI CONCENTRATI" in path:
            return "EUR/grado-100kg"            # "GRF * 0,6"
        # DOC e DOCG sono a litro; IGT e generici a ettogrado ("ETG") o a litro secondo
        # il vitigno, e un vitigno nuovo non si indovina.
        if name.startswith(("IGT ", "Vino ")):
            return "EUR/grado-hL" if path[-1] in _GRADO else (
                "EUR/L" if path[-1] in _LITRO else "unknown")
    if path[0].startswith("POLLAME VIVO") and ("PULCINI" in path or name == "Pollastre 112 giorni"):
        return "EUR/pz"                         # "CD", cadauno
    return _UNITS.get(path[0], "unknown")


def parse_file(path: Path, near: Optional[date] = None
               ) -> tuple[date, list[tuple[str, str, tuple[str, ...], str, tuple]]]:
    """Data del listino e righe ``(codice, nome, percorso, unita', (minimo, massimo))``."""
    meta, records = parse_xml_file(path)
    if not records or meta.issue_date is None:
        raise ValueError(f"'{path.name}': listino senza prodotti")
    rows = []
    for r in records:
        where = _path(r.category_path)
        rows.append((r.product_code, r.product_name, where, unit_of(where, r.product_name), (r.low, r.high)))
    return meta.issue_date, rows
