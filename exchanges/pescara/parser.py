"""Da un listino PDF della Borsa Merci di Pescara alle sue righe di prezzo.

Una voce occupa una o piu' righe: unita' e prezzi stanno sulla prima, il resto del nome sotto, a
volte in cima alla pagina dopo.  Fino al 2025 ci sono solo minimo e massimo, poi anche quelli del
listino precedente: lo dice la testata di ogni tabella.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna.layouts import Entry
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.pescara.aliases import canonical, title

_PRICE = re.compile(r"\d+(?:\.\d{3})*,\d{2}")
_CELL = re.compile(r"[\d.,]+|n\.?q\.?|vedi|quotazioni|quotazio|ni|cun", re.IGNORECASE)    # "vedi quotazioni CUN"
_HEAD = {"u.m.", "u.", "m.", "ums", "minimo", "massimo"}
_DAY = re.compile(r"\bDEL (\d{1,2})/(\d{1,2})/(\d{4})")
_UNIT = re.compile(r"(?:^| )(T|100 kg|kg|gr\./q|Confezi\w*|Capo)$")
# Intestazioni e pie' di pagina, che non chiudono la voce in corso, e condizioni di vendita.
_PAGE = re.compile(r"LISTINO SETTIMANALE|BORSA MERCI DI PESCARA|N\. ?\d+ *DEL|Settiman[ae] dal|listino precedente|"
                   r"ALL’INGROSSO$|CAMERA DI COMMERCIO|\d\d/\d\d/\d{4} \d\d/\d\d/\d{4}$")
_TERMS = re.compile(r"(?:Merce|Prezzo|Da produttore) |stoccaggio IVA|IVA(?: esclusa|$)|esclusa$|RIPRODUZIONE|PESCARESE$|In confezioni$")
_NOTE = re.compile(r"tendenza", re.IGNORECASE)
_UNIT_X = 335       # a destra di qui ci sono solo annata, unita' e prezzi
_FOOTER = 785       # sotto ci sono solo il numero di pagina e il nome della Camera
_WRAP = 17          # la riga dopo di un nome dista meno di cosi'
_SECOND = 205       # nei listini recenti il nome sta su due colonne, la seconda comincia qui


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in words)


def _visible(row: list[Word]) -> list[Word]:
    """La riga senza i pezzi stampati sotto una parola piu' larga: avanzi di una correzione
    ("3" sotto "355,00", "19,00" sotto "18,00-19,00") in qualche listino del 2021 e del 2022."""
    return [w for w in row if not any(v.x0 <= w.x0 + 1 and w.x1 <= v.x1 + 1 and v.x1 - v.x0 > w.x1 - w.x0
                                      for v in row)]


def _price(words: list[Word]):
    """Il prezzo di una cella, None se non e' quotato.  I pezzi si riuniscono: "3 ,19", "19 1,00"."""
    words = [w for w in words if re.match(r"[\d.,]", w.text)]
    if not words:
        return None
    text = "".join(w.text for w in words).rstrip(".").replace(".,", ",")      # "6,50.", "595.,00"
    text = re.sub(r"^(\d+)\.(\d\d)$", r"\1,\2", text)             # "5.70"
    if not re.fullmatch(r"\d+(?:\.\d{3})*(?:,\d{2}0?)?", text):     # anche "380" e "210,000"
        raise ValueError(f"prezzo illeggibile {text!r}")
    return float(text.replace(".", "").replace(",", ".")) or None


