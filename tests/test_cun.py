"""CUN del grano duro: la pagina del listino e il parser, su due listini veri del 2026
(il primo, con la sola riunione corrente, e uno con "Non Formulato") in tests/fixtures/.

    python -m tests.test_cun
"""
import gzip
from datetime import date
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.cun import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "cun-grano-duro"


def _read(day: str):
    text = gzip.open(FIXTURES / f"cun_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), f"{day}.pdf")


def test_index():
    page = ('<object data="/listini//11/2026-12-21_Listino CUN Grano Duro 21.12.2026.pdf"></object>'
            '<a href="/listini//11/2026-12-21_Listino CUN Grano Duro 21.12.2026.pdf">apri</a>'
            '<a href="/listini//11/Regolamento.pdf">Regolamento</a>')
    [b] = fetcher.parse_index(page)
    assert (b.date, b.filename) == (date(2026, 12, 21), "2026-12-21_n52.pdf")
    assert b.url == ("https://www.listinicun.it/listini//11/"
                     "2026-12-21_Listino%20CUN%20Grano%20Duro%2021.12.2026.pdf")


def test_parser():
    first, entries = _read("2026-03-30")
    assert first.issue_date == date(2026, 3, 30) and len(entries) == 16
    by = {(e.path[1], e.name): e for e in entries}
    assert all(e.prev_date is None and e.unit == "EUR/t" for e in entries)
    north = by["Nord Italia", "Fino alto proteico"]
    assert (north.low, north.high) == (298, 303)
    south = by["Sud Italia", "Fino alto proteico"]          # il prezzo e' sotto il nome
    assert (south.low, south.high) == (328, 333)
    assert by["Isole", "Fino proteico"].low is None         # Non Formulato
    assert by["Isole", "Fino"].low == 252

    june, entries = _read("2026-06-15")
    by = {(e.path[1], e.name): e for e in entries}
    north = by["Nord Italia", "Fino alto proteico"]
    assert (north.low, north.high, north.prev_low, north.prev_high) == (None, None, 293, 298)
    assert north.prev_date == date(2026, 6, 8)


def test_matches_dataset():
    codes = {(p.category_path, p.name): c
             for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for day in ("2026-03-30", "2026-06-15"):
        _, entries = _read(day)
        read = {codes[" > ".join(e.path), e.name]: (e.low, e.high) for e in entries}
        assert read == {c: v for (d, c), v in prices.items() if d == day}, day


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
