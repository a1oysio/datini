"""Da un listino PDF della Borsa Merci di Torino alle sue righe di prezzo.

Il listino ha quattro gruppi (cereali e farine; semi, farine di estrazione e
foraggi secchi; risi e legumi; sementi, foraggi, sacchi, anticrittogamici,
fertilizzanti) in una tabella a due colonne di testo -- MERCI e SPECIFICAZIONI --
e poi "Rilevazione del <precedente>" e "Rilevazione del <corrente>", ognuna con
"da €" e "a €", piu' la variazione.  I prezzi sono €/t, base Torino, IVA esclusa.

Per leggerlo:

* **Le colonne si trovano per coordinate.**  I due prezzi di una rilevazione
  stanno sotto la sua data: a sinistra del punto medio fra le due date c'e' la
  precedente, a destra la corrente, e oltre la corrente le variazioni, che si
  scartano.  Il testo a sinistra dei prezzi e' diviso fra MERCI e SPECIFICAZIONI
  dall'ascissa a cui cominciano la maggior parte delle specificazioni.
* **Le merci sono un'etichetta in maiuscolo (titolo) e una in minuscolo
  (categoria), valide finche' non ne arriva un'altra.**  Una categoria puo' andare
  a capo ("Cascami di frumento" / "tenero"): le righe senza prezzi si
  accumulano e finiscono davanti alla prossima voce.
* **Una specificazione e' il genitore di quelle rientrate sotto**, che abbia i
  prezzi o no: "estero - francese" / "a) comune p.s. 62/63%", ma anche
  "farinaccio - rinfusa" / "- sacco", che e' "farinaccio - sacco".
* ``NQ`` (non quotato) e i trattini sono prezzi assenti.  Le note "(3)" si tolgono.

Come per Foggia, i listini non hanno codici: la voce e' la coppia (percorso,
nome) e il codice lo assegna la pipeline.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from exchanges import FileMetadata
from exchanges.bologna.fetcher import _month
from exchanges.bologna.layouts.base import Entry, clean
from exchanges.bologna.pdfwords import Page, Word, read_pages
from exchanges.bologna.table import parse_number
from exchanges.torino.aliases import canonical

_DATE = re.compile(r"^\d{2}/\d{2}/\d{4}$")
_TITLE = re.compile(r"LISTINO\s+SETTIMANALE\s+N\W*\s*(\d+)", re.IGNORECASE)
_ISSUED = re.compile(r"\bdel\s+(\d{1,2})\W*\s+([a-zà]+)\s+(\d{4})", re.IGNORECASE)
_GROUP = re.compile(r"^\d\W*\s*GRUPPO\b", re.IGNORECASE)
# Un prezzo (anche "1.035,00" o col suffisso N dei nominali), "NQ", trattini.
# Le migliaia col punto o senza (1.100,00 e 1100,00); i decimali possono mancare, e un prezzo nominale si porta appresso la sua N,
# anche attaccata: 346, 273"N", 390"N, 278(N).
_PRICE = re.compile(r"""^(?:(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?(?:["(]?N[")]?)?|n\.?q\.?|-{2,})$""",
                    re.IGNORECASE)
_END = re.compile(r"^(PREZZI DI LIBERO MERCATO|\(1\)\s)", re.IGNORECASE)
_HEAD = re.compile(r"€|Rilevazione|Variazione|^MERCI\b", re.IGNORECASE)
# Dove una voce con prezzi si divide in "genitore" e variante, per le righe rientrate
# sotto: "farinaccio - rinfusa" / "- sacco", "Canadese a) Western…" / "b) Utility".
_SPLIT = re.compile(r"\s(?:-\s(?=[A-Za-zà-ÿ])|[a-z]\)\s)")
# Listini che sbagliano la propria data, anche sulle colonne: (numero, data stampata)
# -> (data vera, data della rilevazione precedente).  Il n. 39 del 2015 esce il 15
# ottobre (cosi' nell'elenco del sito, e il n. 40 lo conferma) ma si dice del 15 settembre.
_MISDATED = {(39, date(2015, 9, 15)): (date(2015, 10, 15), date(2015, 10, 8))}
# I grani teneri esteri.  Le etichette "Nazionali"/"Esteri" sono centrate in
# verticale sul loro blocco, quindi non dicono da quale riga valgono: lo dice il nome.
_FOREIGN = re.compile(r"(canadese|statunitense|francese|comunitar)", re.IGNORECASE)
# Quanto a destra di MERCI cominciano le specificazioni, almeno.
SPEC_MIN = 50.0
# Un richiamo di nota incollato alla specificazione: "(3)farinetta".
_GLUED = re.compile(r"^\(\d+\)(?=[^\W\d])")
# I titoli ("FRUMENTI TENERI", "SACCHI") sono tutti maiuscolo.
_UPPER = re.compile(r"^[^a-zà-ÿ]*[A-ZÀ-Ý]{2}[^a-zà-ÿ]*$")


def _issued(page: Page) -> tuple[Optional[date], Optional[int]]:
    text = " ".join(w.text for r in page.rows() for w in r)
    num = _TITLE.search(text)
    d = _ISSUED.search(text)
    month = _month(d[2]) if d else None
    if not (d and month):
        return None, None
    try:
        return date(int(d[3]), month, int(d[1])), int(num[1]) if num else None
    except ValueError:
        return None, None


def parse_file(path: Path) -> tuple[FileMetadata, list[Entry]]:
    """Legge un listino.  Solleva ValueError se non trova la data, se non ci sono
    prezzi o se le colonne dicono un'altra settimana."""
    return parse_pages(read_pages(path), path.name)


