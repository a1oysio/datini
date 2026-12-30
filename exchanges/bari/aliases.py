"""Nomi, gruppi e unita' di Bari, uguali da un anno all'altro.

La fonte abbrevia in modo diverso di anno in anno ("PROD.NE NAZ.LE", "F.CO") e qualche PDF
spezza le parole ("um idita'"): qui si riportano alla stessa forma.  Un cambio di qualita' (peso
specifico, proteine, resa) resta una voce nuova, come nelle altre borse.
"""
from __future__ import annotations

import re

_SPELLING = [(re.compile(a), b) for a, b in (
    (r"\s+", " "), (r"PORTO B ARI", "PORTO BARI"),
    # Parole spezzate da qualche PDF del 2020 e 2021.
    (r"\bm (?=ax|in\b)", "m"), (r"\bK g\b", "Kg"), (r"\bum idità", "umidità"), (r"\bim purità", "impurità"),
    (r"\bq ualità", "qualità"), (r"(?<=\d)m m\b", "mm"), (r"Prezzem olo", "Prezzemolo"), (r"Marrow fats", "Marrowfats"),
    (r"\(\*\)|\*|\"|n\.q,", " "),
    (r"PROD\.NE|PROD\.(?= NAZ)", "PRODUZIONE"), (r"NAZ\.LE", "NAZIONALE"),
    (r"F\.CO P\.ZA|FRANCO PARTENZA|f\.co partenza|F\.CO PARTENZA", "franco partenza"), (r"F\.CO", "FRANCO"),
    (r"(PRODUZIONE )?(DA )?AGRICOLTURA BIOLOGICA NAZIONALE", "PRODUZIONE NAZIONALE"),
    (r"PROVINCIA(?= QUAL)", "PROV."), (r"D' (?=IMP)", "D'"), (r"IMPURITA'|impurità(?: max)?(?= \d)", "impurità max"),
    (r"QUALITA' MEDIA (?:franco partenza|FRANCO$)", "franco partenza, qualità media"),
    (r"(?<=franco partenza),? (?=impurità|[Qq]ualità)", ", "), (r"Qualità media", "qualità media"),
    (r"\(ZONA.*", "(ZONA BARI, BAT, LUCANIA)"),
    (r"in sacco da 25Kg|IN SACCO DA KG 25", "in sacco da 25 kg"),
    # Le specifiche dei frumenti, scritte in tre modi.
    (r";", ","), (r"peso (?:specifico|specif\.|spec\.)", "peso spec."), (r"\b[Pp]rot\. ?(?:[Mm]inimo|[Mm]in\.)", "proteine min"),
    (r"Kg ?(?=\d)", "Kg "), (r"bianconato (\d+%) max", r"bianconato max \1"), (r"\bda (?=Kg \d)", ""),
    (r"(Kg \d+) e oltre", r"\1"), (r"proteine min(\.| )+", "proteine min "), (r"(?<=\d),[05]0(?= ?%)", lambda m: m[0][:2].replace(",0", "")),
    (r"Buono Merc\.", "Buono Mercantile"), (r"(?<=Mercantile)(?= minimo)|(?<=Mercantile) (?=minimo)", " "),
    (r"minimo (?:kg )?(?=7\d)", "minimo kg "), (r"centro-sett\.", "centro-settentrionale"),
    (r"\b[Ss]pagnolo\b", "spagnolo"), (r"\bFrancese\b", "francese"), (r"\bcanadese\b", "Canadese"),
    (r"^((?:Buono )?Mercantile|Fino):? +(?:peso spec\. )?(?:minimo kg|Kg/hl) (\d+)(?: min)?$", r"\1, peso spec. min kg/hl \2"),
    (r"qualità media (?=uso)", "qualità media, "), (r"(?<=25 kg) (?=franco)", ", "),
    # Olio.
    (r"(?<=base 3%); (?=max)|(?<=base 3%), (?=max)", " "),
    (r"\bcon (?=acidità)", ""), (r"ISO ?22005", "ISO 22005"),
    (r" +%", "%"), (r" +,", ","), (r",(?=[^\s\d])", ", "), (r"\s+", " "))]

