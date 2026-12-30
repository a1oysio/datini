"""Diciture diverse dello stesso prodotto, riportate all'ultima usata.

Si uniscono solo le riscritture (abbreviazioni, una nota tagliata dal bordo della
cella), con il prezzo che continua a cavallo.  Restano divise le voci a cui cambia
qualcosa di piu': la resa ("naz PARTENZA", "Produzione Centro-Italia … FRANCO
PARTENZA"), l'origine, l'elenco delle varieta' di riso.
"""
from __future__ import annotations

PATHS = {
    "AGRICOLTURA BIOLOGICA DI PRODUZIONE NAZIONALE": "AGRICOLTURA BIOLOGICA PROD. NAZ.LE (A)",
    "AGRICOLTURA BIOLOGICA DI PRODUZIONE NAZIONALE (A)": "AGRICOLTURA BIOLOGICA PROD. NAZ.LE (A)",
}

# (titolo, vecchia dicitura) -> nuova
NAMES = {
    ("GRANTURCO/MAIS", "Naz. zoot. con caratterist. (A)"): "Naz. zoot. con caratt. (A)",
    ("SEMI OLEOSI", "Semi di Soia esteri (B,C)"): "Semi Soia esteri (B,C)",
    ("SEMI OLEOSI", "Semi di Soia integrali tostati"): "Semi Soia integrali tostati",
    ("FARINE D'ESTRAZIONE", "di Soia decor. ester. (B,C)"): "di Soia decor. estera (B,C)",
    ("FORAGGI", "Fieno di erba medica pressato"): "Fieno di erba medica press.",
    ("FORAGGI", "Melasso zoot."): "Melasso zoot (min barb-max canna)",
    ("FORAGGI", "da mais irriguo s.s.33%"): "da mais irriguo s.s. 33%",
    ("SOTTOPRODOTTI LAVORAZIONE RISO", "Pula max 2,5% cen. insol. hcl"): "Pula max 2,5% cen. ins. hcl",
    ("SOTTOPRODOTTI LAVORAZIONE RISO", "Pula verg. max 1,7 cen. ins. hcl"):
        "Pula verg. max 1,7% cen. ins. hcl",
    **{("PRODOTTI CONVENZIONALI", old): new for old, new in {
        "Semi di Soia esteri": "Semi di Soia esteri (B,C)",
        "Olio grezzo di germe di Granoturco": "Olio grezzo di germe di Granot.",
        "Olio grezzo semi di Soia delecitinata": "Olio grezzo semi di Soia delecitin.",
        "Olio raffinato di germe di Granoturco": "Olio raffinato di germe di Granot.",
        "Olio raffinato di semi di semi vari": "Olio raffinato di semi vari",
        "Farina estrazione Soia nazionale (A)": "Farina estraz. Soia nazionale (A)",
        "Farina estraz. Soia nazionale": "Farina estraz. Soia nazionale (A)",
        "Farina estrazione Soia estera (B,C)": "Farina estraz. Soia estera (B,C)",
        "Farina estraz. Soia estera (": "Farina estraz. Soia estera (B,C)",
        "B,C)": "Farina estraz. Soia estera (B,C)",
        "Farina estraz. Soia dec. naz.": "Farina estraz. Soia dec. naz. (A)",
        "Farina estraz. Soia dec. estera": "Farina estraz. Soia dec. estera (B,C)",
    }.items()},
}


def canonical(path: tuple[str, ...], name: str) -> tuple[tuple[str, ...], str]:
    path = tuple(PATHS.get(p, p).replace("Mais trinciato :", "Mais trinciato:") for p in path)
    return path, NAMES.get((path[0], name), name) if path else name