def parse_pages(pages: list[Page], name: str) -> tuple[FileMetadata, list[Entry]]:
    """Come ``parse_file``, dalle pagine gia' estratte."""
    issue, number = _issued(pages[0]) if pages else (None, None)
    if issue is None:
        raise ValueError(f"'{name}': data del listino non trovata")
    entries: list[Entry] = []
    state = _State()
    for page in pages:
        if _read_page(page, state, entries):
            break
    if not entries:
        raise ValueError(f"nessun prezzo trovato in '{name}'")
    wrong = sorted({str(e.date) for e in entries if e.date != issue})
    if wrong:
        raise ValueError(f"'{name}' e' del {issue} ma le colonne dicono {', '.join(wrong)}")
    if (number, issue) in _MISDATED:
        issue, previous = _MISDATED[number, issue]
        entries = [replace(e, date=issue, prev_date=previous) for e in entries]
    for e in entries:
        e.path, e.name = canonical(e.path, e.name)
    return FileMetadata(name, "PDF", number, issue), entries


class _State:
    """Quello che passa da una pagina all'altra: la tabella continua."""

    def __init__(self) -> None:
        self.group = ""
        self.title = ""
        self.sub = ""
        self.pending: list[str] = []        # pezzi di categoria in attesa del prezzo
        # Genitori delle righe rientrate: (ascissa, testo, marcatore).  Il marcatore
        # dice quali figli lo ereditano: "-" o "a)", None per tutti.
        self.parents: list[tuple[float, str, Optional[str]]] = []
        self.after_title = False            # la riga prima era un titolo con prezzi
        self.cols = None                    # colonne dell'ultima testata, per le pagine senza
        self.done = False                   # visto il piede della tabella


def _date(text: str) -> date:
    return datetime.strptime(text, "%d/%m/%Y").date()


def _columns(rows: list[list[Word]], start: int) -> Optional[tuple[date, date, float, float, float]]:
    """Date delle due rilevazioni e ascisse: bordo sinistro, mezzo, bordo destro."""
    for row in rows[start:start + 4]:
        days = [w for w in row if _DATE.match(w.text)]
        if len(days) >= 2:
            a, b = sorted(days, key=lambda w: w.xc)[:2]
            half = (b.xc - a.xc) / 2
            return _date(a.text), _date(b.text), a.xc - half, (a.xc + b.xc) / 2, b.xc + half
    return None


def _pair(tokens: list[Word]) -> tuple[Optional[float], Optional[float]]:
    vals = [parse_number(re.sub(r"[^\d.,]", "", w.text)) if w.text[:1].isdigit() else None
            for w in sorted(tokens, key=lambda w: w.x0)]
    vals = [v or None for v in vals]    # "0,00" e' non quotato
    if len(vals) >= 2:
        return vals[0], vals[1]
    if len(vals) == 1 and vals[0] is not None:
        return vals[0], vals[0]
    return None, None


