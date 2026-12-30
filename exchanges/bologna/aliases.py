"""Diciture diverse dello stesso prodotto, riportate all'ultima usata dalla borsa.

Nel giugno 2016 il listino ha cambiato formato e riscritto ogni nome: senza
questo elenco nessuna serie attraverserebbe quella data.  Un'altra ondata e' del
luglio 2020, quando molte voci sono passate da FRANCO PARTENZA a FRANCO ARRIVO, o
viceversa, allo stesso prezzo.

Entra solo una riscrittura confermata dal prezzo: il primo listino con la
dicitura nuova riporta, nella colonna della settimana precedente, il prezzo che
aveva la vecchia.  Restano fuori i cambi di annata, di proteine, peso specifico o
resa, e le voci non quotate al momento del cambio: li' la serie si ferma.
"""
from __future__ import annotations

import re

Key = tuple[tuple[str, ...], str]

# Avvisi sulla quotazione del giorno, non parte del nome.
_REMARK = re.compile(r"\s*\((?:prezzo nominale|1a quotazione)\)$|\s+prezzo nominale$")

_P, _A = "FRANCO PARTENZA", "FRANCO ARRIVO"
_CEREALI = "CEREALI MINORI E LEGUMINOSE"
_MAIS = "GRANOTURCO SECCO (Umidità 14%)"
_ESTERO = "FRUMENTO TENERO di produzione estera, nazionalizzata"
_BIO = (_A, "AGRICOLTURA BIOLOGICA di produzione nazionale")
_BIO_OLD = ("AGRIC. BIOLOGICA PROD. NAZ.",)
_ESTR = (_A, "FARINE vegetali di estrazione")
_ESTR_OLD = ("FARINE VEGETALI DI ESTR.",)
_TENERO = (_A, "CRUSCAMI di frumento tenero")
_DURO = (_A, "CRUSCAMI di frumento duro")
_RISI = "RISI - franco partenza riserie (min. sfuso/max. confezionato)"
_RISONI = "RISONI - per merce sfusa, al netto dei diritti di contratto E.N.R."
_SOTTO = "SOTTOPRODOTTI DEL RISO - franco partenza riserie, rinfusa"
_VEG_OLD = "PRODOTTI VEG. DISID.O ESSIC."
_CUB_OLD = (_VEG_OLD, "Erba medica disidr. o essiccata cub.")
_BALLONI_OLD = (_VEG_OLD, "Erba medica disidratata in balloni")
_VEG = (_A, "PRODOTTI vegetali disidratati o essiccati")
_DISID = (_A, "PRODOTTI VEGETALI DISIDRATATI")
_VENT = (_A, "PRODOTTI VEGETALI VENTILATI")

