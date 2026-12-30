"""Piacenza: dai CSV del portale prezzi ai CSV del dataset.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser del portale.

    python -m pipeline.update  --exchange piacenza
    python -m pipeline.rebuild --exchange piacenza      # da data/piacenza
"""
from __future__ import annotations

import exchanges.piacenza as exchange
from exchanges.piacenza import fetcher, parser
from pipeline import bologna

# I listini escono in giorni diversi: uno in ritardo ha una data gia' superata dagli altri.
PIACENZA = bologna.Source(exchange, fetcher, parser, suffix=".csv", recheck=30)


def main_update(args) -> int:
    return bologna.main_update(args, PIACENZA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PIACENZA)
