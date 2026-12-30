"""Da un listino PDF della Borsa Merci di Roma alle sue righe di prezzo.

Le impaginazioni sono due; il testo dice quale, non la data.

* **Archivio** (fino al 2012): la stampa di una pagina del sito.  Il numero di riga e il
  primo rigo del nome stanno sulla riga dei prezzi, il resto del nome va a capo sotto,
  accanto alla fase di scambio scritta per esteso; una voce puo' finire nella pagina dopo.
* **Listino** (dal dicembre 2012): il bollettino a stampa.  Un nome su due righe sta a
  cavallo della riga dei prezzi, che allora non ha nome.

In tutte e due ci sono i prezzi del listino precedente e di quello attuale.

* **I nomi dell'archivio sono quelli del 2012**, anche sui listini del 1999: il sito li ha
  aggiornati all'indietro ("Tenero francese, prod. 2004" nel 2002).  Anche i titoli, quindi
  le unita' scritte li' ("al litro") non valgono sempre per l'anno del listino.
* **L'unita' di base e' dichiarata in testa**: 100 kg fino al 31 gennaio 2002, poi la
  tonnellata.  Si riporta tutto alla tonnellata.  Fino al 29 aprile 1999 e' il chilo, con
  due decimali ("0.13 €"): troppo arrotondato, e il fetcher parte da dopo.
* **I numeri di riga non sono codici**: cambiano prodotto da un anno all'altro.
* **"SI RIPORTA LISTINO CUN"**: copia di un altro dataset, si salta.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional

from exchanges import FileMetadata
from exchanges.bologna.fetcher import _month
from exchanges.bologna.layouts.base import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.roma.aliases import Headings, canonical, unit_of

# File sbagliati in archivio: la copia di un altro listino, o una scansione senza testo.
FROM_NEXT = {
    date(2007, 2, 21),      # scansione di 12 pagine
    date(2008, 8, 27),      # e' il listino del 3 settembre
    date(2009, 6, 10),      # e' il listino del 3 giugno
}

# Il primo alla tonnellata: la colonna "precedente" e' ancora al quintale.
FIRST_TONNE = date(2002, 2, 7)

_PRICE = re.compile(r"^(?:\d[\d.,]*[.,]\d\d|n\.?q\.?)$", re.IGNORECASE)
_NUMBER = re.compile(r"^\d{1,3}$")
_PHASE = re.compile(r"^F[A-Za-z]{1,2}$|^FRS$")
_BASE = re.compile(r"quotazioni si riferiscono a (.+?) e i prezzi|QUOTAZIONI RIFERITE A (\w+)")
_ISSUED = (re.compile(r"Listino n\. ?(\d+) del (\d\d)-(\d\d)-(\d{4})"),
           re.compile(r"N\. ?(\d+) Listino del giorno (\d\d?)[/ ]([a-z]+|\d\d)[/ ](\d{4})"))


@dataclass
class Row:
    """Una riga di prezzi con i titoli sotto cui sta."""
    number: Optional[int]
    phase: str
    words: list[str]
    prices: list[str]
    page: int
    name: str = ""
    path: tuple[str, ...] = ()
    per_kg: bool = False


def _text(words: list[Word]) -> str:
    """Le parole di una riga.  Il maiuscoletto arriva spezzato ("P" "RECEDENTE"): due
    pezzi che si toccano sono la stessa parola."""
    out = ""
    for before, w in zip([None, *words], words):
        out += (" " if before and w.x0 - before.x1 > 1.3 else "") + w.text
    return out


def _archive(pages: list[Page]) -> list[Row | str]:
    out: list[Row | str] = []
    item: Optional[Row] = None
    for page in pages:
        for row in page.rows():
            first = row[0]
            name = [w.text for w in row if 140 <= w.x0 < 240]
            if first.x0 < 60 and _NUMBER.match(first.text) and len(row) > 4:
                item = Row(int(first.text), _text([w for w in row if 70 < w.x0 < 140]), name,
                           [w.text for w in row if w.x0 >= 240 and w.text != "€"], page.number)
                out.append(item)
            elif first.x0 < 60:
                out.append(_text(row))
                item = None
            elif any(w.text in ("precedente", "quotazione", "minima") for w in row):
                item = None
            elif item is not None:
                item.words += name
    return out


def _unpriced(row: list[Word]) -> bool:
    """Una voce con fase di scambio e "€" ma senza i suoi prezzi, nemmeno "n.q."."""
    texts = [w.text for w in row]
    return "€" in texts and any(map(_PHASE.match, texts)) and not any(map(_PRICE.match, texts))


def _bulletin(pages: list[Page]) -> list[Row | str]:
    out: list[Row | str] = []
    for page in pages:
        items: list[tuple[float, Row, bool]] = []
        rest: list[list[Word]] = []
        table = page.rows()
        if any(map(_unpriced, table)):
            # Il 24 agosto 2022 due prezzi stanno 3,3 punti sotto la loro riga.  Non per tutti:
            # cosi' larga la riga prende anche il nome che sta sopra.
            table = page.rows(tol=3.6)
        for row in table:
            i = next((i for i, w in enumerate(row[:-1])
                      if w.text == "€" and all(_PRICE.match(x.text) for x in row[i + 1:i + 3])), None)
            # "Per confezioni da lt. 25 il prezzo scende di € 0,05 al litro" e' una nota.
            if i is None or len(row) - i < 5:
                if _unpriced(row):
                    raise ValueError(f"pagina {page.number}: riga senza prezzi {_text(row)!r}")
                rest.append(row)
                continue
            left = row[:i]
            number = left.pop(0).text if left and _NUMBER.match(left[0].text) else None
            phase = left.pop(0).text if left and _PHASE.match(left[0].text) else ""
            # Accanto ai prezzi cambiati c'e' una freccia, uno o due caratteri di Wingdings.
            prices = [w.text for w in row[i + 1:] if _PRICE.match(w.text)]
            name = [_text(left)] if left else []
            items.append((row[0].y, Row(number and int(number), phase, name, prices, page.number), bool(left)))
        if not items:
            continue                # copertina, legenda, pagina delle firme
        lines: list[tuple[float, Row | str]] = [(y, r) for y, r, _ in items]
        for row in rest:
            y = row[0].y
            near, item, named = min(items, key=lambda t: abs(t[0] - y))
            # Sopra e sotto un nome su due righe ci sono da 5 a 8 punti, su tre 10; fra due
            # voci almeno 12.
            if (abs(near - y) < (11.3 if named else 8.5) and 85 < row[0].x0 < 110
                    and not re.match(r"[a-d]\) ", _text(row))):
                item.words.insert(0, _text(row)) if y < near else item.words.append(_text(row))
            else:
                lines.append((y, _text(row)))
        out += [x for _, x in sorted(lines, key=lambda t: t[0])]
    return out


def _issued(text: str) -> tuple[date, int]:
    for pattern in _ISSUED:
        m = pattern.search(text)
        if m:
            month = int(m[3]) if m[3].isdigit() else _month(m[3])
            return date(int(m[4]), month, int(m[2])), int(m[1])
    raise ValueError("data del listino non trovata")


def _number(cell: str) -> Optional[float]:
    if not cell[0].isdigit():
        return None
    # "1,048.50" nell'archivio, "1.048,50" nel listino: il decimale e' l'ultimo segno.
    return float(re.sub(r"[.,]", "", cell[:-3]) + "." + cell[-2:]) or None


def read_rows(pages: list[Page]) -> tuple[date, int, str, list[Row]]:
    """Data, numero, unita' di base e righe con i loro titoli."""
    text = " ".join(_text(r) for p in pages[:3] for r in p.rows())
    day, number = _issued(text)
    base = _BASE.search(text)
    if base is None:
        raise ValueError("unita' di base non trovata")
    heads = Headings()
    rows = []
    for x in _archive(pages) if "Storico" in text[:40] else _bulletin(pages):
        if isinstance(x, str):
            heads.read(x)
        elif not heads.copied:
            x.name = " ".join(" ".join(x.words).split())
            x.path = heads.path(x.name)
            x.per_kg = heads.per_kg
            rows.append(x)
    return day, number, (base[1] or base[2]).lower(), rows


