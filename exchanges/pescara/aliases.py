"""Titoli, nomi e unita' del listino di Pescara."""
from __future__ import annotations

import re

# Inizio di ogni titolo del listino -> gruppo.  Un titolo che manca qui e' un errore: le voci
# sotto finirebbero nel gruppo sbagliato.
TITLES: list[tuple[str, str]] = [
    ("CEREALI", "Cereali"), ("SFARINATI E SOTTOPRODOTTI", "Sfarinati e sottoprodotti"),
    ("FORAGGI E PAGLIA", "Foraggi e paglia"), ("SEMOLE DI GRANO DURO", "Semole di grano duro"),
    ("PASTE ALIMENTARI", "Paste alimentari"), ("LEGUMI SECCHI", "Legumi secchi"),
    ("SEME CERTIFICATO", "Seme certificato, seconda riproduzione"),
    ("OLI COMMESTIBILI", "Oli commestibili"), ("OLIVE", "Olive"),
    ("OLIO EXTRAVERG", "Olio extravergine DOP Aprutino Pescarese, in confezioni"),
    ("VINI DOP/IGP", "Vini DOP e IGP"), ("VINI DA TAVOLA", "Vini senza DOP o IGP"),
    ("VINI NON DOP", "Vini senza DOP o IGP"), ("UVE", "Uve"),
    ("BOVINI DA ALLEVAMENTO", "Bovini da allevamento, peso vivo"),
    ("BOVINI DA MACELLO", "Bovini da macello"), ("SUINI", "Suini, peso vivo"), ("OVINI", "Ovini, peso vivo"),
]

UNITS = {"T": "EUR/t", "kg": "EUR/kg", "100 kg": "EUR/100kg", "gr./q": "EUR/grado-100kg",
         "Confezione": "EUR/pz", "Capo": "EUR/pz"}


def title(text: str):
    return next((group for start, group in TITLES if text.startswith(start)), None)


_VINTAGE = re.compile(r"[ ,–-]*\b(?:Prod(?:uzione|\.) ?anno|annata)\b ?(?:20\d\d|…\.*)?", re.IGNORECASE)

# Diciture della stessa voce, unite: refusi, abbreviazioni e trattini che vanno e vengono.
_REWRITES = [(re.compile(a), b) for a, b in (
    (r"‐|\u00ad", "-"), (r" ?\(20\d\d\)", ""), (r"[ –-]*\b20\d\d$", ""),
    (r"(?<=\d) ?[-–] ?(?=\d)", "-"), (r"(?<=\d) ?/ ?(?=\d)", "/"),      # "12,50- 13,00"
    (r"(?<=\w)- (?=\w)", "-"),                                        # "Aprutino- Pescarese"
    (r"\bgr\.(?=\d)", "gr. "), (r"(?<=\d) %", "%"), (r"max(?=\d)", "max "), (r"(?<=\d)in ", " in "),
    (r"resa ?olio ?da", "resa olio da"), (r" babo$", ""), (r"\bIN IN\b", "IN"), (r"D\.O\.P (?=P)", "D.O.P. "),
    (r"Montepulciano Abr\.", "Montepulciano d’Abruzzo"), (r"Trebbiano Abruzzo", "Trebbiano d’Abruzzo"),
    (r"Favino nero e bianco", "Favino bianco e nero"), (r"da l 5,00", "da litri 5,00"),
    (r"(?<=\d%) a 16$", " a 16%"), (r"65- -90", "65-90"), (r" CUN quotazion i$", ""),
    (r"\)(?:,( non slavato\)))$", r",\1"), (r"non slavato\)\)", "non slavato)"),
    (r"(?<=%) Prod\. altre", " altre"),
    (r"^VITELLI MASCHI - RAZZA LIMOUSINE(?=.* da macello)", "VITELLONI MASCHI - RAZZA LIMOUSINE"),
)]
# Nomi a cui la fonte taglia la fine: 24 luglio 2023, dal 20 ottobre al 1 dicembre 2025, inizio 2026.
_CUT = {
    "Farina di grano tenero tipo 00 in sacchi carta da": " kg 25 W 200/220",
    "Farina di grano tenero tipo 00 in sacchi carta da kg 25 W": " >220",
    "Farina di grano tenero tipo 0 in sacchi carta da kg 25 W": " >220",
    "Favino nero di produzione nazionale": " commerciale",
    "Vino bianco “Termocondizionato”": " gr. 11,50/12,50",
    "Montepulciano d’Abruzzo D.O.P. a gr.": " 12,50/13,00",
    "Olive atte a produrre olio DOP Colline Teatine": " con resa olio da 14% a 16%",
    "Semole con caratteristiche di legge ceneri max": " 88/90",
    "Montepulciano DOC in ceste gr. 18,50-19,50": " BABO 1^ qual.",
    "Olio extra vergine di oliva DOP “Aprutino": "-Pescarese”",
    "Olio extra vergine Aprutino-Pescarese": " DOP litri 0,50",
    "Olive con resa olio da 14% a 16% Produzione": " Prov. di Pescara",
}


def canonical(group: str, raw: str, unit: str) -> tuple[str, str]:
    """``(nome, unita')`` di una voce, senza l'annata: il listino ne quota una per volta."""
    text = raw
    if "annata" in text:            # "acidità max 0,60 annata in confezioni da litri 5,00 2026"
        text = re.sub(r" 20\d\d$", "", text)
    text = " ".join(_VINTAGE.sub("", text).split())
    for pattern, new in _REWRITES:
        text = pattern.sub(new, text)
    if group == "Oli commestibili":
        text = re.sub(r" [-–] ", " ", text)
    text = " ".join(text.split()).strip(" -–")
    # Nel 2022 l'olio in latte da 5 litri e' scritto "100 kg", a 35-40 euro: e' il prezzo della latta.
    return text + _CUT.get(text, ""), "EUR/pz" if "in confezioni" in text else UNITS[unit]
