"""Olio di oliva della Calabria: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Catanzaro.

    python -m pipeline.update  --exchange catanzaro
    python -m pipeline.rebuild --exchange catanzaro   # da data/catanzaro
"""
from __future__ import annotations

import exchanges.catanzaro as exchange
from exchanges.catanzaro import fetcher, parser
from pipeline import bologna

CATANZARO = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, CATANZARO)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, CATANZARO)
