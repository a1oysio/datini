"""Gruppi e unita' del listino delle Marche, che e' una tabella sola senza titoli."""
from __future__ import annotations

# Inizio del nome -> gruppo.  Una voce che manca qui e' un errore: va aggiunta a mano.
GROUPS: list[tuple[str, str]] = [
    ("Frumento Duro", "Frumento duro"), ("Frumento Tenero", "Frumento tenero"),
    ("Orzo", "Cereali minori"), ("Sorgo", "Cereali minori"), ("Granoturco", "Granoturco"),
    ("Crusca", "Cruscami"), ("Farinaccio", "Cruscami"),
    ("Favino", "Legumi"), ("Ceci", "Legumi"), ("Piselli", "Legumi"), ("Lenticchie", "Legumi"),
    ("Farine di soia", "Farine di soia"), ("Fieno", "Foraggi e paglia"), ("Paglia", "Foraggi e paglia"),
    ("Seme", "Sementi"), ("Olive", "Olive e uve"), ("Uv", "Olive e uve"),
]

_QUINTALE = "(Euro/q.le)"


def canonical(raw: str) -> tuple[tuple[str, ...], str, str, bool]:
    """``(percorso, nome, unita', dichiarata)`` dalla voce com'e' stampata.

    La base del listino e' la tonnellata.  Sementi, olive e uve qui sono al quintale, ma la fonte
    lo dichiara solo a volte: ``dichiarata`` e' falso quando l'unita' va capita dal prezzo."""
    text = raw.replace("Frum. Duro", "Frumento Duro")
    group = next((g for start, g in GROUPS if text.startswith(start)), None)
    if group is None:
        raise ValueError(f"voce sconosciuta {raw!r}")
    name = " ".join(text.replace(_QUINTALE, "").split())
    if group in ("Sementi", "Olive e uve"):
        return (group,), name, "EUR/100kg", _QUINTALE in text
    return (group,), name, "EUR/t", True


def to_quintale(price: float) -> float:
    """Un prezzo senza unita': al quintale e' fra 30 e 90, a tonnellata fra 250 e 1.300."""
    return price if price < 150 else round(price / 10, 3)
