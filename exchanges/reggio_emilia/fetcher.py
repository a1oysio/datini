"""Scarica i listini: ``python -m exchanges.reggio_emilia.fetcher --dest data/reggio-emilia``."""
from exchanges import reggio_emilia
from exchanges.portale import fetcher as portale
from exchanges.portale.fetcher import fetch  # noqa: F401  (per pipeline.bologna.Source)


def list_bulletins(timeout: float = 30.0):
    return portale.list_bulletins(reggio_emilia.BASE, reggio_emilia.CATEGORIES, timeout)


if __name__ == "__main__":
    raise SystemExit(portale.main(list_bulletins, __doc__))
