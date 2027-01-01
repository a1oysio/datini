"""Parma: dai CSV del portale prezzi ai CSV del dataset.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser del portale.

    python -m pipeline.update  --exchange parma
    python -m pipeline.rebuild --exchange parma      # da data/parma
"""
from __future__ import annotations

import exchanges.parma as exchange
from exchanges.parma import fetcher, parser
from pipeline import bologna

# I listini escono in giorni diversi: uno in ritardo ha una data gia' superata dagli altri.
PARMA = bologna.Source(exchange, fetcher, parser, suffix=".csv", recheck=30,
                       recheck_day=2)     # mercoledi': un giorno a testa, il server e' lo stesso


def main_update(args) -> int:
    return bologna.main_update(args, PARMA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PARMA)
