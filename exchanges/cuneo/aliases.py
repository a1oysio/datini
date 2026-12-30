"""Percorso e nome delle voci di Cuneo, con le diciture diverse riportate a una sola.

Come per Pavia, una vecchia dicitura continua nella nuova solo se il primo listino con il
nome nuovo riporta sotto di lui il prezzo di quella vecchia.  Dove la rilevazione
precedente non c'e' (ortofrutta, vini, uve, nocciole) si uniscono solo i refusi.
"""
from __future__ import annotations

import re
from typing import Optional

# Categoria del portale -> inizio del percorso.  I gruppi si aggiungono in coda, tranne
# dove il titolo del gruppo ripete quello del listino (_FLAT).
ROOTS = {
    "8": "Cereali e derivati",
    "9": "Ortofrutta all'ingrosso, media mensile",
    "10": "Frutta all'ingrosso",
    "11": "Miele",
    "12": "Avicoli, conigli e uova",
    "13": "Lattiero-caseari",
    "14": "Bestiame",
    "15": "Suini",
    "16": "Carcasse bovine",
    "21": "Uve da vino",
    "22": "Vini DOC e DOCG",
    "26": "Avicunicoli macellati",
    "27": "Salumi",
    "28": "Ortaggi alla produzione",
    "29": "Tartufi",
    "36": "Frutta alla produzione",
    # Le nocciole passano di listino in listino; dal settembre 2021 l'IVA e' esclusa.
    "35": "Nocciole > IVA compresa",
    "37": "Nocciole > IVA compresa",
    "38": "Nocciole > IVA esclusa",
    "39": "Nocciole > IVA esclusa",
}
_FLAT = {"11", "22", "26", "27", "28", "29", "35", "37", "38", "39"}

# Inizio del titolo, in minuscolo -> titolo.
_GROUPS = (
    ("frumento", "Frumento"),
    ("legumi secchi", "Legumi secchi e derivati"),
    ("pere", "Pere"),
    ("altri volatili", "Altri volatili"),
    ("uova fresche", "Uova fresche di gallina"),
    ("formaggi 1", "Formaggi 1^ qualità, in forme intere non confezionate"),
    ("a - uva", "Vini DOCG"),
    ("b - uva", "Vini DOC"),
    ("bovini da allevamento > ", "Bovini da allevamento > "),
    ("bovini da macello razza piemontese > ", "Bovini da macello > Razza Piemontese > "),
    ("razza blonde d'aquitaine (garonnese) > ", "Bovini da macello > Razza Blonde d'Aquitaine (Garonnese) > "),
    ("limousine > ", "Bovini da macello > Limousine > "),
    ("charolaise > ", "Bovini da macello > Charolaise > "),
    ("blu belga > ", "Bovini da macello > Blu Belga > "),
    ("razza frisona > ", "Bovini da macello > Razza Frisona > "),
    ("incroci altre razze > ", "Bovini da macello > Incroci di razze francesi > "),
    ("incroci di razze francesi > ", "Bovini da macello > Incroci di razze francesi > "),
)

