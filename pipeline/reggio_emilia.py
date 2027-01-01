"""Reggio Emilia: dai CSV del portale prezzi ai CSV del dataset.

Stessa strada di Bologna (vedi ``pipeline/bologna.py``), con il fetcher e il
parser del portale.

    python -m pipeline.update  --exchange reggio-emilia
    python -m pipeline.rebuild --exchange reggio-emilia      # da data/reggio-emilia
"""
from __future__ import annotations

import exchanges.reggio_emilia as exchange
from exchanges.reggio_emilia import fetcher, parser
from pipeline import bologna

# I listini escono in giorni diversi: uno in ritardo ha una data gia' superata dagli altri.
REGGIO_EMILIA = bologna.Source(exchange, fetcher, parser, suffix=".csv", recheck=30,
                               recheck_day=4)     # venerdi': un giorno a testa, il server e' lo stesso


def main_update(args) -> int:
    return bologna.main_update(args, REGGIO_EMILIA)


def main_rebuild(args) -> int:
    return bologna.main_rebuild(args, REGGIO_EMILIA)
