"""Prezzi all'ingrosso di Padova: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Padova.

    python -m pipeline.update  --exchange padova
    python -m pipeline.rebuild --exchange padova    # da data/padova
"""
from __future__ import annotations

import exchanges.padova as exchange
from exchanges.padova import fetcher, parser
from pipeline import bologna

# I bovini sono del lunedi', gli altri del venerdi': uno in ritardo ha una data gia' superata.
PADOVA = bologna.Source(exchange, fetcher, parser, recheck=16)


def main_update(args) -> int:
    return bologna.main_update(args, PADOVA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PADOVA)
