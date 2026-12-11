"""Diciture diverse dello stesso prodotto, riportate a una sola.

Si uniscono solo le riscritture: spazi, abbreviazioni, un "di" in piu', una
categoria spostata.  Quando cambia una caratteristica (proteine, peso specifico,
titolo, umidita') la voce resta un'altra e la serie si ferma: unirla
mescolerebbe qualita' diverse.  Fanno eccezione quattro fertilizzanti che dal
2019 hanno solo il titolo scritto piu' preciso (prezzo identico a cavallo).
"""
from __future__ import annotations

import re

_SPELLING = [(re.compile(p), r) for p, r in (
    (r"\s*>\s*", ">"), (r"%stq", "% stq"), (r"P ?2 O ?5", "P2 O5"), (r",$", ""),
    (r"\bminimo\b", "min."), (r"^Frum\. forza", "Frumento di forza"),
    (r"^Panificabile sup\. ", "Panificabile superiore "),
    (r"^Comunitar\. ", "Comunitario "), (r"^Soia ", "Di soia "),
)]

# Solo fertilizzanti, dove titoli e formule sono tutto il nome: "46 %", "15 / 16",
# "18 - 46 - 0" non devono aprire una serie nuova.
_FERTILIZER = [(re.compile(p), r) for p, r in (
    (r"\s+%", "%"), (r"\s*/\s*", "/"), (r"(?<=\d)\s*-\s*(?=\d)", "-"),
)]

# Vecchia dicitura -> quella che l'ha sostituita.
NAMES = {
    "Semola con caratteristiche di legge": "Semola con caratteristiche di legge rinfusa",
    "Semola con caratteristiche superiori ai minimi di legge":
        "Semola con caratteristiche sup. ai min. di legge rinfusa",
    "Macinazione integrale ibrido": "Farinetta (macinazione integrale ibrido)",
    "Di barbabietola": "Di barbabietola in pellet",
    "Insilato di granoturco": "Insilato di granoturco in campo/in piedi",
    "Insilato di sorgo": "Insilato di sorgo in campo/in piedi",
    "Insilato di cereali vernini": "Insilato di cereali vernini in campo/in piedi",
    'Borlotto tipo "lamon"': "Borlotto Lamon",
    'Borlotto "lamon"': "Borlotto Lamon",
    "Borlotto Billò Cuneo": "Borlotto Billò",
    "Borlotto Cuneo": "Borlotto Billò",
    "Nitrato di calcio 15/16%": "Nitrato di calcio 16%",
    "Calciocianamide - granulare 19/21%": "Calciocianamide - granulare 21%",
    "Perfosfato minerale granulare 19/21% di P2 O5":
        "Perfosfato minerale granulare 21% di P2 O5",
    "Triplogranulare 40/46%": "Triplogranulare 46%",
}


def canonical(path: tuple[str, ...], name: str) -> tuple[tuple[str, ...], str]:
    for pattern, repl in _SPELLING:
        name = pattern.sub(repl, name)
    if "FERTILIZZANTI" in path:
        for pattern, repl in _FERTILIZER:
            name = pattern.sub(repl, name)
    name = NAMES.get(name, name)
    group = path[:1]
    last = path[-1] if path else ""
    if group == ("2° GRUPPO",):
        if last == "Granoturco":
            path = group + ("Granoturco/mais",)
        elif name == "Semi di soia integrale tostata":
            path = group + ("Semi oleosi",)
    elif group == ("3° GRUPPO",) and ("LEGUMI" in " ".join(path) or last in ("Piselli", "Ceci")
                                     or name == "Lenticchie"):
        # I legumi sono stati un sottotitolo dei risi fino al 2015.
        title = "LEGUMI NAZIONALI" if name.startswith("Borlotto ") else "LEGUMI ESTERI"
        kind = ("Fagioli" if name.startswith(("Borlott", "Cannellini", "Corona"))
                else "Piselli" if name.startswith("Sgusciati")
                else "Ceci" if name.startswith("Calibro") else None)
        path = group + ((title, kind) if kind else (title,))
    return path, name
