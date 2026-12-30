"""Titoli, nomi e unita' del listino di Perugia."""
from __future__ import annotations

import re

# Inizio di ogni titolo del listino -> (livello, dicitura).  Un titolo di livello 1 chiude il
# livello 2; "" e' una precisazione che non serve.  Un titolo che manca qui e' un errore: le voci
# sotto finirebbero nel gruppo sbagliato.
TITLES: list[tuple[str, int, str]] = [
    ("FRUMENTI", 1, "Frumenti, produzione provincia di Perugia"), ("produzione Provincia", 0, ""),
    ("a) teneri", 2, "Teneri"), ("b) duri", 2, "Duri"),
    ("FRUMENTO TENERO PRODUZIONE ESTERA", 1, "Frumento tenero di produzione estera"),
    ("FARINE DI FRUMENTO", 1, "Farine di frumento"),
    ("a) di grano tenero", 2, "Di grano tenero"),
    ("b) di grano tenero ad alto", 2, "Di grano tenero ad alto tenore di glutine"),
    ("c) di grano duro", 2, "Di grano duro"),
    ("CASCAMI DI FRUMENTO", 1, "Cascami di frumento"), ("a) tenero", 2, "Tenero"), ("b) duro", 2, "Duro"),
    ("GRANTURCO", 1, "Granturco"), ("CEREALI MINORI", 1, "Cereali minori e leguminose"),
    ("SEMI OLEAGINOSI", 1, "Semi oleaginosi"), ("PRODOTTI TIPICI", 1, "Prodotti tipici umbri"),
    ("AGRICOLTURA BIOLOGICA", 1, "Agricoltura biologica, produzione locale"),
    ("FARINE PER USO", 1, "Farine per uso zootecnico"), ("LEGUMI", 1, "Legumi"),
    ("OLIO DI OLIVA", 1, "Olio di oliva"), ("a) sfuso", 2, "Sfuso in cisterna o in autobotte"),
    ("b) confezionato", 2, "Confezionato, da 1 a 5 litri"),
    ("OLIO DI SEMI", 1, "Olio di semi, sfuso"), ("OLIVE", 1, "Olive"),
    ("SEMENTI", 1, "Sementi"), ("a) in natura", 2, "In natura"), ("b) selezionate", 2, "Selezionate"),
    ("UVE", 1, "Uve, mosti e vini, produzione provincia di Perugia"),
    ("Uva per produzione di vini D.O.C.G.", 2, "Uva per vini D.O.C.G."),
    ("Uva per produzione di vini D.O.C.", 2, "Uva per vini D.O.C."),
    ("Uvaggi per produzione di vini D.O.C.G.", 2, "Uvaggi per vini D.O.C.G."),
    ("Uvaggi per produzione di vini D.O.C.", 2, "Uvaggi per vini D.O.C."),
    ("PRODUZIONE DI BIOGAS", 1, "Materie per biogas"), ("miscella di", 0, ""), ("prima difettosa", 0, ""),
    ("MATERIA PRIMA-SECONDA", 1, "Materie per biocarburanti"), ("BIOCARBURANTI", 0, ""),
    ("SPECIE E RAZZA", 1, "Bestiame"),
    ("da allevamento", 1, "Bestiame da allevamento"), ("da macello", 1, "Bestiame da macello"),
    ("Vitelli maschi – razza Chianina", 2, "Vitelli maschi, razza Chianina"),
    ("Vitelli maschi – razza Limousine", 2, "Vitelli maschi, razza Limousine"),
    ("Vitelli maschi – razza Charolais", 2, "Vitelli maschi, razza Charolais"),
    ("Vitelli prodotti incrocio maschi – razza Chianina", 2, "Vitelli maschi da incrocio, razza Chianina"),
    ("Vitelli prodotti incrocio maschi – razze diverse (*) - nati", 2,
     "Vitelli maschi da incrocio, razze diverse, nati e allevati in Italia"), ("Italia", 0, ""),
    ("Vitelli prodotti incrocio maschi – razze diverse (*) – importati", 2,
     "Vitelli maschi da incrocio, razze diverse, importati"),
    ("Baliotti", 2, "Baliotti"), ("Manze", 2, "Manze"), ("Vacche", 2, "Vacche"), ("Vitelloni", 2, "Vitelloni"),
    ("Razze diverse (nati", 2, "Vitelloni di razze diverse, nati e allevati in Italia"),
    ("Giovenche", 2, "Giovenche (scottone) nate in Italia"),
    ("SUINI", 2, "Suini"), ("OVINI", 2, "Ovini"), ("EQUINI", 2, "Equini"),
    ("ANIMALI DA CORTILE", 1, "Animali da cortile, peso vivo"), ("UOVA DI GALLINA", 1, "Uova di gallina"),
    ("(fresche", 0, ""), ("FIENO, PAGLIA", 1, "Fieno, paglia e scorte morte"), ("(Quotazioni riferite", 0, ""),
]

_UNIT = re.compile(r"\ba ?(gr|kg|qli|q\.li|q\.le|lt|decina)\b\.? ?\*?(?: ?\(\d+\))?$", re.IGNORECASE)
# Unita' e fattore: lo zafferano e' quotato al grammo, le uova alla decina.
_UNITS = {"gr": ("EUR/kg", 1000), "kg": ("EUR/kg", 1), "qli": ("EUR/100kg", 1), "q.li": ("EUR/100kg", 1),
          "q.le": ("EUR/100kg", 1), "lt": ("EUR/L", 1), "decina": ("EUR/100pz", 10)}


# N. 42 del 2025: le due righe del nome sono quasi alla stessa altezza e si leggono al contrario.
_SWAPPED = ("acidità) a kg. (con non più del 2% in peso di", "(con non più del 2% in peso di acidità) a kg.")


def title(text: str) -> tuple[int, str]:
    for start, level, label in TITLES:
        if text.startswith(start):
            return level, label
    raise ValueError(f"titolo sconosciuto {text!r}")


def canonical(path: tuple[str, ...], raw: str) -> tuple[tuple[str, ...], str, str, int]:
    """``(percorso, nome, unita', fattore)`` dalla voce com'e' stampata, con i puntini di guida."""
    text = " ".join(re.sub(r"…[….]*|\.{2,}[….]*", " ", raw).split())
    if text.startswith(("mosto ", "vino ")):        # senza titolo proprio, sotto gli uvaggi
        path = (path[0], "Mosti e vini")
    text = text.replace(*_SWAPPED)
    m = _UNIT.search(text)
    if m:
        unit, factor = _UNITS[m[1].lower()]
        text = text[:m.start()]
    elif "(a mc.)" in text:
        unit, factor = "EUR/m3", 1
    elif re.search(r"\bcad\.$", text):
        unit, factor = "EUR/pz", 1
    elif path[0].startswith(("Bestiame", "Animali")):
        unit, factor = "EUR/kg", 1
    else:
        unit, factor = "EUR/t", 1
    text = re.sub(r"\((?:\d|\*+)\)|\*+", " ", text)         # richiami di nota
    text = re.sub(r"– cad\.$|\(a mc\.\)", " ", text.strip())    # sta gia' nell'unita'
    text = text.replace("t ritello", "tritello")
    text = re.sub(r"\.? ?(\d)° ?qualità", r" \1° qualità", text)
    text = re.sub(r"\( ", "(", " ".join(text.split()))
    return path, re.sub(r" ([,.)])", r"\1", text).strip(" .–-,"), unit, factor
