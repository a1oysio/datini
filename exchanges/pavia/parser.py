"""Lettura dei listini di Pavia: il parser comune con le voci di Pavia."""
from pathlib import Path

from exchanges import pavia
from exchanges.pavia.aliases import canonical
from exchanges.portale import parser as portale


def parse_file(path: Path):
    return portale.parse_file(path, pavia, canonical)
