"""Associazione Granaria di Milano: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Milano.

    python -m pipeline.update  --exchange milano
    python -m pipeline.rebuild --exchange milano      # da data/milano
"""
from __future__ import annotations

import exchanges.milano as exchange
from exchanges.milano import fetcher, parser
from pipeline import bologna

MILANO = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, MILANO)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, MILANO)
