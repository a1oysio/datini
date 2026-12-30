"""Lettura dei listini: il parser comune con le voci di questa borsa."""
from pathlib import Path

from exchanges import parma
from exchanges.parma.aliases import canonical
from exchanges.portale import parser as portale


def parse_file(path: Path):
    return portale.parse_file(path, parma, canonical)
