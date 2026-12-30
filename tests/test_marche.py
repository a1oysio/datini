"""Prezzi delle Marche: indice e parser, su tre listini veri in tests/fixtures/ --
l'uscita di ``pdftotext -tsv``.

    python -m tests.test_marche
"""
import gzip
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.marche import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "marche"
FILES = {"2022-09-28": 39, "2023-10-04": 40, "2026-12-23": 52}


def _read(day: str, name: str = ""):
    text = gzip.open(FIXTURES / f"marche_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), name or f"{day}_n{FILES[day]:02d}.pdf")


def _find(entries, name: str):
    found = [e for e in entries if e.name.startswith(name)]
    assert len(found) == 1, (name, len(found))
    e = found[0]
    return e.low, e.high, e.unit, e.prev_low, e.prev_high


def test_index():
    base = "https://www.agerborsamerci.it/wp-content/uploads/"
    page = "".join(f'<a href="{base}{f}">listino</a>' for f in (
        "2026/12/Listino-prezzi-Marche-12232026.pdf", "2023/01/Listino-prezzi-Marche-01042003.pdf",
        "2022/06/Listino-prezzi-Marche-06082022.pdf.xlsx", "2026/03/Listino-prezzi-Marche-03252026.jpg"))
    found = fetcher.parse_index(page)
    # Il mese viene prima del giorno, e un anno impossibile e' quello della cartella.
    assert [b.filename for b in found] == ["2023-01-04_n01.pdf", "2026-12-23_n52.pdf"]


def test_voci():
    meta, entries = _read("2026-12-23")
    assert (meta.issue_date.isoformat(), len(entries)) == ("2026-12-23", 33)
    assert _find(entries, "Crusca di frumento (sacchi)") == (239, 241, "EUR/t", 224, 226)
    assert _find(entries, "Frumento Duro fino")[:3] == (None, None, "EUR/t")            # "CUN"


def test_unita_e_celle_strane():
    _, entries = _read("2022-09-28")
    assert _find(entries, "Uve bianca") == (25, 25, "EUR/100kg", 25, 25)                # stampato 250,00
    assert _find(entries, "Seme di erba medica") == (250, 250, "EUR/100kg", 250, 250)   # al quintale davvero
    _, entries = _read("2023-10-04")
    assert _find(entries, "Uva nera DOC")[:3] == (60, 80, "EUR/100kg")
    # Al posto del minimo c'e' il mese di consegna, "OTTOBRE".
    assert _find(entries, "Farine di soia convenzionale") == (507, 507, "EUR/t", 524, 524)


def test_data_sbagliata():
    try:
        _read("2026-12-23", "2026-12-30_n53.pdf")
    except ValueError:
        return
    raise AssertionError("la data del nome e quella del PDF devono essere uguali")


def test_matches_dataset():
    codes = {(p.category_path, p.name): c for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for day in FILES:
        for e in _read(day)[1]:
            assert prices[day, codes[" > ".join(e.path), e.name]] == (e.low, e.high), (day, e.name)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
