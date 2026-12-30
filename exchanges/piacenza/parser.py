"""Lettura dei listini: il parser comune con le voci di questa borsa."""
from pathlib import Path

from exchanges import piacenza
from exchanges.piacenza.aliases import canonical
from exchanges.portale import parser as portale


def parse_file(path: Path):
    return portale.parse_file(path, piacenza, canonical)
