"""Borse Merci di Pavia: dai CSV del portale prezzi ai CSV del dataset.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser del portale.

    python -m pipeline.update  --exchange pavia
    python -m pipeline.rebuild --exchange pavia      # da data/pavia
"""
from __future__ import annotations

import exchanges.pavia as exchange
from exchanges.pavia import fetcher, parser
from pipeline import bologna

# Piu' largo che altrove: i listini settimanali e quelli mensili escono in giorni diversi,
# e uno in ritardo ha una data gia' superata dagli altri.  Un mese ne conta una ventina.
PAVIA = bologna.Source(exchange, fetcher, parser, suffix=".csv", recheck=30,
                       recheck_day=0)     # lunedi': un giorno a testa, il server e' lo stesso


def main_update(args) -> int:
    return bologna.main_update(args, PAVIA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, PAVIA)