# (categoria, vecchia dicitura) -> nuova
_RENAMED = {
    "8": {
        "Nazionale tenero panificabile peso sp. 76/78 DON Max 1.250": "Nazionale tenero panificabile peso sp. 76/78",
        "Nazionale tenero biscottiero peso sp. 73/75 DON Max 1.250": "Nazionale tenero biscottiero peso sp. 73/75",
        "Thai Bonnet": "Lungo B",
        "Orzo nazionale pesante peso sp. 64/66": "Orzo nazionale pesante",
        "Orzo nazionale base peso sp. 60/63": "Orzo nazionale base",
    },
    "9": {"Insalata invidia": "Insalata indivia"},
    "10": {
        "Fuji 70/80, colore 30/59": "Fuji 70/80, colore 30/59%",
        "Granni Smith 70/80": "Granny Smith 70/80",
        "Granni 70/80": "Granny Smith 70/80",
        "Ramassjn": "Ramassin",
        "Ramassjn - rinfusa": "Ramassin - rinfusa",
    },
    "11": {"Polline deumidificato (sacchi da 5 kg.)": "Polline deumidificato (sacchi da 5 kg)",
           "Tarassaco": "Tarassaco (quantitativi > 20 q.li)",
           "Tarassaco (quantitativi >20 q.li)": "Tarassaco (quantitativi > 20 q.li)"},
    "12": {"Galletti tipo Livornesi": "Galli tipo Livornesi",
           "Galletti Golden Comet": "Galli Golden Comet",
           "Faraone di allevamento intensivo": "Faraone di allevamento tradizionale"},
    "14": {
        "Maschi 1^ qualità": "1^ qualità",
        "Maschi 2^ qualità": "2^ qualità (incroci di razze da latte)",
        "Vitello ( oltre a 45 Kg )": "Vitello (oltre 48 Kg)",
        "Vitello ( oltre a 48 Kg )": "Vitello (oltre 48 Kg)",
        "Vitello ( oltre 48 Kg )": "Vitello (oltre 48 Kg)",
        "Vitello ( fino a 45 Kg )": "Vitello (fino a 48 Kg)",
        "Vitello ( fino a 48 Kg )": "Vitello (fino a 48 Kg)",
        "Vitello incrocio con piemontese maschio": "Vitello incrocio 1^ categoria",
        "Vitello incrocio con piemontese femmina": "Vitello incrocio 2^ categoria",
        "Vitello incrocio con piemontese 1^ categoria": "Vitello incrocio 1^ categoria",
        "Vitello incrocio con piemontese 2^ categoria": "Vitello incrocio 2^ categoria",
        "Femmine (da 420 a 520 Kg.)": "Femmine (da 480 a 530 Kg.)",
        "Femmine (da 400 a 480 Kg.)": "Femmine (da 480 a 520 Kg.)",
        "Agnello da latte": "Agnello da latte fino a 22 kg",
        "Agnellone": "Agnellone superiore ai 22 kg",
        "Pecora": "Pecora da 60 a 80 kg",
        "da 4 a 6 denti": "da 24 a 48 mesi",
    },
    "26": {"Polli pesanti bianchi": "Polli pesanti bianchi eviscerati",
           "Polli pesanti gialli": "Polli pesanti gialli eviscerati",
           "Faraone": "Faraone tradizionali"},
    "28": {"Spinacci": "Spinaci"},
}
# Stesse parole in gruppi diversi: vale solo per il vitellone della coscia e gli slattati.
_COSCIA = {
    "Femmine (da Kg. 350 a Kg. 430)": "Femmine (da Kg. 400 a Kg. 450)",
    "Femmine (da Kg. 430 a Kg. 520)": "Femmine (da Kg. 450 a Kg. 550)",
    "Maschi (da Kg. 500 a Kg. 600)": "Maschi (oltre 550 kg.)",
    "Maschi (da Kg. 550 a Kg. 650)": "Maschi (oltre 550 kg.)",
    "Maschi (oltre 600 Kg.)": "Maschi (oltre 650 Kg.)",
}
_SLATTATI = {
    "Maschi da Kg.160 a Kg. 220": "Maschi da Kg. 180 a Kg. 220",
    "Maschi da Kg.180 a Kg. 220": "Maschi da Kg. 180 a Kg. 220",
    "Femmine da Kg. 140 a Kg. 200": "Femmine da Kg. 180 a Kg. 220",
}
_BEANS = ("cassette", "sacchi", "Mercato ")


def _wine(name: str) -> str:
    name = name.replace("D.OC.", "D.O.C.").replace("ALBAD.", "ALBA D.").replace("BARBAERSCO", "BARBARESCO")
    name = name.replace("SUPERIODRE", "SUPERIORE").replace("ATTO BAR", "ATTO A BAR").replace(" di ", " DI ")
    name = re.sub(r"D\.O\.C\.G(?= )", "D.O.C.G.", name)
    name = re.sub(r"^LANGHE NEBBIOLO (?=\d)", "LANGHE NEBBIOLO D.O.C. ", name)
    # La Barbera d'Alba e' una DOC e il Roero Arneis una DOCG, anche dove la fonte li scambia.
    name = re.sub(r"^(BARBERA D'ALBA) D\.O\.C\.G\.", r"\1 D.O.C.", name)
    return re.sub(r"^(ROERO ARNEIS) D\.O\.C\. ", r"\1 D.O.C.G. ", name)


