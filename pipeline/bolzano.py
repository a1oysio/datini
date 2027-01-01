"""Prezzi all'ingrosso di Bolzano: dai listini PDF ai CSV.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser di Bolzano.

    python -m pipeline.update  --exchange bolzano
    python -m pipeline.rebuild --exchange bolzano   # da data/bolzano
"""
from __future__ import annotations

import exchanges.bolzano as exchange
from exchanges.bolzano import fetcher, parser
from pipeline import bologna

BOLZANO = bologna.Source(exchange, fetcher, parser)


def main_update(args) -> int:
    return bologna.main_update(args, BOLZANO)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, BOLZANO)