# Vecchia voce -> quella che l'ha sostituita, un passaggio per riga: i passaggi
# successivi si seguono in catena.
RENAMED: dict[Key, Key] = {
    # Frumenti esteri
    (("FRUMENTO TENERO ESTERO",), "Northern Spring USA"): ((_P, _ESTERO), "Northern Spring"),
    (("FRUMENTO TENERO ESTERO",), "N. 1 Canada W.R.S. - Manitoba"):
        ((_P, _ESTERO), "Canada Western Red Spring n° 1"),
    (("FRUMENTO TENERO ESTERO",), "Comunitario (kg/hl 76 min, c.e. 2% max)"):
        (("FRUMENTO TENERO ESTERO",), "Comunitario (76 kg/hl min, c.e. 2% max)"),
    (("FRUMENTO TENERO ESTERO",), "Comunitario (76 kg/hl min, c.e. 2% max)"):
        ((_P, _ESTERO), "comunitario - p.s. 76, c.e. 2%"),
    (("FRUMENTO TENERO ESTERO",), "Francese (kg/hl 76; c.e. 2%)"):
        (("FRUMENTO TENERO ESTERO",), "Francese (kg/hl 76, c.e. 2%)"),
    (("FRUMENTO TENERO ESTERO",), "Austriaco - Qualità 1 (kg/hl 79; prot.15%)"):
        (("FRUMENTO TENERO ESTERO",), "Austriaco - Qualità 1 (kg/hl 79, prot.15%)"),
    # Granoturco
    (("GRANOTURCO",), "Nazionale comune (Umidità 14%)"):
        ((_P, "GRANOTURCO"), "nazionale ad uso zootecnico (c.tto 103)"),
    (("GRANOTURCO",), "Comunitario"): (("GRANOTURCO",), "Estero comunitario"),
    (("GRANOTURCO",), "Estero comunitario"): ((_P, "GRANOTURCO"), "comunitario ad uso zootecnico"),
    (("GRANOTURCO",), "Estero non comunitario"):
        ((_P, "GRANOTURCO"), "non comunitario ad uso zootecnico"),
    ((_P, "GRANOTURCO"), "non comunitario ad uso zootecnico"):
        ((_P, "GRANOTURCO"), "non comunitario ad uso zootecnico (potrebbe contenere OGM)"),
    ((_P, _MAIS), "comunitario ad uso zootecnico (con caratteristiche)"):
        ((_P, _MAIS), "comunitario - escl. nazionale - ad uso zootecnico (con caratteristiche)"),
    # Cereali minori
    (("CEREALI FORAGGERI",), "Sorgo naz. bianco (Umidità 14%)"):
        ((_P, _CEREALI), "sorgo bianco nazionale"),
    (("CEREALI FORAGGERI",), "Orzo estero (nazionalizzato)"): (("CEREALI FORAGGERI",), "Orzo estero"),
    (("CEREALI FORAGGERI",), "Orzo estero"): ((_P, _CEREALI), "orzo estero"),
    (("CEREALI FORAGGERI",), "Frumento per uso zootecnico"):
        ((_P, _CEREALI), "frumento per uso zootecnico - rinfusa arrivo"),
    ((_P, _CEREALI), "frumento per uso zootecnico - rinfusa arrivo"):
        ((_P, _CEREALI), "frumento per uso zootecnico"),
    ((_P, _CEREALI), "frumento per uso zootecnico"):
        ((_P, _CEREALI), "frumento per uso zootecnico 2)"),
    ((_A, _CEREALI), "frumento per uso zootecnico 2)"):
        ((_A, _CEREALI), "frumento per uso zootecnico"),
    ((_P, _CEREALI), "pisello proteico nazionale - rinfusa arrivo"):
        ((_P, _CEREALI), "pisello proteico nazionale"),
    # Farine, sfarinati, cruscami
    (("SFARINATI DI F. DURO",), "Semola (con caratteristiche di legge)"):
        ((_A, "SFARINATI di grano duro"), "semola con caratteristiche di legge"),
    (("SFARINATI DI F. DURO",), "Semola (con car.sup.min.legge - prot.min 12,5%)"):
        ((_A, "SFARINATI di grano duro"),
         "semola con caratteristiche superiori al minimo di legge - prot. min. 12,5%"),
    (("CRUSCAMI DI F. DURO",), "Crusca - Cruschello - Tritello"):
        (_DURO, "crusca, cruschello, tritello"),
    (("CRUSCAMI DI F. DURO",), "Cruscame cubettato nazionale"): (_DURO, "cubettato"),
    (("CRUSCAMI DI F. DURO",), "Farinaccio"): (_DURO, "farinaccio"),
    (("CRUSCAMI DI F. DURO",), "Farinetta"): (_DURO, "farinetta"),
    (("CRUSCAMI DI F. TENERO", "(rinfusa - arrivo)"), "Cruscame cubettato nazionale"):
        (_TENERO, "cubettato"),
    # Semi oleosi e farine di estrazione
    (("SEMI OLEOSI",), "Soia nazionale (umidità 14% - impurità 2%)"):
        (("SEMI OLEOSI",), "Soia Prod. nazionale (um. 14% - imp. 2%)"),
    (("SEMI OLEOSI",), "Soia Prod. nazionale (um. 14% - imp. 2%)"):
        ((_P, "SEMI OLEOSI"), "seme di soia nazionale"),
    (("SEMI OLEOSI",), "Soia Prod. Estera"): ((_A, "SEMI OLEOSI"), "seme di soia estero OGM"),
    (("SEMI OLEOSI",), "Soia Prod. Estera Ucraino"): (("SEMI OLEOSI",), "Soia Prod. Estera Ucraina"),
    (_ESTR_OLD, "Soia integrale nazionale (prot. 44% s.t.q.)"):
        (_ESTR_OLD, "Soia integrale naz. (prot. 44% stq)"),
    (_ESTR_OLD, "Soia integrale naz. (prot. 44% stq)"):
        (_ESTR_OLD, "Soia tostata integ. naz. (prot. 44% stq)"),
    (_ESTR_OLD, "Soia tostata integ. naz. (prot. 44% stq)"):
        (_ESTR_OLD, "Soia tostata integ. Nazion. (prot. 44% stq)"),
    (_ESTR_OLD, "Soia tostata integ. Nazion. (prot. 44% stq)"):
        (_ESTR, "di soia tostata integrale nazionale (44% proteine stq) OGM"),
    (_ESTR_OLD, "Soia tostata integ. estera (prot. 44% stq)"):
        (_ESTR, "di soia tostata integrale estera (44% proteine stq) OGM"),
    (_ESTR_OLD, "Soia integrale Argentina Pellets"):
        (_ESTR_OLD, "Soia Tostata integ. Argentina Pellets"),
    (_ESTR_OLD, "Soia integrale naz. non OGM"):
        (_ESTR_OLD, "Soia Tostata integ. Naz. non deriv. OGM"),
    (_ESTR_OLD, "Soia Tostata integ. Naz. non deriv. OGM"):
        (_ESTR, "di soia tostata integrale nazionale NON OGM"),
    (_ESTR_OLD, "Soia integrale Estera non OGM"):
        (_ESTR_OLD, "Soia Tostata integ. Estera non deriv. OGM"),
    (_ESTR_OLD, "Soia Tostata Decorticata naz."):
        (_ESTR, "di soia tostata decorticata nazionale OGM"),
    (_ESTR_OLD, "Soia Tostata Decorticata estera"):
        (_ESTR, "di soia tostata decorticata estera OGM"),
    (_ESTR_OLD, "Soia Tostata Decorticata naz.non deriv. OGM"):
        (_ESTR, "di soia tostata decorticata nazionale NON OGM"),
    (_ESTR_OLD, "Girasole integrale nazionale"): (_ESTR, "di girasole integrale"),
    (_ESTR_OLD, "Girasole Proteico estero"): (_ESTR, "di girasole proteico estero"),
    (_ESTR_OLD, "Colza"): (_ESTR, "di colza"),
    # Pesce, grassi, melasso, lino, derivati del granoturco
    (("FARINE PESCE",), "Pellets - prot. 64-66 % Perù/Cile"):
        ((_A, "FARINE di pesce"), "in pellets - Perù, Cile - proteine 64/66% stq - rinfusa"),
    (("FARINE PESCE",), "Danese (prot. 70/72%)"):
        ((_A, "FARINE di pesce"), "danese - proteine 70/72% stq - insaccato"),
    (("SOTTOPROD. ZUCCHERIFICIO",), "Melasso canna zucchero - 43/25"):
        ((_A, "MELASSO"), "canna da zucchero"),
    (("SOTTOPROD. ZUCCHERIFICIO",), "Melasso di bietola"):
        ((_A, "MELASSO"), "barbabietola da zucchero"),
    ((_A, "VARIE"), "lino scaglie"): ((_A, "VARIE"), "panello di lino in scaglie"),
    (("DERIVATI LAV. GRANOTURCO",), "Farina integrale uso zootecnico"):
        ((_A, "DERIVATI LAV. GRANOTURCO"), "farina di granoturco integrale ad uso zootecnico"),
    ((_A, "DERIVATI LAV. GRANOTURCO"), "farina di granoturco integrale ad uso zootecnico"):
        ((_A, "DERIVATI LAV. GRANOTURCO"),
         "farina di granoturco integrale ad uso zootecnico (C.tto n. 103)"),
    # Prodotti disidratati
    (_CUB_OLD, "Qualità extra - Proteine 17%"): (_CUB_OLD, "Proteine 17%"),
    (_CUB_OLD, "Iª Qualità - Proteine 16%"): (_CUB_OLD, "Proteine 16%"),
    (_CUB_OLD, "IIª Qualità - Proteine 14%"): (_CUB_OLD, "Proteine 14%"),
    (_CUB_OLD, "Proteine 16%"): (_VEG, "erba medica - cubettata - proteine 16% stq"),
    (_CUB_OLD, "Proteine 14%"): (_VEG, "erba medica - cubettata - proteine 14% stq"),
    ((_VEG_OLD,), "Fieno erba medica cub. (prot. 8% stq)"): ((_VEG_OLD,), "Sfarinato di fieno cubettato"),
    ((_VEG_OLD,), "Sfarinato di fieno cubettato"): (_BALLONI_OLD, "Sfarinato di fieno cubettato"),
    (_BALLONI_OLD, "Sfarinato di fieno cubettato"): (_VEG, "fieno cubettato proteine 8% stq"),
    ((_VEG_OLD,), "Paglia cereali cubettata"): ((_VEG_OLD,), "Sfarinato di paglia cubettato"),
    ((_VEG_OLD,), "Sfarinato di paglia cubettato"): (_BALLONI_OLD, "Sfarinato di paglia cubettato"),
    (_BALLONI_OLD, "Sfarinato di paglia cubettato"): (_VEG, "paglia cubettata"),
    (_VEG, "paglia cubettata"): (_VENT, "paglia cubettata"),
    # Risoni: solo dove la resa indicativa e' la stessa
    (("RISO", "Risoni"), "Arborio / Volano (56/58)"):
        ((_A, _RISONI), "Arborio/Volano (resa indicativa 56/58)"),
    (("RISO", "Risoni"), "Carnaroli (58/60)"): ((_A, _RISONI), "Carnaroli (resa indicativa 58/60)"),
    (("RISO", "Risoni"), "Baldo (58/60)"): ((_A, _RISONI), "Baldo (resa indicativa 58/60)"),
    ((_A, _RISONI), "Carnaroli e varietà similari (resa indicativa 58/60)"):
        ((_P, _RISONI), "Carnaroli e varietà similari (resa indicativa 58/60)"),
    # Biologico
    (_BIO_OLD, "Frumento Duro"): (_BIO, "frumento duro"),
    (_BIO_OLD, "Farro"): (_BIO_OLD, "Farro (Triticum dicoccum)"),
    (_BIO, "farro (Triticum dicoccum) di produzione nazionale, in natura - p.s. 41/45"):
        (_BIO, "farro (triticum dicoccum) in natura - p.s. 41/45"),
    (_BIO, "erba medica - cubettata - proteine 16% stq"):
        (_BIO, "erba medica disidratata - cubettata - proteine 16% stq"),
    (_BIO, "erba medica - in balloni - 90% medica"):
        (_BIO, "erba medica disidratata - in balloni - 90% medica"),
    (_BIO, "pisello proteico - umidità 13% (min uso zootecnico - max uso alimentare)"):
        (_BIO, "pisello - umidità 13% (min uso zootecnico - max uso alimentare)"),
    (_BIO, "frumento tenero ad uso alimentare - prot. 11 % min, p.s. 75/78 kg/hl"):
        (_BIO, "frumento tenero ad uso alimentare - prot. 11% min, p.s. 75/78 kg/hl"),
    (_BIO, "frumento tenero ad uso alimentare di base*"):
        (_BIO, "frumento tenero ad uso alimentare di base"),
    (_BIO, "orzo ad uso zootecnico - p.s. 58/60"): (_BIO, "orzo ad uso zootecnico - p.s. 58/60 kg/hl"),
}


