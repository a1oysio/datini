"""CUN del grano duro: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser della CUN.

    python -m pipeline.update  --exchange cun-grano-duro
    python -m pipeline.rebuild --exchange cun-grano-duro      # da data/cun-grano-duro
"""
from __future__ import annotations

import exchanges.cun as exchange
from exchanges.cun import fetcher, parser
from pipeline import bologna

CUN = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, CUN)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, CUN)
