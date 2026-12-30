"""Granaria di Milano: l'elenco dei file e il parser, su tre listini veri (gennaio e
luglio 2024, dicembre 2026) in tests/fixtures/ -- l'uscita di ``pdftotext -tsv``.

    python -m tests.test_milano
"""
import gzip
from datetime import date
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.milano import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "milano"
DAYS = ("2024-01-02", "2024-07-23", "2026-12-29")


def _read(day: str):
    text = gzip.open(FIXTURES / f"milano_{day}.tsv.gz", "rt", encoding="utf-8").read()
    meta, entries = parser.parse_pages(parse_tsv(text), f"{day}.pdf")
    by = {(e.path, e.name): e for e in entries}
    assert len(by) == len(entries), "voci duplicate"
    return meta, by


def test_index():
    base = "https://www.granariamilano.it/wp-content/uploads/2026/08/quotazione-AGMI-"
    got = fetcher.parse_index([
        {"id": 9, "source_url": base + "20260804-1.pdf"},       # ricaricato: vale questo
        {"id": 7, "source_url": base + "20260804.pdf"},
        {"id": 8, "source_url": base + "20260804.xlsx"},
        {"id": 5, "source_url": base + "20260728.pdf"}])
    assert [(b.date, b.url.rsplit("-AGMI-")[1]) for b in got] == [
        (date(2026, 7, 28), "20260728.pdf"), (date(2026, 8, 4), "20260804-1.pdf")]


def test_2026():
    meta, by = _read("2026-12-29")
    assert meta.issue_date == date(2026, 12, 29)
    durum = by[("FRUMENTI DURI NAZIONALI (A)", "Produzione Nord-Italia"), "Fino"]
    assert (durum.low, durum.high, durum.unit) == (283, 290, "EUR/t")
    assert durum.prev_date == date(2026, 12, 22)
    assert ("FRUMENTI TENERI NAZIONALI",) in {p for p, _ in by}     # nota stampata sul titolo
    rice = by[("RISONI",), "Arborio e similari"]                    # senza "(r 55-58)"
    assert (rice.low, rice.high) == (556, 576)
    assert not any("LEGENDA" in p[0] or n.startswith("1.2") for p, n in by)


def test_2024():
    _, by = _read("2024-01-02")
    assert by[("OLI D' OLIVA",), "Extra vergine Italiano biologico"].high is None     # "######"
    assert (("GRANTURCO/MAIS",), "Naz. zoot. con caratt. (A)") in by        # aliases.py
    # "453 - 6": il 6 e' la variazione, non il massimo.
    soia = _read("2024-07-23")[1][("FARINE D'ESTRAZIONE",), "di Soia decort. naz. alto prot. 48"]
    assert (soia.low, soia.high) == (453, None)


def test_matches_dataset():
    codes = {(p.category_path, p.name): c
             for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for day in DAYS:
        read = {codes[" > ".join(p), n]: (e.low, e.high) for (p, n), e in _read(day)[1].items()}
        assert read == {c: v for (d, c), v in prices.items() if d == day}, day


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