def _read(path: Path) -> tuple[date, int, str, list[Row]]:
    """Come ``read_rows``; per i listini in ``FROM_NEXT`` valgono i prezzi "precedenti" del
    numero dopo."""
    day = date.fromisoformat(path.name[:10])
    if day not in FROM_NEXT:
        return read_rows(read_pages(path))
    number = int(path.stem.rsplit("_n", 1)[1])
    after = min(p for p in path.parent.glob("*.pdf") if p.name > path.name)
    _, _, base, rows = read_rows(read_pages(after))
    for r in rows:
        r.prices = r.prices[:2] * 2
    return day, number, base, rows


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se non trova data, unita' o prezzi, o se due
    voci quotate finiscono con lo stesso nome."""
    return entries(path.name, *_read(path))


def entries(filename: str, issue: date, number: int, base: str,
            rows: list[Row]) -> tuple[FileMetadata, list[Entry]]:
    if not rows:
        raise ValueError(f"nessun prezzo trovato in '{filename}'")
    found: dict[tuple[tuple[str, ...], str], Entry] = {}
    for r in rows:
        if len(r.prices) != 4 or not r.name or not r.path:
            raise ValueError(f"'{filename}': riga {r.number} incompleta: {r.name!r} {r.prices}")
        unit, factor = unit_of(r.path, r.name)
        before = "100 kg" if issue == FIRST_TONNE else base
        values = [v and round(v * factor(v, b), 4)
                  for v, b in zip(map(_number, r.prices), (before, before, base, base))]
        name = canonical(r.path, r.name)
        e = Entry(r.page, r.path, name, unit, issue, values[2], values[3], None, values[0], values[1])
        twin = found.get((r.path, name))
        if twin and any(v is not None for v in values):
            if any(v is not None for v in (twin.low, twin.high, twin.prev_low, twin.prev_high)):
                raise ValueError(f"'{filename}': voce doppia {r.path} {name!r}")
        elif twin:
            continue            # la seconda e' tutta "n.q."
        found[r.path, name] = e
    return FileMetadata(filename, "PDF", number, issue), list(found.values())
