"""Borsa Merci di Torino: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Torino.

    python -m pipeline.update  --exchange torino
    python -m pipeline.rebuild --exchange torino      # da data/torino
"""
from __future__ import annotations

import exchanges.torino as exchange
from exchanges.torino import fetcher, parser
from pipeline import bologna

TORINO = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, TORINO)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, TORINO)
