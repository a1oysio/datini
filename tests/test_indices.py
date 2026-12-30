"""Gli indici: la mediana delle piazze, i prezzi che scadono, i panieri sul dataset vero.

    python -m tests.test_indices
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from pipeline import indices, paths


def q(price: float) -> tuple[float, float]:
    return (price - 1, price + 1)


def test_median_of_the_latest_prices():
    points = indices.compute({
        "A": {"2026-01-05": q(100), "2026-01-12": q(110)},
        "B": {"2026-01-06": q(200)},
        "C": {"2026-01-07": q(120)},
    })
    # Prima del 7 le piazze sono meno di tre; il 12 si muove solo A.
    assert points == [("2026-01-07", 100, 200, 120), ("2026-01-12", 110, 200, 120)]


def test_old_prices_expire():
    old = {"A": {"2026-01-01": q(100)}, "B": {"2026-01-01": q(200)}}
    on_time = indices.compute({**old, "C": {"2026-01-29": q(120)}})
    assert [p[0] for p in on_time] == ["2026-01-29"]        # 28 giorni: vale ancora
    assert indices.compute({**old, "C": {"2026-01-30": q(120)}}) == []


def test_value_before_skips_a_pause():
    points = [("2025-05-01", 1, 1, 1.0), ("2025-12-20", 2, 2, 2.0), ("2025-12-31", 3, 3, 3.0)]
    assert indices.value_before(points, 7) == 2.0
    assert indices.value_before(points, 180) is None        # luglio: l'ultimo valore e' di maggio


def test_real_baskets():
    data = indices.load(paths.DATASET_DIR)                  # si ferma se un codice o un'unita' non torna
    for ticker, (quotes, _) in data.items():
        assert all(quotes.values()), ticker
        # Il codice di Pavia cambia nell'ottobre 2025: la serie deve proseguire.
        pavia = quotes["Pavia-Voghera"]
        assert "2025-10-15" in pavia and any(d >= "2025-10-22" for d in pavia), ticker


def test_published_files():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        indices.publish(paths.DATASET_DIR, out)
        for p in json.loads((out / "index.json").read_text(encoding="utf-8"))["products"]:
            points = json.loads((out / "series" / f"{p['code']}.json").read_text(encoding="utf-8"))["points"]
            assert len(points) == p["n"] and points[-1][3] == p["now"][0]
            assert sum(m["live"] for m in p["markets"]) >= indices.MIN_MARKETS


if __name__ == "__main__":
    test_median_of_the_latest_prices()
    test_old_prices_expire()
    test_value_before_skips_a_pause()
    test_real_baskets()
    test_published_files()
    print("ok")
