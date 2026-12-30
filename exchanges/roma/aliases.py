"""Titoli, nomi e unita' di Roma riportati a una forma sola."""
from __future__ import annotations

import re
from typing import Callable

# Inizio del titolo -> comparto.  L'ordine conta.
_TITLES = (
    ("FRUMENTI", "Frumenti"), ("SFARINATI", "Sfarinati"), ("CRUSCAMI", "Cruscami di frumento"),
    ("PASTE ALIMENTARI", "Paste alimentari"), ("GRANTURCO", "Granturco"), ("ORZO", "Orzo"),
    ("AVENA", "Avena e triticale"), ("RISO", "Riso"), ("FARINE DI ESTRAZIONE", "Farine di estrazione"),
    ("FORAGGI", "Foraggi e mangimi"), ("SEMI IN NATURA BIO", "Semi in natura biologici"),
    ("SEMI SELEZIONATI BIO", "Semi selezionati biologici"), ("SEMI IN NATURA", "Semi in natura"),
    ("SEMI SELEZIONATI", "Semi selezionati"), ("FAVE", "Fave"), ("PATATE", "Patate"),
    ("LEGUMI", "Legumi secchi"), ("OLI", "Oli"), ("VINI", "Vini"),
    ("PESCE CONSERVATO", "Pesce conservato"), ("PRODOTTI INDUSTRIA SALUMIERA", "Salumi"),
    ("PRODOTTI CASEARI", "Formaggi"), ("CONSERVE ALIMENTARI", "Conserve di pomodoro"),
    ("SPEZIE", "Spezie"), ("FERTILIZZANTI", "Fertilizzanti"), ("ANTICRITTOGAMICI", "Anticrittogamici"),
    ("PRODOTTI AVICOLI", "Uova"), ("PRODOTTI DA AGRICOLTURA", "Agricoltura biologica"),
)
# Sottotitoli: un pezzo del testo, dentro il comparto -> nome.
_SUBS = {
    "Frumenti": (("nazionale)", "Estero"), ("estero", "Estero"), ("comunitario", "Comunitario"),
                 ("nazionale", "Nazionale")),
    "Oli": (("di oliva confezionato", "Di oliva, confezionato"), ("di oliva", "Di oliva"),
            ("di semi alimentari (", "Di semi"), ("di semi alimentari", "Di semi, confezionato")),
    "Vini": (("da tavola", "Da tavola"), ("d.o.", "DOC e DOP")),
    "Pesce conservato": (("morbidi salinati", "Baccalà morbidi salinati"),
                         ("semisecchi", "Baccalà semisecchi"), ("secchi", "Baccalà secchi")),
    "Uova": (("uova fresche", "Fresche"), ("prodotti liquidi", "Ovoprodotti")),
}
_TINNED = ("Tonno", "Sgombri", "Salmone", "Alici")


class Headings:
    """I titoli incontrati fin qui, da cui il percorso delle righe che seguono."""

    def __init__(self) -> None:
        self.title = self.sub = self.origin = ""
        self.copied = False             # "SI RIPORTA LISTINO CUN…"
        self.per_kg = False             # "secchi (telati) – al kg"

    def read(self, line: str) -> None:
        for start, title in _TITLES:
            if line.startswith(start):
                self.title, self.sub, self.origin = title, "", ""
                self.copied = self.per_kg = False
                break
        text = line.lower()
        if self.title == "Semi in natura" and text.find("(norma") >= 0:
            self.title = "Semi in natura certificati"
        if line.startswith("SI RIPORTA LISTINO CUN"):
            self.copied = True
        elif re.match("p?rovenienza ", text):
            # Il maiuscoletto a volte perde le maiuscole: "ROVENIENZA AZIO".
            place = text.split()[1].capitalize()
            self.origin = "Provenienza " + {"Azio": "Lazio"}.get(place, place)
        elif self.title == "Legumi secchi" and text.endswith("al kg"):
            self.per_kg = True
        elif re.match(r"[a-d]\) |uova fresche|prodotti liquidi", text):
            for piece, sub in _SUBS.get(self.title, ()):
                if piece in text:
                    self.sub, self.origin, self.copied = sub, "", False
                    break

    def path(self, name: str) -> tuple[str, ...]:
        sub = "In scatola" if self.title == "Pesce conservato" and name.startswith(_TINNED) else self.sub
        return tuple(x for x in (self.title, sub, self.origin) if x)


