"""Cuneo: dai CSV del portale prezzi ai CSV del dataset.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser del portale.

    python -m pipeline.update  --exchange cuneo
    python -m pipeline.rebuild --exchange cuneo      # da data/cuneo
"""
from __future__ import annotations

import exchanges.cuneo as exchange
from exchanges.cuneo import fetcher, parser
from pipeline import bologna

# Piu' largo che altrove: i listini settimanali e quelli mensili escono in giorni diversi,
# e uno in ritardo ha una data gia' superata dagli altri.  Un mese ne conta una ventina.
CUNEO = bologna.Source(exchange, fetcher, parser, suffix=".csv", recheck=30,
                       recheck_day=1)     # martedi': un giorno a testa, il server e' lo stesso


def main_update(args) -> int:
    return bologna.main_update(args, CUNEO)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, CUNEO)
