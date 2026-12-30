"""Borsa Merci di Pescara: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Pescara.

    python -m pipeline.update  --exchange pescara
    python -m pipeline.rebuild --exchange pescara   # da data/pescara
"""
from __future__ import annotations

import exchanges.pescara as exchange
from exchanges.pescara import fetcher, parser
from pipeline import bologna

PESCARA = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, PESCARA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PESCARA)
