"""Borsa Merci di Perugia: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Perugia.

    python -m pipeline.update  --exchange perugia
    python -m pipeline.rebuild --exchange perugia   # da data/perugia
"""
from __future__ import annotations

import exchanges.perugia as exchange
from exchanges.perugia import fetcher, parser
from pipeline import bologna

PERUGIA = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, PERUGIA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PERUGIA)