def _moved(old: tuple[str, ...], new: tuple[str, ...], names: tuple[str, ...]) -> None:
    """Le voci che hanno cambiato posto senza cambiare nome (maiuscole a parte)."""
    for name in names:
        RENAMED[old, name] = (new, name)


for _old, _suffix in (("(rinfusa - arrivo)", ""), ("(Sacco - arrivo)", " - sacchi")):
    for _name in ("Crusca e Cruschello", "Tritello", "Farinaccio"):
        RENAMED[("CRUSCAMI DI F. TENERO", _old), _name] = (_TENERO, _name.lower() + _suffix)
for _name in ("Arborio", "Baldo", "Ribe", "Lido, Savio e similari", "Indica", "Originario",
              "Ribe parboiled"):
    RENAMED[("RISO", "Risi"), _name.replace("parboiled", "Parboiled")] = ((_A, _RISI), _name)
    _moved((_A, _RISI), (_P, _RISI), (_name,))
for _name in ("Corpetto", "Mezzagrana", "Grana verde", "Farinaccio", "Pula vergine"):
    RENAMED[("RISO", "Sottoprodotti del riso"), _name] = ((_A, _SOTTO), _name.lower())
_moved((_A, _SOTTO), (_P, _SOTTO),
       ("corpetto", "mezzagrana", "grana verde", "farinaccio", "pula vergine", "lolla"))
