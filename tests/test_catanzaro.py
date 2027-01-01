"""Olio di oliva della Calabria: indice e parser, su listini veri in tests/fixtures/ -- l'uscita di
``pdftotext -tsv``.

    python -m tests.test_catanzaro
"""
import gzip
from datetime import date
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.catanzaro import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "catanzaro"
FILES = ["2023-10-26", "2024-01-11", "2024-06-27", "2026-06-18"]


def _read(day: str, name: str = ""):
    text = gzip.open(FIXTURES / f"catanzaro_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), name or f"{day}.pdf")


def test_index():
    up = "https://czkrvv.camcom.it/wp-content/uploads/"
    found = fetcher.parse_index(
        f'<a href="{up}2024/01/Listino-Olio-11.10.24.pdf">Riunione del 11/01/2024</a>'
        f'<a target="_blank" href="{up}2023/12/Listino-Olio-14.12.23.pdf" rel="x"><b>Riunione del</b> 14/12/2023</a>'
        f'<a href="{up}2024/12/Listino-Olio-19_12_2024.pdf">Riunione del 19/12/2024</a>'    # copia del 12
        f'<a href="{up}2023/10/Regolamento-rilevazione-prezzi.pdf">Regolamento</a>')
    # Vale la data del testo, non quella del nome del file.
    assert [b.date.isoformat() for b in found] == ["2023-12-14", "2024-01-11"]


def test_voci():
    _, entries = _read("2023-10-26")                # una riunione sola
    assert [(e.low, e.high) for e in entries] == [
        (8600, 9000), (8200, 8700), (8800, 9300), (8750, 9130), (None, None), (6140, 6700), (3000, 3000)]
    assert {(e.unit, e.prev_date) for e in entries} == {("EUR/t", None)}
    for day in FILES:
        meta, entries = _read(day)
        assert (meta.issue_date.isoformat(), len(entries)) == (day, 7)


def test_riunione_precedente():
    e = _read("2024-06-27")[1][0]
    assert (e.low, e.high, e.prev_low, e.prev_high) == (9300, 9600, 9400, 9700)
    assert e.prev_date == date(2024, 6, 13)         # stampato 14/06/2024


def test_data_sbagliata():
    try:
        _read("2024-01-11", "2024-10-11.pdf")
    except ValueError:
        return
    raise AssertionError("la data del nome e quella del PDF devono essere uguali")


def test_matches_dataset():
    codes = {p.name: c for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for day in FILES:
        for e in _read(day)[1]:
            assert prices[day, codes[e.name]] == (e.low, e.high), (day, e.name)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