UNITS = {"cereali": "EUR/t", "olio": "EUR/kg", "ahl": "EUR/hL", "agretgpr": "EUR/grado-hL", "aql": "EUR/100kg",
         "agrbè": "EUR/grado-100kg", "kgnetto": "EUR/kg", "apezzo": "EUR/pz"}

# Il gruppo di ogni voce dell'ortofrutta (vedi parser.py).  Una varieta' nuova senza il suo
# gruppo resta sotto "Ortofrutta": va aggiunta qui.
GROUPS = {voce: gruppo for gruppo, voci in {
    "Insalata": "Indivia Scarola|Trocadero|Lollo|Lollo rosso|Romana",
    "Funghi": "Cardoncelli|Prataioli|Pleurotus",
    "Anguria": "con semi|senza semi",
    "Melone": "Cantalupo|Giallo",
    "Ciliegie": "da industria|da tavola Bigareau|Giorgia|Giorgia e altre varietà|Ferrovia",
    "Uva da tavola": "Apirene Sugarone|Apirene Crimson|Black Magic|Regina della Puglia-Pizzutella|Victoria|Italia|"
                     "Red Globe|Palieri|Apirene Bianche/Sugarone|Apirene Rosse/Crimson|Apirene Nere|Sugarone|"
                     "Apirene Bianche|Blackout Magic",
    "Fioroni": "bianchi|neri"}.items() for voce in voci.split("|")}

_AREAS = {"cereali": "Cereali", "olio": "Oli e olive", "vino": "Vini, uve e mosti",
          "ortofrutta-e-mandorle": "Mandorle"}


# Voci scritte in un altro modo, con la stessa merce e lo stesso prezzo.
RENAMES = {
    ("MOSTI", "IGT/IGP"): "Mosti IGT/IGP", ("MOSTI", "IGT/IGP Moscato"): "Mosto IGT/IGP Moscato",
    ("MOSTI", "Muti bianchi"): "Mosti muti bianchi", ("MOSTI", "Muti rossi"): "Mosti muti rossi",
    ("FAVINO PRODUZIONE NAZIONALE RINFUSA franco partenza", "Favino bianco"): "bianco",
}


def spell(text: str) -> str:
    for pattern, new in _SPELLING:
        text = pattern.sub(new, text)
    return text.strip(" ,")


def canonical(category: str, area: str, title: str, name: str, unit: str) -> tuple[tuple[str, ...], str, str]:
    """``(percorso, nome, unita')`` di una voce."""
    title, name = spell(title), spell(name)
    if category == "ortofrutta-e-mandorle" and area.startswith("PRODOTTI"):
        name = re.sub("^(?:" + "|".join(set(GROUPS.values())) + ") ", "", name)
        name = name.replace("Apirene nere", "Apirene Nere")
        path = ("Ortofrutta", GROUPS.get(name, ""))
        if unit.lower().startswith("gabbia"):
            name, unit = f"{name}, {unit.lower()}", "a pezzo"
    else:
        path = (area.capitalize() or _AREAS[category], title or ("SGUSCIATE" if name == "prezzo base resa" else ""))
        if title.startswith("OLIVE DA OLIO"):
            unit = "a Ql."       # "Prezzi in Euro al Q.le", sopra la testata
        name = RENAMES.get((title, name), name)
    # "FAVE … franco partenza Sgusciate": titolo e voce a volte su una riga, a volte su due.
    m = re.fullmatch(r"([A-ZÀ' ]+ franco partenza) (bianco rugoso|bianco|Sgusciate)", name)
    if m:
        path, name = (path[0], m[1]), m[2]
    key = re.sub(r"[^a-zè]", "", unit.lower())
    kind = "cereali" if category == "ortofrutta-e-mandorle" else category     # mandorle: alla tonnellata
    return tuple(filter(None, path)), name, UNITS[key or kind]
