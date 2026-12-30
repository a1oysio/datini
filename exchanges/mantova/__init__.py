"""Borsa Merci di Mantova (PromoImpresa, Camera di Commercio di Cremona - Mantova - Pavia):
download e lettura delle pagine del listino.

Il sito e' del 2001 e non ha file da scaricare: ogni listino ha un numero e una pagina
HTML per categoria, con un codice stabile per prodotto.  ``fetch`` riunisce le categorie
di un listino in un file solo, tenendo di ogni pagina la testata e la tabella in euro (la
stessa pagina la ripete in lire).

Il server regge poche connessioni: con una ventina di richieste insieme risponde 500
("pool exhausted") o tronca la pagina.  Una richiesta alla volta, e ogni pagina si
controlla prima di tenerla.

    python -m exchanges.mantova --dest data/mantova     # tutto l'archivio
"""
from __future__ import annotations

import html
import re
import time
from datetime import date
from pathlib import Path
from typing import Optional

from exchanges.verona.energia import _HEADERS

CODE = "MN"
NAME = "Borsa Merci di Mantova"
SLUG = "mantova"
SOURCE_URL = "http://www.borsamerci.mn.it/"
LICENSE = "Listini pubblici della Borsa Merci di Mantova, citare la fonte"

PAGE_URL = SOURCE_URL + "listino/listino.jsp?list={num}&cat={cat}&l=100&sid=null&filter_changeConn=bm"
PAUSE = 0.3             # secondi fra una pagina e l'altra dello stesso listino

# Non agricoli: prodotti petroliferi e "prodotti vari" (legna e carbone da ardere).
_SKIP = {"10", "12"}

_MONTHS = ("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre "
           "ottobre novembre dicembre").split()
_CURRENT = re.compile(r"listino\.jsp\?[^\"]*\blist=(\d+)")
_MENU = re.compile(r'<option value="(\d+)">([^<]*)')
_BODY = re.compile(r"Listino numero:.*?<!-- LIRE -->", re.DOTALL)
_DATE = re.compile(r"data:(?:&nbsp;|\s)*(\d{1,2})\s+([a-z]+)\s+(\d{4})")
_SECTION = re.compile(r"<!-- categoria (\d+): (.*?) -->\n")
_ROW = re.compile(r"<tr\b.*?</tr>", re.DOTALL | re.IGNORECASE)
_HEAD = re.compile(r"<th\b[^>]*>(.*?)</t[dh]>", re.DOTALL)
_PRODUCT = re.compile(r'<a href="prodotto\.jsp\?[^"]*\bprod=(\d+)[^"]*">(.*?)</a>', re.DOTALL)
_UNIT = re.compile(r"</a></td>\s*<td[^>]*>(.*?)</td>", re.DOTALL)
_NUMBER = re.compile(r'<td align="right"[^>]*>(.*?)</td>', re.DOTALL)

# Le note che la fonte scrive in coda ai titoli: norme, rese, criteri di rilevazione.
_NOTE = re.compile(r"\s*(?:\(\*\)\s*)?(?:corrispondenti alla classificazione|- Qualifica griglia|"
                   r"- i prezzi massimi si riferiscono|N\.B\.:).*")

_UNITS = {"ton.": "EUR/t", "kg": "EUR/kg", "q.le": "EUR/100kg", "al capo": "EUR/pz",
          "cad.": "EUR/pz", "unità": "EUR/pz", "sacco": "EUR/pz", "mc": "EUR/m3",
          "ettogrado": "EUR/grado-hL"}


# La fonte ha tenuto il codice cambiando prodotto.  Prima della data la serie sta sotto
# ``<codice>-1``, con la sua dicitura; le semplici riscritture restano unite.
_SPLIT = {
    "230": date(2006, 10, 5),           # loietto -> loietto diploide, da 3,25 a 1,48 euro/kg
    "1101": date(2017, 1, 5),           # scottone: classi R2-U3 -> U2-E3
    "1110": date(2012, 1, 5),           # vacche da latte: eta' -> numero di parti
    "1111": date(2012, 1, 5),
    "1115": date(2012, 1, 5),
    "1116": date(2012, 1, 5),
    "1563": date(2020, 11, 26),         # vitelli: solo maschi da 46-55 kg -> maschi e femmine da 56-65
    "1564": date(2020, 11, 26),
}


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def list_numbers(timeout: float = 30.0) -> list[int]:
    """Da 1 al listino in vigore, che e' quello a cui rimanda la home.  Mai oltre: il
    numero dopo puo' gia' rispondere, con la data della settimana che viene e i prezzi
    non ancora definitivi."""
    import requests
    resp = requests.get(SOURCE_URL, headers=_HEADERS, timeout=timeout)
    resp.raise_for_status()
    current = [int(n) for n in _CURRENT.findall(resp.text)]
    if not current:
        raise ValueError(f"nessun listino nella pagina {SOURCE_URL}: e' cambiata?")
    return list(range(1, max(current) + 1))


