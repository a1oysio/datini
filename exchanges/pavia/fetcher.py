"""Scarica i listini: ``python -m exchanges.pavia.fetcher --dest data/pavia``."""
from exchanges import pavia
from exchanges.portale import fetcher as portale
from exchanges.portale.fetcher import fetch  # noqa: F401  (per pipeline.bologna.Source)


def list_bulletins(timeout: float = 30.0):
    return portale.list_bulletins(pavia.BASE, pavia.CATEGORIES, timeout)


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