# -- unita' ----------------------------------------------------------------

_FIXED = {
    "Di oliva, confezionato": "EUR/L", "Di semi, confezionato": "EUR/L",
    "Da tavola": "EUR/grado-hL", "Fresche": "EUR/100pz", "Ovoprodotti": "EUR/kg",
    "In scatola": "EUR/pz", "Baccalà morbidi salinati": "EUR/kg", "Baccalà secchi": "EUR/kg",
    "Baccalà semisecchi": "EUR/kg", "Salumi": "EUR/kg", "Formaggi": "EUR/kg",
    "Conserve di pomodoro": "EUR/pz",       # la cassa
}


def unit_of(path: tuple[str, ...], name: str) -> tuple[str, Callable[[float, str], float]]:
    """L'unita' di una voce e la funzione (prezzo stampato, base del listino) -> fattore."""
    fixed = _FIXED.get(path[-1])
    organic = path[0] == "Agricoltura biologica"
    if re.search(r"a dose|\bdose\b|confezione [\d.]+ semi", name):
        fixed = "EUR/pz"
    elif organic and name.endswith("- kg."):
        fixed = "EUR/kg"
    elif organic and "bottiglia" in name:
        fixed = "EUR/L"
    if fixed:
        return fixed, lambda price, base: 1
    if organic and name.endswith("100 litri"):
        # Fino al marzo 2001 il latte e' al litro ("0.45").
        return "EUR/hL", lambda price, base: 100 if price < 6 else 1
    if path[-1] == "DOC e DOP":
        # Con la base al quintale il vino era al litro.
        return "EUR/1000L", lambda price, base: 1000 if base == "100 kg" else 1
    # Alcune voci sono al chilo a periodi, qualunque sia la base: patate dal maggio 2000 (0,31
    # dopo 18,08), solfato di rame nell'inverno 2000-2001, pepe, olio biologico, legumi dal
    # 2020.  Al quintale non sono mai costate cosi' poco.
    limit = {"Patate": 6, "Legumi secchi": 20, "Spezie": 100}.get(path[0], 0)
    limit = 6 if name.startswith("Solfato di rame") else 100 if name.startswith("Olio extra") else limit
    if limit:
        return "EUR/t", lambda price, base: 1000 if price < limit else 10 if base == "100 kg" else 1
    # Al chilo nei cinque listini del 6 aprile - 4 maggio 2022.
    if path == ("Oli", "Di semi"):
        return "EUR/t", lambda price, base: 1000 if price < 20 else 10 if base == "100 kg" else 1
    # Al quintale dal 31 agosto 2016 al maggio 2017: fieno a 6,50 fra 50 e 70.
    if path[0] == "Foraggi e mangimi":
        return "EUR/t", lambda price, base: 10 if base == "100 kg" or price < 15 else 1
    return "EUR/t", lambda price, base: 10 if base == "100 kg" else 1


# -- nomi ------------------------------------------------------------------

_VINTAGE = re.compile(r",? *(?:\(?(?:prod\.|produzione|raccolto) *\d{4}(?:/\d{2,4})?\)?|\(\d{4}\)|\b\d{4}/\d{4}\b)", re.I)

