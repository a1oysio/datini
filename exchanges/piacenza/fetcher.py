"""Scarica i listini: ``python -m exchanges.piacenza.fetcher --dest data/piacenza``."""
from exchanges import piacenza
from exchanges.portale import fetcher as portale
from exchanges.portale.fetcher import fetch  # noqa: F401  (per pipeline.bologna.Source)


def list_bulletins(timeout: float = 30.0):
    return portale.list_bulletins(piacenza.BASE, piacenza.CATEGORIES, timeout)


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