def _columns(cells: list[Word], cols: list[float]) -> list[list[Word]]:
    """Le parole di ogni colonna di prezzo.  Se i gruppi sono quante le colonne vale l'ordine: certe
    testate del 2023 sono spostate di mezza colonna.  Altrimenti conta la colonna piu' vicina."""
    groups: list[list[Word]] = []
    for w in sorted(cells, key=lambda w: w.x0):
        whole = groups and [g for g in groups[-1] if _PRICE.fullmatch(g.text)]
        apart = _PRICE.fullmatch(w.text) and whole and w.x0 > whole[-1].x1      # due prezzi vicini
        if groups and not apart and w.x0 - max(g.x1 for g in groups[-1]) < 8:
            groups[-1].append(w)
        else:
            groups.append([w])
    if len(groups) == len(cols):
        return groups
    out: list[list[Word]] = [[] for _ in cols]
    for g in groups:
        out[min(range(len(cols)), key=lambda k: abs(cols[k] - (g[0].x0 + g[-1].x1) / 2))] += g
    return out


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    days = {date(int(y), int(m), int(d)) for p in pages for r in p.rows() for d, m, y in _DAY.findall(_text(r))}
    # Qualche testata interna resta quella di un altro numero (6 luglio 2020, 1 marzo 2021).
    day = date.fromisoformat(name[:10])
    if day not in days:
        raise ValueError(f"'{name}': il PDF e' del {', '.join(map(str, sorted(days))) or '?'}")

    items: list[dict] = []
    group, current, note, last = "", None, False, 0.0
    cols: list[float] = []                  # centri di minimo e massimo: due, o quattro
    prev_day = None
    for page in pages:
        split = any(w.text == "UMS" for w in page.words)
        fresh = True                        # nessuna voce ancora in questa pagina
        for row in page.rows():
            if row[0].y > _FOOTER:
                break
            heads = [w for w in row if w.text in ("Minimo", "Massimo")]
            if [w.text for w in heads] in (["Minimo", "Massimo"], ["Minimo", "Massimo"] * 2):
                cols = [w.xc for w in heads]
            two = re.search(r"(\d\d)/(\d\d)/(\d{4}) \d\d/\d\d/\d{4}$", _text(row))
            if two and _PAGE.match(_text(row)) and not _DAY.search(_text(row)):
                prev_day = date(int(two[3]), int(two[2]), int(two[1]))
            words = _visible([w for w in row if w.text.lower() not in _HEAD])
            cells: list[Word] = []
            while words and _CELL.fullmatch(words[-1].text) and words[-1].x0 > _UNIT_X:
                cells.insert(0, words.pop())
            if len(cells) > 1 and cells[0].text == "100":       # "100" e sotto "kg"
                words += [cells.pop(0), Word(0, 0, 0, 0, "kg")]
            text = _text(words)
            y = row[0].y if row else last
            m = _UNIT.search(text)
            priced = any(_PRICE.fullmatch(w.text) for w in cells)
            if priced and not text and current and y - last < _WRAP:
                current["cells"] += cells       # un prezzo stampato una riga sotto l'altro
                continue
            if cells and group and (m or priced):
                if not m:
                    raise ValueError(f"'{name}': unita' sconosciuta in {_text(row)!r}")
                n = len(m[1].split())
                label = words[:-n]
                if not label and current:   # n. 24 del 2017: il nome e' una riga sopra i suoi prezzi
                    label = current["lines"].pop()
                current = {"page": page.number, "group": group, "unit": m[1], "lines": [label],
                           "cells": cells, "cols": cols, "split": split}
                items.append(current)
                last, fresh, note = y, False, False
            elif not text or _PAGE.match(text) or not current and re.fullmatch(r"20\d\d", text):
                continue
            elif title(text) and not (current and not fresh and y - last < 13 and not split):
                group, current, note = title(text), None, False
            elif _NOTE.match(text):
                current, note = None, True
            elif _TERMS.search(text):
                current = None
            elif current and (fresh or y - last < _WRAP or y - last < 2 * _WRAP and text[0].islower()):
                current["lines"].append(words)
                last = y
            elif not note and group:
                raise ValueError(f"'{name}', pagina {page.number}: riga non riconosciuta {text!r}")

    found: dict[tuple[str, str], Entry] = {}
    for it in items:
        n = len(it["cols"])
        try:
            prices = [_price(ws) for ws in _columns(it["cells"], it["cols"])]
        except ValueError as exc:
            raise ValueError(f"'{name}', {it['group']} {_text(it['lines'][0])!r}: {exc}") from None
        words = [w for line in it["lines"] for w in line]
        if it["unit"] == "100 kg":
            words = [w for w in words if not (w.text == "kg" and w.x0 > _UNIT_X)]
        if it["unit"].startswith("Confezi"):    # "Confezio" e sotto "ne"
            words = [w for w in words if "Confezione" != it["unit"] + w.text]
        if it["split"]:
            words = [w for w in words if w.x0 < _SECOND] + [w for w in words if w.x0 >= _SECOND]
        label, unit = canonical(it["group"], _text(words),
                                "Confezione" if it["unit"].startswith("Confezi") else it["unit"])
        if (it["group"], label) in found:
            raise ValueError(f"'{name}': voce doppia {it['group']} > {label!r}")
        low, high = prices[-2:]
        before = prices[:2] if n == 4 else (None, None)
        found[it["group"], label] = Entry(it["page"], (it["group"],), label, unit, day, low, high,
                                          prev_day if n == 4 else None, *before)
    if not found:
        raise ValueError(f"'{name}': nessun prezzo")
    return FileMetadata(name, "PDF", int(re.search(r"_n(\d+)", name)[1]), day), list(found.values())


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se qualcosa non torna, vedi ``parse_pages``."""
    return parse_pages(read_pages(path), path.name)
