"""Da un listino PDF della Borsa Merci di Perugia alle sue righe di prezzo.

Le voci sono numerate, con minimo e massimo della settimana prima e di questa.  Il nome sta sulla
riga del numero, ma a volte continua sotto o comincia la' ("10 … n.q." e sotto
"Sotto-mercantile").  Le righe senza numero sono titoli, elencati in ``aliases.py``.
I numeri non sono codici: la fonte li sposta quando aggiunge una voce, e qualcuno e' doppio.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.perugia.aliases import canonical, title

_PRICE = re.compile(r"\d+(?:\.\d{3})*,\d{2,3}|n\.q\.?|-{3,}", re.IGNORECASE)
# Refusi del n. 3 del 2025 e del n. 40 del 2026, corretti con la colonna del listino dopo.
_TYPOS = {"2,9770": "2,970", "195000": "195,000"}
_DAY = re.compile(r"Prezzi del ?(\d{2})/(\d{2})/(\d{4})")
_NUMBER_X, _PRICE_X = (33, 57), 330     # colonne: il numero della voce, i prezzi; in mezzo il nome
_WRAP = 10.5        # la riga dopo di un nome dista meno di cosi'
_DRIFT = 7          # un prezzo puo' stare un po' piu' su o piu' giu' del suo numero


def _number(text: str, factor: int):
    return round(float(text.replace(".", "").replace(",", ".")) * factor, 3) or None if text[0].isdigit() else None


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _items(page: Page, levels: list[str]) -> list[list]:
    """``[altezza, nome, prezzi, percorso]`` delle voci di una pagina.  Aggiorna ``levels``, i
    titoli in vigore, che valgono anche nella pagina dopo."""
    rows = page.rows()
    head = next((i for i, r in enumerate(rows) if {"Minimo", "Massimo"} <= {w.text for w in r}), None)
    if head is None:
        return []                       # commento al mercato, CUN, calendario
    body = rows[head + 1:]
    items = [[r[0].y, "", [], ()] for r in body if _NUMBER_X[0] < r[0].x0 < _NUMBER_X[1] and r[0].text.isdigit()]
    current, last, orphans = None, 0.0, []
    for row in body:
        y = row[0].y
        if row[0].x0 <= _NUMBER_X[0]:
            continue                    # note a pie' di pagina
        prices = [w for w in row if w.x0 >= _PRICE_X and _PRICE.fullmatch(_TYPOS.get(w.text, w.text))]
        if prices:
            item = min(items, key=lambda i: abs(i[0] - y))
            if abs(item[0] - y) <= _DRIFT:
                item[2] += prices
            elif len(prices) == 4:      # non un "n.q." di troppo, come sopra il granturco nel n. 4 del 2025
                orphans.append(prices)
        numbered = next((i for i in items if i[0] == y), None)
        if numbered:
            current, last = numbered, y
            current[3] = tuple(filter(None, levels))
        text = _text([w for w in row if _NUMBER_X[1] <= w.x0 < _PRICE_X])
        if not text:
            continue
        if numbered or (current and y - last < _WRAP and not re.match(r"[a-c]\) |[A-Z]{4}", text)):
            current[1] = f"{current[1]} {text}".strip()
            last = y
        else:
            level, label = title(text)
            if level == 1:
                levels[:] = [label, ""]
            elif level == 2:
                levels[1] = label
    # I n. 1 e 2 del 2025 stampano i prezzi di manze e vacche una riga piu' in basso: la prima
    # voce resta vuota e gli ultimi prezzi stanno sotto l'ultima.  Il n. 3 li ripete al loro posto.
    for prices in orphans:
        run = [i for i in items if i[0] < prices[0].y]
        start = max((k for k, i in enumerate(run) if not i[2]), default=None)
        if start is None:
            raise ValueError(f"prezzi senza voce: {_text(prices)}")
        for item, following in zip(run[start:], run[start + 1:]):
            item[2] = following[2]
        run[-1][2] = prices
    return items


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    days = [date(int(y), int(m), int(d)) for p in pages for r in p.rows() for d, m, y in _DAY.findall(_text(r))]
    if len(days) < 2 or set(days) != set(days[:2]):
        raise ValueError(f"'{name}': date delle colonne {sorted(set(map(str, days)))}")
    prev_day, day = days[:2]
    found: dict[tuple[tuple[str, ...], str], Entry] = {}
    levels = ["", ""]
    for page in pages:
        for _, text, words, path in _items(page, levels):
            prices = [_TYPOS.get(w.text, w.text) for w in sorted(words, key=lambda w: w.x0)]
            if len(prices) != 4:
                raise ValueError(f"'{name}': {len(prices)} prezzi per {text!r}")
            path, label, unit, factor = canonical(path, text)
            if not label:
                raise ValueError(f"'{name}': voce senza nome sotto {path}")
            p_low, p_high, low, high = (_number(p, factor) for p in prices)
            e = Entry(page.number, path, label, unit, day, low, high, prev_day, p_low, p_high)
            # Il n. 27 del 2026 e' un PDF con lo stesso listino ripetuto quindici volte.
            old = found.setdefault((path, label), e)
            if (old.low, old.high) != (low, high):
                raise ValueError(f"'{name}': voce doppia {path} {label!r}")
    if not found:
        raise ValueError(f"'{name}': nessun prezzo")
    return FileMetadata(name, "PDF", int(re.search(r"_n(\d+)", name)[1]), day), list(found.values())


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se qualcosa non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.name)
