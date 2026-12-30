"""Borsa Merci di Mantova: dalle pagine HTML ai CSV.

Stessa strada di Treviso (vedi ``pipeline/energia.py``): listini numerati e codici
prodotto della fonte, un minimo e un massimo.

    python -m pipeline.update  --exchange mantova
    python -m pipeline.rebuild --exchange mantova      # da data/mantova
"""
from __future__ import annotations

from exchanges import mantova as exchange
from pipeline import csvstore, energia

MANTOVA = energia.Source(exchange, exchange, csvstore.PRICE_HEADER, csvstore.REVISION_HEADER,
                         suffix=".html")


def main_update(args) -> int:
    return energia.main_update(args, MANTOVA)


def main_rebuild(args) -> int:
    return energia.main_rebuild(args, MANTOVA)
