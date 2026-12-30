"""Scarica l'archivio di Treviso: ``python -m exchanges.treviso --dest data/treviso``."""
import argparse
import time
from datetime import date
from pathlib import Path

from exchanges import treviso

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--dest", type=Path, required=True)
ap.add_argument("--sleep", type=float, default=0.5)
args = ap.parse_args()

numbers = treviso.list_numbers(years=range(treviso.FIRST_YEAR, date.today().year + 1))
todo = [n for n in numbers if not (args.dest / f"{n}.xml").exists()]
print(f"  listini in elenco: {len(numbers)}, da scaricare: {len(todo)}")
for n in todo:
    treviso.fetch(n, args.dest)
    time.sleep(args.sleep)
