"""Lettura dei listini di Cuneo: il parser comune con le voci di Cuneo."""
from pathlib import Path

from exchanges import cuneo
from exchanges.cuneo.aliases import canonical
from exchanges.portale import parser as portale


def parse_file(path: Path):
    return portale.parse_file(path, cuneo, canonical)
