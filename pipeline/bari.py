"""Borsa Merci di Bari: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Bari.

    python -m pipeline.update  --exchange bari
    python -m pipeline.rebuild --exchange bari      # da data/bari
"""
from __future__ import annotations

import exchanges.bari as exchange
from exchanges.bari import fetcher, parser
from pipeline import bologna

# I quattro listini escono in giorni diversi: uno in ritardo ha una data gia' superata.
BARI = bologna.Source(exchange, fetcher, parser, recheck=16)


def main_update(args) -> int:
    return bologna.main_update(args, BARI)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, BARI)