_moved((_P, _ESTERO), (_A, _ESTERO), (
    "Northern Spring min prot: 15,3% max prot: 15,8%", "Canada Western Red Spring n° 1",
    "comunitario - p.s. 76, c.e. 2%", "austriaco - qualità 1ª - p.s. 79, prot. 15%"))
_moved((_P, "GRANOTURCO"), (_P, _MAIS), (
    "nazionale ad uso zootecnico (c.tto 103)", "nazionale ad uso zootecnico (con caratteristiche)",
    "comunitario ad uso zootecnico (con caratteristiche)",
    "non comunitario ad uso zootecnico (potrebbe contenere OGM)"))
_moved((_P, _MAIS), (_A, _MAIS), (
    "nazionale ad uso zootecnico (c.tto 103)", "nazionale ad uso zootecnico (con caratteristiche)",
    "comunitario - escl. nazionale - ad uso zootecnico (con caratteristiche)",
    "non comunitario ad uso zootecnico (potrebbe contenere OGM)"))
_moved((_P, _CEREALI), (_A, _CEREALI), (
    "avena rossa", "orzo - p.s. 58/61", "orzo - p.s. 62/64", "orzo - p.s. 65 e oltre",
    "orzo estero - p.s. 63/64", "frumento per uso zootecnico 2)", "pisello proteico nazionale",
    "pisello proteico estero", "favino nazionale",
    "farro (triticum dicoccum) di produzione nazionale, in natura - p.s. 41/45"))
