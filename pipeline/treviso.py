"""Borsa Merci di Treviso: dagli XML ai CSV.

Stessa strada dei petroliferi di Verona (vedi ``pipeline/energia.py``): numeri presi
dall'indice e codici prodotto della fonte.  I prezzi pero' sono un minimo e un massimo.

    python -m pipeline.update  --exchange treviso
    python -m pipeline.rebuild --exchange treviso      # da data/treviso
"""
from __future__ import annotations

from exchanges import treviso as exchange
from pipeline import csvstore, energia

TREVISO = energia.Source(exchange, exchange, csvstore.PRICE_HEADER, csvstore.REVISION_HEADER)

# Due listini a settimana, tre durante la vendemmia: sei numeri coprono almeno due settimane.
RECHECK_ISSUES = 6


def main_update(args) -> int:
    if args.recheck is None:
        args.recheck = RECHECK_ISSUES
    return energia.main_update(args, TREVISO)


def main_rebuild(args) -> int:
    return energia.main_rebuild(args, TREVISO)
