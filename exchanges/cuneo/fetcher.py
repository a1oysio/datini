"""Scarica i listini: ``python -m exchanges.cuneo.fetcher --dest data/cuneo``."""
from exchanges import cuneo
from exchanges.portale import fetcher as portale
from exchanges.portale.fetcher import fetch  # noqa: F401  (per pipeline.bologna.Source)


def list_bulletins(timeout: float = 30.0):
    return portale.list_bulletins(cuneo.BASE, cuneo.CATEGORIES, timeout)


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
