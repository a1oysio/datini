"""Le schede delle borse hanno quello che serve alla mappa del sito.

    python -m tests.test_publish
"""
from __future__ import annotations

from collections import defaultdict

from pipeline import paths
from pipeline.publish import find_datasets, read_exchange


def test_every_exchange_is_on_the_map():
    places = defaultdict(list)
    for dataset in find_datasets(paths.DATASET_DIR):
        x = read_exchange(dataset)
        # I limiti di site/italia.svg: fuori di qui il pallino uscirebbe dal disegno.
        assert 35.2 < x["lat"] < 47.4 and 6.2 < x["lon"] < 18.9, dataset.name
        places[x["place"]].append(x)
    assert places
    for place, group in places.items():
        assert len({(x["lat"], x["lon"]) for x in group}) == 1, place
        assert len({x["section"] for x in group}) == len(group), place


if __name__ == "__main__":
    test_every_exchange_is_on_the_map()
    print("ok")
