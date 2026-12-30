"""Da un listino PDF della Borsa Merci di Bari alle sue righe di prezzo.

Ogni listino e' una tabella con minimo e massimo a destra; un prezzo solo vale per tutti e
due.  A sinistra un titolo in maiuscolo, poi le voci, che a volte cominciano gia' sulla riga
del titolo.  Quel che cambia da un listino all'altro:

* **cereali**: le specifiche di un frumento vanno a capo sopra e sotto la riga del prezzo.
  Quando la fonte scrive "Cfr. CUN" non c'e' prezzo e la voce non si registra;
* **vino**: il nome sta solo sulla prima riga del gruppo ("Rossi" e poi le gradazioni);
* **ortofrutta**: il nome del gruppo ("Uva da tavola") e' a mezza altezza fra le sue voci,
  quindi il gruppo si ricava dalla voce, vedi ``GROUPS`` in ``aliases.py``.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bari.aliases import canonical
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages

# Il punto e' dei decimali in due listini interi ("100.00") e in qualche prezzo ("3.80", ".6", "5.5.").
_PRICE = re.compile(r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{1,2}|\d*\.\d{1,2}\.?|n\.?q\.?", re.IGNORECASE)
_END = re.compile(r"CON PREGHIERA|\(\*\) ?Prodotti|L'unità di misura per|N\. ?B\.|Pagina \d")
_NOTE = re.compile(r"\((?:Impurità|N\.B)", re.IGNORECASE)
_UNIT = re.compile(r"a Hl\.?|a gr\. ?etg\. ?pr\.?|a Ql\.?|a gr\. ?B[èe]\.?|Kg\.? ?Netto|a pezzo|gabbia \(.*\)", re.IGNORECASE)
_AREAS = re.compile(r"(CEREALI|LEGUMINOSE|AGRICOLTURA BIOLOGICA|MANDORLE|PRODOTTI ORTOFRUTTICOLI FRESCHI) ?:?")


def _cells(row: list[Word]) -> list[Word]:
    """Le celle di una riga: le parole separate da uno spazio largo."""
    out: list[Word] = []
    for w in row:
        if out and w.x0 - out[-1].x1 < 7:
            out[-1] = Word(out[-1].x0, w.x1, out[-1].y, out[-1].h, f"{out[-1].text} {w.text}")
        else:
            out.append(w)
    return out


def _is_title(text: str) -> bool:
    """"ORZO PROD. NAZ.LE f.co partenza" si', "DOC/DOP" e "Tipo 00" no."""
    first = re.sub(r"[^\w ]", "", text).split()
    return bool(first) and len(first[0]) > 2 and first[0].isupper() and first[0] not in ("DOCDOP", "IGTIGP")


def _number(text: str) -> float | None:
    if text[0] in "nN":
        return None
    return float(text.replace(".", "").replace(",", ".") if "," in text else text.rstrip(".")) or None


def _lines(pages: list[Page]):
    """``(pagina, altezza, celle, prezzi)`` di ogni riga della tabella; prezzi e' vuoto dove non ce ne sono."""
    column = None
    for page in pages:
        for row in page.rows():
            texts = [w.text for w in row]
            if "Min" in texts and "Max" in texts:
                column = row[texts.index("Min")].x0 - 25
                row = [w for w in row if w.x0 < column]
            if column is None or not row:
                continue
            if _END.search(" ".join(texts)):
                break
            prices = [w for w in row if w.x0 >= column and _PRICE.fullmatch(w.text)]
            # Le parole dopo il primo prezzo sono la variazione; "Cfr. CUN" sta al suo posto.
            limit = prices[0].x0 if prices else column + 20
            left = _cells([w for w in row if w.x0 < limit])
            if left or prices:
                yield page.number, row[0].y, left, [w.text for w in prices]


def _join_wrapped(lines: list) -> list:
    """Riporta sulla riga del prezzo il nome e le specifiche andati a capo sopra e sotto."""
    margin = min(cells[0].x0 for _, _, cells, _ in lines if cells) + 30
    lines = [[page, y, list(cells), prices] for page, y, cells, prices in lines]
    # Prima i prezzi rimasti soli: "Buono" sopra e "Mercantile" sotto, o un titolo sopra.
    anchors = [x for x in lines if x[3] and not x[2]] + [x for x in lines if x[2] and x[2][0].x0 <= margin]
    used: set[int] = set()
    for a in anchors:
        if id(a) in used:
            continue
        alone = not a[2]
        near = [x for x in lines if x is not a and x[0] == a[0] and not x[3] and id(x) not in used
                and abs(x[1] - a[1]) < 6 and (alone or x[2][0].x0 > margin)]
        if alone and not near:
            above = lines[lines.index(a) - 1]
            near = [above] if above[0] == a[0] and not above[3] and a[1] - above[1] < 14 else []
        used.update(map(id, near))
        a[2] = sorted(a[2] + [c for x in near for c in x[2]], key=lambda c: (c.x0 > margin, c.y))
    return [x for x in lines if id(x) not in used and x[2]]


def parse_pages(pages: list[Page], category: str, day: date, name: str) -> tuple[FileMetadata, list[Entry]]:
    lines = list(_lines(pages))
    if not lines:
        raise ValueError(f"'{name}': tabella non trovata")
    if category == "cereali":
        lines = _join_wrapped(lines)
    if not all(cells for _, _, cells, _ in lines):
        raise ValueError(f"'{name}': prezzo senza nome")
    margin = min(cells[0].x0 for _, _, cells, _ in lines) + 30
    area = title = label = ""
    entries: list[Entry] = []
    for _, _, cells, prices in lines:
        texts = [c.text for c in cells]
        full = " ".join(texts)
        if _AREAS.fullmatch(texts[0]):
            area, title, label = texts[0].rstrip(" :"), "", ""
            continue
        if _NOTE.match(full):
            continue
        unit = next((t for t in texts if _UNIT.fullmatch(t)), "")
        texts = [t for t in texts if t != unit]
        if _is_title(full) and cells[0].x0 <= margin:
            if not prices:
                title, label = (full if category == "cereali" else texts[0]), ""
                continue
            if category == "cereali":       # titolo e voce insieme: "GRANTURCO … n.q. n.q."
                title = ""
            else:
                title, label, texts = texts[0], "", texts[1:]
        elif category == "vino" and texts:
            if cells[0].x0 <= margin:
                label = texts[0]
            elif label:
                texts = [label] + texts
        if not prices:
            continue
        if len(prices) > 2:
            raise ValueError(f"'{name}', {full!r}: {len(prices)} prezzi")
        fixed = canonical(category, area, title, " ".join(texts), unit)
        low, high = _number(prices[0]), _number(prices[-1])
        entries.append(Entry(0, *fixed, day, low, high, None, None, None))
    keys = [(e.path, e.name) for e in entries]
    twice = sorted({k for k in keys if keys.count(k) > 1})
    if twice:
        raise ValueError(f"'{name}': voci doppie {twice}")
    if not entries:
        raise ValueError(f"'{name}': nessun prezzo")
    return FileMetadata(name, "PDF", day.isocalendar()[1], day), entries


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se non trova prezzi o se due voci coincidono."""
    return parse_pages(read_pages(path), path.parent.name, date.fromisoformat(path.name[:10]),
                       f"{path.parent.name}/{path.name}")
