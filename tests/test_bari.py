"""Borsa Merci di Bari: indice e parser, su cinque listini veri in tests/fixtures/ --
l'uscita di ``pdftotext -tsv``.

    python -m tests.test_bari
"""
import gzip
from datetime import date
from pathlib import Path

from exchanges.bari import fetcher, parser
from exchanges.bologna.pdfwords import parse_tsv
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "bari"
FILES = [("cereali", "2020-01-07"), ("cereali", "2025-10-21"), ("vino", "2026-10-22"),
         ("olio", "2026-10-20"), ("ortofrutta-e-mandorle", "2023-10-17")]


def _read(category: str, day: str) -> dict:
    text = gzip.open(FIXTURES / f"bari_{category}_{day}.tsv.gz", "rt", encoding="utf-8").read()
    _, entries = parser.parse_pages(parse_tsv(text), category, date.fromisoformat(day), day)
    return {(" > ".join(e.path), e.name): e for e in entries}


def _find(by: dict, path: str, name: str):
    found = [e for (p, n), e in by.items() if path in p and n.startswith(name)]
    assert len(found) == 1, (path, name, len(found))
    return found[0].low, found[0].high, found[0].unit


def test_index():
    page = "".join(f'<a href="//www.ba.camcom.it/articoli/allegato/{x}.pdf">' for x in (
        "2022/08/vino-11agosto22", "2022/08/olio-09.08.22", "2023/07/listino-18.07.2023-1-"))
    assert [b.filename for b in fetcher.parse_index(page, "vino")] == [
        "vino/2022-08-09_n32.pdf", "vino/2022-08-11_n32.pdf", "vino/2023-07-18_n29.pdf"]
    try:
        fetcher.parse_index('"//www.ba.camcom.it/articoli/allegato/2022/08/vino.pdf"', "vino")
    except ValueError:
        return
    raise AssertionError("un listino senza data deve fermare l'indice")


def test_cereali():
    by = _read("cereali", "2025-10-21")
    # Il prezzo sta fra "Buono" e "Mercantile", con le specifiche sopra e sotto.
    assert _find(by, "ZONA BARI", "Buono Mercantile peso spec. Kg 79/hl min") == (272, 277, "EUR/t")
    by = _read("cereali", "2020-01-07")
    # Il prezzo e' sulla riga sotto il titolo, che e' anche il nome.
    assert _find(by, "Cereali", "ORZO PRODUZIONE NAZIONALE RINFUSA BARI E PROV.")[2] == "EUR/t"
    assert ("Agricoltura biologica > CECI PRODUZIONE NAZIONALE RINFUSA franco partenza", "bianco rugoso") in by


def test_altri():
    by = _read("vino", "2026-10-22")
    assert _find(by, "VINI COMUNI", "Rossi 11°/12°") == (3.3, 3.5, "EUR/grado-hL")
    assert _find(by, "UVE DA VINO", "DOC/DOP Bianche") == (33, 36, "EUR/100kg")
    by = _read("olio", "2026-10-20")
    assert _find(by, "OLIO DI OLIVA", "Lampante") == (2.7, 2.7, "EUR/kg")       # un prezzo solo
    assert _find(by, "OLIVE DA OLIO", "Altre")[2] == "EUR/100kg"
    by = _read("ortofrutta-e-mandorle", "2023-10-17")
    assert _find(by, "Mandorle > SGUSCIATE", "massa amara")[2] == "EUR/t"
    assert ("Ortofrutta > Uva da tavola", "Italia") in by
    assert _find(by, "Ortofrutta > Insalata", "Romana, gabbia")[2] == "EUR/pz"
    assert all(e.unit != "unknown" for e in by.values())


def test_punto_decimale():
    # La fonte a volte scrive i decimali con il punto; "1.170,00" resta millecentosettanta.
    for text, value in (("3.80", 3.8), (".6", 0.6), ("5.5.", 5.5), ("1.170,00", 1170), ("n.q.", None)):
        assert parser._PRICE.fullmatch(text) and parser._number(text) == value, text


def test_matches_dataset():
    codes = {(p.category_path, p.name): c for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for category, day in FILES:
        for key, e in _read(category, day).items():
            assert prices[day, codes[key]] == (e.low, e.high), (day, key)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