def canonical(category: str, group: str, name: str, note: str = "") -> Optional[tuple[str, str]]:
    """``(percorso, nome)`` di oggi; None per i titoli rimasti fra le righe."""
    if name.endswith(":"):
        return None                     # "Fagioli secchi:", con le celle dei prezzi vuote
    # Il portale scrive "?" al posto di apostrofi e virgolette tipografiche.
    name = re.sub(r"(?<=\w)\?(?=\w)", "'", name).replace("?", "")
    name = " ".join(re.sub(r"\(1\)$", "", name.removeprefix("- ")).split())
    name = name.replace("R.Delicious", "R. Delicious")
    group = " > ".join(g.rstrip(" :") for g in group.replace(" ? ", " - ").split(" > "))
    root = ROOTS[category]

    for start, title in _GROUPS:
        if group.lower().startswith(start):
            rest = group[len(start):] if title.endswith("> ") else ""
            group = title + rest.replace("Bestiame da macello > ", "").removeprefix("Bestiame da macello")
            break
    group = " > ".join(g.capitalize() if g.isupper() else g for g in group.split(" > ") if g)
    group = group.replace("Razza blonde d'aquitaine (garonnese)", "Razza Blonde d'Aquitaine (Garonnese)")

    if category == "8":
        if name == "Crusca":
            name = f"Crusca ({'in sacchi' if note.lower().startswith('sacco') else 'rinfusa'})"
        if group.startswith("Legumi") and name.startswith(_BEANS):
            name = f"Fagioli freschi, {name}"
        # Dal luglio 2021 il peso specifico segue il raccolto e la voce resta una.
        name = re.sub(r"^(Orzo nazionale (?:pesante|leggero)) p\.?s\. ?\d.*", r"\1", name)
        name = re.sub(r"^Orzo estero .*", "Orzo estero peso sp. 64/65", name)
    elif category == "10":
        if name.startswith("Nocciola"):
            root, group = "Nocciole > IVA compresa", ""
            name = name.replace(" (prezzi alla produzione)", "")
        elif group == "Ortaggi":
            root, group = "Ortaggi all'ingrosso", ""
    elif category == "12" and name in ("Piccioni", "Capponi"):
        group = "Altri volatili"
    elif category == "14":
        if "Razza Ovino Caprino" in group:
            root, group = "Bestiame > Ovini e caprini", ""
        elif name.startswith("Vitelli (Sanati)"):
            group = group.replace("Vacche", "Vitelli")
        if group.endswith("Vitellone inferiore a 24 mesi > Della coscia"):
            name = _COSCIA.get(name, name)
        elif group.endswith("Slattati della coscia"):
            name = _SLATTATI.get(name, name)
    elif category == "21":
        name = re.sub(r" con menzione(?: aggiuntiva)?$", " con menzione", name, flags=re.IGNORECASE)
    elif category == "22":
        name = _wine(name)
    elif category == "27" and name.startswith("Prosciutto Cotto"):
        name = f"{name} ({note})"
    if root.startswith("Nocciole"):
        name = re.sub(r"^Nocciola (piemonte|tonda)", lambda m: "Nocciole " + m[1].title(), name, flags=re.IGNORECASE)
        name = name.replace("gentile trilobata", "Gentile Trilobata")
        # Prezzo al chilo o a punto di resa: fino al 2020 ci sono tutti e due.
        if category in ("37", "38", "39"):
            name += " - punto resa"
    if category in _FLAT:
        group = ""
    name = name[:1].upper() + name[1:]
    return " > ".join(filter(None, (root, group))), _RENAMED.get(category, {}).get(name, name)