def _page(session, num: int, cat: str, timeout: float) -> str:
    """Una pagina intera, o un'eccezione: 500 e pagine tronche si ritentano."""
    import requests
    for wait in (5, 20, 60, None):
        try:
            resp = session.get(PAGE_URL.format(num=num, cat=cat), headers=_HEADERS, timeout=timeout)
            text = resp.content.decode("cp1252", "replace")
            # Anche una pagina tronca arriva con stato 200.
            if resp.ok and "</html>" in text.lower() and "<!-- LIRE -->" in text:
                return text
            problem = f"stato {resp.status_code}, {len(text)} caratteri"
        except requests.RequestException as exc:
            problem = str(exc)
        if wait is None:
            raise requests.RequestException(f"listino {num}, categoria {cat}: {problem}")
        time.sleep(wait)


def fetch(num: int, dest: Path, timeout: float = 30.0) -> Path:
    import requests
    parts = []
    with requests.Session() as session:
        first = _page(session, num, "1", timeout)
        # Il menu cambia negli anni; un numero mai usato non ne ha.
        for cat, name in _MENU.findall(first):
            if cat in _SKIP:
                continue
            if cat == "1":
                page = first
            else:
                time.sleep(PAUSE)
                page = _page(session, num, cat, timeout)
            parts.append(f"<!-- categoria {cat}: {_text(name)} -->\n{_BODY.search(page)[0]}\n")
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / f"{num}.html"
    # Scritto alla fine e in un colpo: un'interruzione non lascia listini a meta'.
    tmp = out.with_suffix(".tmp")
    tmp.write_text("".join(parts), encoding="utf-8")
    tmp.replace(out)
    return out


def is_empty(path: Path) -> bool:
    """Un numero senza nemmeno un prodotto: mai usato, o uno dei primi del 2001."""
    return not _PRODUCT.search(path.read_text(encoding="utf-8"))


def _price(cell: str, where: str) -> Optional[float]:
    text = _text(cell)
    if not text or text.lower().rstrip(".") in ("n.q", "nq", "-"):
        return None
    if not re.fullmatch(r"-?[\d.]*\d(,\d+)?", text):
        raise ValueError(f"{where}: prezzo illeggibile {text!r}")
    value = float(text.replace(".", "").replace(",", "."))
    return value if value > 0 else None


def parse_file(path: Path, near: Optional[date] = None
               ) -> tuple[date, list[tuple[str, str, tuple[str, ...], str, tuple]]]:
    """Data del listino e righe ``(codice, nome, percorso, unita', (minimo, massimo))``.

    Le voci a prezzo unico (colonna "PREZZO") hanno minimo uguale al massimo.
    """
    text = path.read_text(encoding="utf-8")
    m = _DATE.search(text)
    if m is None or is_empty(path):
        raise ValueError(f"'{path.name}': listino senza prodotti")
    day = date(int(m[3]), _MONTHS.index(m[2]) + 1, int(m[1]))

    rows = []
    pieces = _SECTION.split(text)[1:]
    for category, body in zip(pieces[1::3], pieces[2::3]):
        category = _NOTE.sub("", category)
        group = ""
        for row in _ROW.findall(body):
            head = _HEAD.findall(row)
            if head:
                group = _NOTE.sub("", _text(head[0]))
                continue
            product = _PRODUCT.search(row)
            if product is None:
                continue                # "Andamento del Mercato: …"
            where = f"'{path.name}', codice {product[1]}"
            cells = _NUMBER.findall(row)[:-1]       # l'ultima e' la variazione
            if len(cells) not in (1, 2):
                raise ValueError(f"{where}: {len(cells)} prezzi invece di uno o due")
            values = [_price(c, where) for c in cells]
            unit = _UNITS.get(_text(_UNIT.search(row)[1]).lower(), "unknown")
            code = product[1]
            if code in _SPLIT and day < _SPLIT[code]:
                code += "-1"
            rows.append((code, _text(product[2]), tuple(filter(None, (category, group))),
                         unit, (values[0], values[-1])))
    return day, rows