# Riscritture della stessa voce: il primo listino con il nome nuovo riporta come "precedente"
# il prezzo di quello vecchio.  I cambi di merce restano voci diverse anche a prezzo uguale:
# stagionatura (Grana padano da 12 a 16 mesi), provenienza, specifiche del raccolto,
# fieno e paglia "sul campo" o "stipati".
RENAMES: dict[tuple[str, str], str] = {
    ("Uova", "Uova intere sgusciate in bag 20 Kg."): "Uova intere sgusciate in bag 20 Kg. (normali/alta pigmentazione)",
    ("Uova", "Tuorlo in bag 20 Kg."): "Tuorlo in bag 20 Kg. (normale/alta pigmentazione)",
    ("Agricoltura biologica", "Orzo Produzione Centro, umidità 13-14%"): "Orzo, umidità 13-14%",
    ("Agricoltura biologica", "Seme di erba medica selezionata certificata"): "Seme di erba medica selezionata norma UE",
    ("Agricoltura biologica", "Seme di erba medica in natura di varietà norma CEE, calo 15%"):
        "Seme di erba medica in natura di varietà norma UE, calo 15%",
    ("Agricoltura biologica", "Olio extra vergine di oliva confezionato bottiglia 1 l - IGP Roma, DOP Sabina"):
        "Olio extra vergine di oliva I.G.P. Roma e D.O.P. Sabina confezionato bottiglia 1 l",
    ("Sfarinati", "Tipo 00"): "Tipo 00 (W 180-200)",
    ("Sfarinati", "Tipo 00 (W min. 250 - P/L 0,55 max.)"): "Tipo 00 (W 300 - P/L 0,55 max.)",
    ("Sfarinati", "Tipo 00 (W min. 200 - P/L 0,55 max.)"): "Tipo 00 (W 250 - P/L 0,55 max.)",
    ("Formaggi", "Caciottine correnti"): "Caciottine latte di vacca importazione",
    ("Formaggi", "Pecorino romano, esportazione kg. 30-35"): "Pecorino romano sardo, esportazione kg. 30-35",
    ("Formaggi", "Pecorino sardo romano, stag. 12 mesi, 1ª scelta"):
        "Pecorino sardo romano, stag. 12 mesi, 1ª scelta 22/25 kg",
    ("Formaggi", "Pecorino romano, prod. Lazio, latte pecora, stag. 12 mesi 1ª scelta"): "Pecorino romano DOP, prod. Lazio",
    ("Formaggi", "Fiordilatte di mucca - provenienza Lazio"): "Fiordilatte di vacca - provenienza Lazio",
    ("Formaggi", "Ricotta romana pecora"): "Ricotta romana DOP",
    ("Formaggi", "Ricotta romana pecora DOP"): "Ricotta romana DOP",
    ("Formaggi", "Parmigiano Reggiano scelto 16/18 mesi"): "Parmigiano Reggiano oltre 18 mesi",
    ("Formaggi", "Parmigiano Reggiano scelto 24 mesi"): "Parmigiano Reggiano oltre 24 mesi",
    ("Salumi", "Prosciutti Parma, stag. mesi 12-13, da 9-10 kg., marchiato"):
        "Prosciutti Parma, stag. mesi 12-13, da 9,5 -10,5 kg., marchiato",
    ("Patate", "Patata provenienze varie (Sicilia)"): "Patata provenienze varie",
    ("Semi in natura", "Girasole 9/2 accordo"): "Girasole 9/2",
    ("Semi selezionati", 'Lojetto italico estero "didloide" di varietà'): 'Lojetto italico estero "diploide" di varietà',
    ("Fertilizzanti", "Urea 46%, comprensivo contributo per la sicurezza alimentare 2%"):
        "Urea 46%, granulare, comprensivo contributo per la sicurezza alimentare 2%",
    ("Spezie", "Pepe nero, varie provenienze (India)"): "Pepe nero, varie provenienze",
    ("Farine di estrazione", "Soja tostata nazionale"): "Soja tostata nazionale (prot. 44%)",
    ("Farine di estrazione", "Soja tostata estera"): "Soja tostata estera (prot. 44%)",
    ("Farine di estrazione", "Soja tostata estera non OGM"): "Soja tostata estera non OGM (prot. 44%)",
    ("Avena e triticale", "Nazionale, p.s. 47/50"): "Avena nazionale, p.s. 47/50",
    ("Granturco", "Ibrido nazionale"): "Ibrido nazionale aflatossine max 20",
    ("Granturco", "Ibrido aflatossine max 5"): "Ibrido nazionale aflatossine max 5",
    ("Riso", "Originario base, puro"): "Originario",
    ("Foraggi e mangimi", "Paglia di grano pressata, stipata"): "Paglia di grano, stipata",
    ("Foraggi e mangimi", "Paglia di grano, pressata, sparsa su campo"): "Paglia di grano, sparsa su campo",
    ("Oli", "Extra vergine d'oliva (prod. Lazio)"): "Extra vergine d'oliva - Prod. Lazio",
    ("Oli", "Extra vergine d'oliva (provenienza estera)"): "Extra vergine d'oliva (provenienza UE)",
    ("Oli", "Extra vergine d'oliva (provenienza CEE)"): "Extra vergine d'oliva (provenienza UE)",
    ("Oli", "Extra vergine d'oliva (provenienza extra CEE)"): "Extra vergine d'oliva (provenienza extra UE)",
    ("Frumenti", "Tenero, fino, p.s. 80 e oltre, umid. 13%"):
        "Tenero, fino, p.s. 80 e oltre, umid. min. 12%, prot. 14, p/l max 1",
    ("Frumenti", "Tenero, mercantile p.s. 77/79, umid. 13%, prot. 12"):
        "Tenero, mercantile p.s. 77/79, umid. 13%, prot. 11 min.",
    ("Frumenti", "Duro, fino, p.s. 79/80, bianc. fino a 30%, volpati 5%, spezzati 5%, c.e. 1+1, umidità 12%, proteine min. 11%"):
        "Duro, fino, p.s. 79/80, bianc. fino a 30%, umidità 12%",
    ("Frumenti", "Duro, buono mercantile, p.s. 77/79, bianc. 40% max, volpati 6% max, spezzati 6-7%, c.e. 1+1, umidità 12%"):
        "Duro, buono mercantile, p.s. 77/79, bianc. fino a 40% max, umidità 12%",
    ("Frumenti", "Duro, buono mercantile, p.s. 77/78, umidità 12%, prot. min. 11, slavato"):
        "Duro, buono mercantile, p.s. 77/78, umidità 13%, prot. min. 11, slavato",
    ("Frumenti", "Duro, fino, p.s. min. 80, bianc. max 25%, umidità max 12%, proteine min. 12, volpato max 4-5%"):
        "Duro, fino, p.s. min. 80, bianc. max 25%, umidità max 12%, proteine min. 12, volpato 4-5%",
}


def canonical(path: tuple[str, ...], name: str) -> str:
    name = _VINTAGE.sub("", name).replace('\\"', '"')
    name = re.sub(r"(?<=\w)- (?=\w)", "-", name)       # "6- 7%": a capo sul trattino
    if path[0] in ("Oli", "Frumenti") or name.startswith("Olio extra"):
        # L'annata senza altre parole: "I.G.P. Roma 2022", "proteine min. 11%, 2008".
        name = re.sub(r"(?:,| -)? \b20\d\d\b", "", name)
        name = name.replace("vergine di oliva", "vergine d'oliva") if path[0] == "Oli" else name
    if name.startswith("Parmigiano"):
        name = name.removesuffix(" testa")
    name = re.sub(r"\s+", " ", re.sub(r" ?\*+(?= |$)", "", name)).strip(" ,")
    name = name.removesuffix(" 1 l.") + " 1 l" if name.endswith(" 1 l.") else name
    return RENAMES.get((path[0], name), name)