_moved((_A, "GRASSI"), (_A, "GRASSI ANIMALI PER USO ZOOTECNICO"),
       ("grasso (acidità max 4%)", "grasso (acidità max 7%)"))
_moved(("FARINE DI F. TENERO",), ("FARINE F. TENERO Caratt. Legge",),
       ("Tipo 00 - Granito", "Tipo 00", "Tipo 0"))
_moved(("AGRICOLTURA BIOLOGICA", "di produzione nazionale"), _BIO_OLD,
       ("Frumento Tenero", "Frumento Duro", "Orzo"))
_moved((_VEG_OLD, "Erba medica disidratata cubettata"), _CUB_OLD, (
    "Qualità extra - Proteine 17%", "Iª Qualità - Proteine 16%", "IIª Qualità - Proteine 14%"))
for _pct in (90, 50, 20):
    RENAMED[_BALLONI_OLD, f"{_pct} % medica"] = (_VEG, f"erba medica - in balloni - {_pct}% medica")
for _pct in (17, 16, 14):
    RENAMED[_VEG, f"erba medica - cubettata - proteine {_pct}% stq"] = (
        _DISID, f"erba medica - cubettata - proteine {_pct}% s.t.q.")
    RENAMED[_DISID, f"erba medica - cubettata - proteine {_pct}% s.t.q."] = (
        _DISID, f"erba medica - cubettata - proteine {_pct}%")
for _pct in (10, 8):
    RENAMED[_VEG, f"fieno cubettato proteine {_pct}% stq"] = (
        _VENT, f"fieno - cubettato - proteine {_pct}% s.t.q.")
    RENAMED[_VENT, f"fieno - cubettato - proteine {_pct}% s.t.q."] = (
        _VENT, f"fieno - cubettato - proteine {_pct}%")


def canonical(path: tuple[str, ...], name: str) -> Key:
    name = _REMARK.sub("", name)
    # Richiami rimasti attaccati ai titoli: "RISI - … *", o un "-" da solo che nel
    # listino del 23 giugno 2011 passa per sottotitolo.
    path = tuple(p.removesuffix(" *") for p in path if p != "-")
    if path[-1:] and path[-1].startswith("FORAGGI DI ERBA MEDICA"):
        name = re.sub(r"\bmin (?=\d+%)", "min. ", name)
    elif path[:1] == ("FORAGGI ERBA MEDICA",) and name.startswith("Paglia di grano"):
        # Fino al 2016 la paglia sta in coda ai foraggi, sotto il sottotitolo che
        # capita: pianura, collina, qualita' extra.
        kind = "rotoballe" if "rotoball" in name else "balloni quadri"
        return (_P, "PAGLIA"), f"paglia di grano prima qualità - in {kind}"
    seen = set()
    while (path, name) in RENAMED:
        assert (path, name) not in seen, f"giro vizioso: {path} {name}"
        seen.add((path, name))
        path, name = RENAMED[path, name]
    return path, name
