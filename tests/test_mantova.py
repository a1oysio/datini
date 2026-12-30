"""Borsa Merci di Mantova: numeri, righe e codici divisi, su pagine vere in
tests/fixtures/ (una categoria per listino).  ``python -m tests.test_mantova``.
"""
from datetime import date
from pathlib import Path
from unittest import mock

from exchanges import mantova
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "mantova"


def _read(num: int):
    day, rows = mantova.parse_file(FIXTURES / f"mantova_{num}.html")
    by = {code: (name, path, unit, values) for code, name, path, unit, values in rows}
    assert len(by) == len(rows), "codici doppi"
    return day, by


def test_numbers():
    # Mai oltre il listino in vigore: il numero dopo puo' gia' rispondere.
    page = mock.Mock(text='<a href="listino/listino.jsp?list=3&cat=1">')
    with mock.patch("requests.get", return_value=page):
        assert mantova.list_numbers() == [1, 2, 3]


def test_empty():
    assert mantova.is_empty(FIXTURES / "mantova_15.html")
    assert not mantova.is_empty(FIXTURES / "mantova_1315.html")


def test_split_codes():
    # Il 230 era "Loietto"; dal 5 ottobre 2006 e' il solo diploide, a meta' prezzo.
    day, by = _read(293)
    assert day == date(2006, 9, 28)
    assert "230" not in by and by["230-1"][0] == "Loietto"
    # Il 1563 passa dai 46-55 ai 56-65 kg proprio in questo listino.
    day, by = _read(1015)
    assert day == date(2020, 11, 26)
    assert by["1563"][0] == "da 56 a 65 Kg." and "1563-1" not in by


def test_rows():
    day, by = _read(1315)
    assert day == date(2026, 12, 23)
    name, path, unit, (low, high) = by["605"]
    assert (name, unit) == ("Stagionatura di 10 mesi", "EUR/kg") and low < high
    assert path == ("Lattiero - Caseari", "Formaggio Grana Padano")     # senza la nota del titolo


def test_matches_dataset():
    prices = csvstore.read_prices(DATASET / "prices")
    products = csvstore.read_products(DATASET / "products.csv")
    for num in (293, 1015, 1315):
        day, by = _read(num)
        for code, (_, _, unit, values) in by.items():
            assert prices[day.isoformat(), code] == values, code
            assert products[code].unit == unit != "unknown", code


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
