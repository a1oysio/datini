"""Borsa Merci di Roma: l'elenco dei file e il parser, su tre listini veri (al quintale,
alla tonnellata, impaginazione nuova) in tests/fixtures/ -- l'uscita di ``pdftotext -tsv``.

    python -m tests.test_roma
"""
import gzip
from datetime import date
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.roma import fetcher, parser
from exchanges.roma.aliases import canonical
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "roma"
DAYS = ("2000-10-19", "2008-07-09", "2026-12-23")


def _read(day: str):
    text = gzip.open(FIXTURES / f"roma_{day}.tsv.gz", "rt", encoding="utf-8").read()
    meta, found = parser.entries(day, *parser.read_rows(parse_tsv(text)))
    assert meta.issue_date == date.fromisoformat(day)
    return {(e.path, e.name): e for e in found}


def _price(by, path, start):
    e, = [e for (p, n), e in by.items() if p == path and n.startswith(start)]
    return e.low, e.high, e.unit


def test_index():
    page = "".join(f'<a href="/sites/2023/Listino%20n.%20{n}.pdf">' for n in (
        "27%20del%2009-07-2025", "27%20del%2009-07-2025_0", "26%20del%2002-07-2025"))
    got = fetcher.parse_index(page)
    assert [(b.number, b.date) for b in got] == [(26, date(2025, 7, 2)), (27, date(2025, 7, 9))]
    assert got[1].url.endswith("_0.pdf")        # ricaricato: vale l'ultimo


def test_quintal():
    by = _read("2000-10-19")
    wheat = ("Frumenti", "Nazionale", "Provenienza Lazio")
    assert _price(by, wheat, "Tenero, buono") == (158.6, 160.1, "EUR/t")       # stampato al quintale
    assert _price(by, ("Anticrittogamici",), "Solfato di rame") == (720, 770, "EUR/t")  # al chilo
    low, _, unit = _price(by, ("Vini", "DOC e DOP"), "Frascati")
    assert unit == "EUR/1000L" and 500 < low < 1000             # al litro
    low, _, unit = _price(by, ("Salumi",), "Prosciutti S. Daniele")
    assert unit == "EUR/kg" and 5 < low < 15


def test_tonne():
    by = _read("2008-07-09")
    low, _, unit = _price(by, ("Agricoltura biologica",), "Latte ovino")
    assert unit == "EUR/hL" and 80 < low < 150
    assert ("Pesce conservato", "Baccalà secchi") in {p for p, _ in by}


def test_2026():
    by = _read("2026-12-23")
    assert _price(by, ("Vini", "DOC e DOP"), "Roma rosso") == (1050, 1680, "EUR/1000L")
    # nome su due righe, a cavallo dei prezzi
    assert _price(by, ("Fertilizzanti",), "Urea 46%, granulare, comprensivo") == (620, 630, "EUR/t")
    assert _price(by, ("Semi in natura biologici",), "Trifoglio squarroso") == (850, 900, "EUR/t")
    # il grano duro della CUN, riportato per copia, sta nel suo dataset
    assert not any(n.startswith("Fino") for p, n in by if p[0] == "Frumenti")


def test_names():
    assert canonical(("Vini",), "Frascati (2025)") == "Frascati"
    assert canonical(("Agricoltura biologica",), "Olio 2026/2027 - merce sfusa") == "Olio - merce sfusa"


def test_matches_dataset():
    codes = {(p.category_path, p.name): c
             for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for day in DAYS:
        read = {codes[" > ".join(p), n]: (e.low, e.high) for (p, n), e in _read(day).items()}
        assert read == {c: v for (d, c), v in prices.items() if d == day}, day


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
