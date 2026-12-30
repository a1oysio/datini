"""Da un listino PDF dell'Associazione Granaria di Milano alle sue righe di prezzo.

Due pagine, ognuna con due tabelle affiancate: minimo e massimo della settimana
precedente, di quella corrente e la variazione, che si scarta.  L'ossatura e' quella
di Bologna, quindi la leggono ``exchanges.bologna.table`` e ``Layout``; qui sta quello
che Milano ha di suo.

* **I titoli sono numerati e in maiuscolo** ("9. GRANTURCO/MAIS").  Il numero cambia
  quando si aggiunge un comparto e si toglie.  Il primo ha una nota stampata sopra
  l'ultima lettera ("NAZIONALse W inferiore…").
* **I richiami alle note** ("(A; 9.2; 9.7)", "(26)") cambiano da un anno all'altro: si
  tolgono i numeri e restano le lettere, che dicono l'origine: (A) Italia, (B) Unione
  Europea, (C) resto del mondo.
* **Sotto ogni frumento c'e' una riga di specifiche** ("1.2 peso spec. min. 80…"): non e'
  una voce.  Con LEGENDA la tabella finisce.
* **La resa del riso** ("(r 55-58)", o "(r xx-xx)" finche' il raccolto non c'e') cambia
  ogni anno e non entra nel nome: spezzerebbe la serie a ogni raccolto.
* **"######"** e' una cella troppo stretta per il suo numero: prezzo assente.
* **Una variazione al posto del prezzo.**  Se la settimana prima la cella era "NQ" il
  foglio di calcolo ci scrive a volte la sola variazione ("453 - 6"): si scarta quello
  che e' meno di un decimo dell'altro estremo.  Il listino dopo lo conferma.
"""
from __future__ import annotations

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

from exchanges import FileMetadata
from exchanges.bologna import table
from exchanges.bologna.layouts.base import Entry, Layout, clean
from exchanges.bologna.pdfwords import Page, read_pages
from exchanges.milano.aliases import canonical

_STAMP = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_NOTE = re.compile(r"\s*\(([^()]*)\)")
_REFS = re.compile(r"[A-D]|\d+(?:\.\d+)?")
_YIELD = re.compile(r"\s*\(\s*(?:r\.?\s*)?(?:xx|\d\d)\s*-\s*(?:xx|\d\d)\s*\)")
_NUMBERING = re.compile(r"^\d+(?:\.\d+)?\.?\s+(?=[A-Z])|^\d\.(?=[A-Z])")


def _strip_refs(name: str) -> str:
    """Toglie i numeri di nota fra parentesi e lascia le lettere dell'origine."""
    def one(m: re.Match) -> str:
        parts = [p for p in re.split(r"[;,\s]+", m[1]) if p]
        if not parts or not all(_REFS.fullmatch(p) for p in parts):
            return " " + m[0].strip()       # "(r 55-58)": e' del nome
        origin = [p for p in parts if p.isalpha()]
        return f" ({','.join(origin)})" if origin else ""
    return clean(_NOTE.sub(one, name))


def _title(name: str) -> str:
    """Il titolo senza il numero, le note e quello che gli e' stampato accanto."""
    words = []
    for w in _NUMBERING.sub("", _strip_refs(name)).split():
        if re.search(r"[a-z]", w):
            break
        words.append(w)
    title = " ".join(words)
    if "FRUMENTI TENERI NAZ" in name:
        title = "FRUMENTI TENERI NAZIONALI"
    return re.sub(r"\bOLII\b", "OLI", title)


class Milano(Layout):
    name = "milano"
    stop = re.compile(r"^LEGENDA")

    def is_heading(self, name: str) -> bool:
        return len(re.sub(r"[^A-Z]", "", _title(name))) >= 4

    def is_sub(self, name: str) -> bool:
        return name.startswith(("Produzione ", "Mais trinciato"))

    def heading(self, name: str, previous: str, seen: set[str]) -> str:
        return _title(name)

    def rename(self, row: table.Row, name: str, st) -> str:
        return clean(_YIELD.sub("", _NUMBERING.sub("", _strip_refs(name))))


def _tidy(page: Page) -> Page:
    """Toglie il segno staccato dal suo numero ("- 20": e' una variazione, e vedi sopra)
    e svuota le celle "######"."""
    words = []
    for row in page.rows():
        for w, after in zip(row, row[1:] + [None]):
            if w.text == "-" and after and after.x0 - w.x1 > 8 and table.parse_number(after.text):
                continue
            words.append(replace(w, text="n.q.") if re.fullmatch(r"#+", w.text) else w)
    return replace(page, words=words)


def _drop_change(low: float | None, high: float | None) -> tuple[float | None, float | None]:
    if low and high:
        return (low if low >= high / 10 else None), (high if high >= low / 10 else None)
    return low, high


def _issued(pages: list[Page]) -> date | None:
    """La data della riunione, dalle colonne.  Le testate dicono "29-dic" senza anno;
    l'anno viene dalla data di stampa a pie' di pagina, che e' dello stesso giorno o di
    poco dopo."""
    stamps = [_STAMP.match(w.text) for p in pages for w in p.words]
    days = [date(int(m[3]), int(m[2]), int(m[1])) for m in stamps if m]
    if not days:
        return None
    for page in pages:
        for h in table.find_headers(page):
            table.read_dates(page, h, days[-1])
            if h.current:
                return h.current
    return None


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se non trova la data o i prezzi, o se due
    voci finiscono con lo stesso nome."""
    return parse_pages(read_pages(path), path.name)


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    """Come ``parse_file``, dalle pagine gia' estratte."""
    pages = [_tidy(p) for p in pages]
    issue = _issued(pages)
    if issue is None:
        raise ValueError(f"'{name}': data del listino non trovata")
    entries = Milano().entries(pages, issue)
    if not entries:
        raise ValueError(f"nessun prezzo trovato in '{name}'")
    wrong = sorted({str(e.date) for e in entries if e.date != issue})
    if wrong:
        raise ValueError(f"'{name}' e' del {issue} ma le colonne dicono {', '.join(wrong)}")
    for e in entries:
        e.path, e.name = canonical(e.path, e.name)
        e.low, e.high = _drop_change(e.low, e.high)
        e.prev_low, e.prev_high = _drop_change(e.prev_low, e.prev_high)
    keys = [(e.path, e.name) for e in entries]
    twice = {k for k in keys if keys.count(k) > 1}
    if twice:
        raise ValueError(f"'{name}': voci doppie {sorted(twice)}")
    return FileMetadata(name, "PDF", issue.isocalendar()[1], issue), entries
