"""Scarica l'archivio di Mantova: ``python -m exchanges.mantova --dest data/mantova``.
Riparte da dove era arrivato."""
import argparse
import time
from pathlib import Path

from exchanges import mantova

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--dest", type=Path, required=True)
ap.add_argument("--sleep", type=float, default=0.3)
args = ap.parse_args()

numbers = mantova.list_numbers()
todo = [n for n in numbers if not (args.dest / f"{n}.html").exists()]
print(f"  numeri: {len(numbers)}, da scaricare: {len(todo)}", flush=True)
for i, n in enumerate(todo):
    mantova.fetch(n, args.dest)
    if i % 50 == 0:
        print(f"  {n}", flush=True)
    time.sleep(args.sleep)
