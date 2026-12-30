"""Scarica i listini: ``python -m exchanges.parma.fetcher --dest data/parma``."""
from exchanges import parma
from exchanges.portale import fetcher as portale
from exchanges.portale.fetcher import fetch  # noqa: F401  (per pipeline.bologna.Source)


def list_bulletins(timeout: float = 30.0):
    return portale.list_bulletins(parma.BASE, parma.CATEGORIES, timeout)


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