def _read_page(page: Page, st: _State, out: list[Entry]) -> bool:
    if st.done:
        return True
    rows = page.rows()
    head = next((i for i, r in enumerate(rows)
                 if {"MERCI", "SPECIFICAZIONI"} <= {w.text for w in r}), None)
    if head is not None:
        cols = _columns(rows, head)
        if cols is None:
            return False
        st.cols = cols + (next(w.x0 for w in rows[head] if w.text == "MERCI"),)
    elif st.cols is None:
        return False
    else:
        head = -1                       # nel 2011 la testata e' solo nella prima pagina
    prev, cur, left, mid, right, cat_x = st.cols

    body: list[tuple[list[Word], list[Word], list[Word], list[Word]]] = []
    for row in rows[head + 1:]:
        text = " ".join(w.text for w in row)
        if _END.match(text):
            st.done = True
            break
        if any(_HEAD.search(w.text) for w in row) or all(_DATE.match(w.text) for w in row):
            continue
        # I prezzi: parole a destra del bordo sinistro delle colonne.
        price = [w for w in row if w.xc >= left and _PRICE.match(w.text)]
        text_words = [w for w in row if w not in price and w.xc < left and w.text != "N"]
        body.append((text_words, [w for w in price if w.xc < mid],
                     [w for w in price if mid <= w.xc < right], price))

    # Dove cominciano le specificazioni: il primo punto a destra di MERCI che
    # apre piu' righe con prezzi.
    starts = Counter()
    for words, p, c, _ in body:
        if p or c:
            far = [w.x0 for w in words if w.x0 > cat_x + SPEC_MIN]
            if far:
                starts[round(min(far))] += 1
    spec_x = (starts.most_common(1)[0][0] - 2) if starts else cat_x + 80

    for words, p, c, _ in body:
        words = [replace(w, x0=max(w.x0, spec_x), text=_GLUED.sub("", w.text))
                 if _GLUED.match(w.text) else w for w in words]
        cat = clean(" ".join(w.text for w in words if w.x0 < spec_x))
        spec_words = [w for w in words if w.x0 >= spec_x]
        spec = clean(" ".join(w.text for w in spec_words))
        x0 = spec_words[0].x0 if spec_words else None
        priced = bool(p or c)

        if spec == "z":
            continue                    # le righe "z 0,00" di riempimento del 2011-2012
        if _GROUP.match(cat):
            # "1° GRUPPO - CEREALI" nel 2011, poi solo "1° GRUPPO".
            st.group, st.title, st.sub = cat.split(" - ")[0], "", ""
            st.pending, st.parents = [], []
            continue
        # Le note a se' stanti ("(alla rinfusa)", "(12)") non sono categorie.
        adjacent, st.after_title = st.after_title, False
        if cat and not re.fullmatch(r"\(.*\)", cat):
            if _UPPER.match(cat) and adjacent and priced and cat != st.title:
                # Nel 2011 la categoria e' in maiuscolo sotto il titolo: "FRUMENTI
                # TENERI" / "NAZIONALI".  Si porta in minuscolo come nei listini dopo.
                st.sub, st.pending = cat.capitalize(), []
            elif _UPPER.match(cat):
                st.title, st.sub, st.pending = cat, "", []
                st.after_title = priced
            else:
                st.pending.append(cat)
        if x0 is not None:
            st.parents = [q for q in st.parents if q[0] < x0 - 1]
        if not priced:
            if spec and x0 is not None:
                # "Canadese a) Western…" senza prezzi e' una voce vuota: ai figli
                # passa solo "Canadese", non tutta la riga.
                split = re.search(r"\S\s[a-z]\)\s", spec)
                dash = re.search(r"\S\s-\s(?=[A-Za-zà-ÿ])", spec)
                if split:
                    st.parents.append((x0, spec[:split.start() + 1], "a)"))
                elif dash:
                    # "superfini - Arborio" vuoto: ai "- Baldo" passa solo "superfini",
                    # ai "a) comune" sotto "estero - francese" tutta la riga.
                    st.parents += [(x0, spec, "not -"), (x0, spec[:dash.start() + 1], "-")]
                else:
                    st.parents.append((x0, spec, None))
            continue

        if st.pending:
            st.sub, st.pending = " ".join(st.pending), []
        kind = "a)" if re.match(r"[a-z]\)", spec) else "-" if spec.startswith("- ") else None
        name = " ".join([pt for _, pt, k in st.parents if k in (None, kind) or (k == "not -" and kind != "-")] + [spec]).strip() or st.sub
        if not name:
            continue
        # Stesso prodotto con o senza trattino e maiuscola, secondo l'anno.
        name = re.sub(r"^-\s*", "", name)
        name = name[:1].upper() + name[1:]
        if st.title == "FRUMENTI TENERI":
            st.sub = "Esteri" if _FOREIGN.match(name) else "Nazionali"
        # La voce che ha solo la categoria ("Lenticchie") e' la categoria.
        sub = "" if name == st.sub else st.sub
        path = tuple(x for x in (st.group, st.title, sub) if x)
        unit = "unknown" if re.search(r"SACCH", st.title, re.IGNORECASE) else "EUR/t"
        pl, ph = _pair(p)
        cl, ch = _pair(c)
        out.append(Entry(page.number, path, name, unit, cur, cl, ch, prev, pl, ph))
        split = _SPLIT.search(spec)
        if split and x0 is not None:
            st.parents.append((x0, spec[:split.start()], "a)" if split[0].strip() != "-" else "-"))
    return False
