"""Borsa Merci di Roma: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Roma.

    python -m pipeline.update  --exchange roma
    python -m pipeline.rebuild --exchange roma      # da data/roma
"""
from __future__ import annotations

import exchanges.roma as exchange
from exchanges.roma import fetcher, parser
from pipeline import bologna

ROMA = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, ROMA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, ROMA)
