"""Prezzi agricoli delle Marche: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser delle Marche.

    python -m pipeline.update  --exchange marche
    python -m pipeline.rebuild --exchange marche   # da data/marche
"""
from __future__ import annotations

import exchanges.marche as exchange
from exchanges.marche import fetcher, parser
from pipeline import bologna

MARCHE = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, MARCHE)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, MARCHE)
