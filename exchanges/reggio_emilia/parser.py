"""Lettura dei listini: il parser comune con le voci di questa borsa."""
from pathlib import Path

from exchanges import reggio_emilia
from exchanges.reggio_emilia.aliases import canonical
from exchanges.portale import parser as portale


def parse_file(path: Path):
    return portale.parse_file(path, reggio_emilia, canonical)
