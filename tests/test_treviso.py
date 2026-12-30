"""Borsa Merci di Treviso: l'indice, le unita' e il parser, su tre XML veri del 2026
(uve, cereali, vini e pollame) in tests/fixtures/.  ``python -m tests.test_treviso``.
"""
import tempfile
from datetime import date
from pathlib import Path

from exchanges import treviso
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "treviso"


def _read(num: int):
    day, rows = treviso.parse_file(FIXTURES / f"treviso_{num}.xml")
    by = {code: (name, path, unit, values) for code, name, path, unit, values in rows}
    assert len(by) == len(rows), "codici doppi"
    return day, by


def test_index():
    row = '<td><a href="/it/borsa-merci/download/report/pdf/{}"> {}\n</a></td>'
    page = "".join(row.format(*x) for x in (
        (1514, "Vini, Pollame vivo, Pollame macellato"), (1512, "Petrolio Belluno"),
        (1513, "Cereali e semi oleosi / Farine, sfarinati e proteici/Alim. del Bestiame"),
        (1479, "Mosti, Uve")))
    assert treviso.parse_index(page) == [1514, 1513, 1479]


def test_units():
    """Quelle della colonna "Unita' di misura" dei PDF."""
    wine, white = "VINI (CONVENZIONALI)", "BIANCHI"
    igt = "IGT Marca Trevigiana/Veneto/Trevenezie"
    for path, name, unit in (
        ((wine, white, "PROSECCO"), "DOC", "EUR/L"),
        ((wine, white, "GLERA"), igt, "EUR/L"),
        ((wine, white, "CHARDONNAY"), igt, "EUR/grado-hL"),
        ((wine, white, "BIANCO"), "Vino Bianco", "EUR/grado-hL"),
        ((wine, white, "VITIGNO NUOVO"), igt, "unknown"),
        ((wine, "MOSTI CONCENTRATI"), "MC - bianco", "EUR/grado-100kg"),
        (("POLLAME VIVO (alla produz.)", "PULCINI"), "da carne maschi", "EUR/pz"),
        (("RAMO NUOVO",), "x", "unknown"),
    ):
        assert treviso.unit_of(path, name) == unit, (path, name)


def test_notice_in_title():
    # Qualche settimana l'avviso della borsa finisce nel titolo: non e' un altro ramo.
    text = (FIXTURES / "treviso_1513.xml").read_text(encoding="utf-8")
    title = "CEREALI E SEMI OLEOSI"
    assert title in text
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "1.xml"
        path.write_text(text.replace(title, title + " Si precisa che i prezzi sono presuntivi", 1),
                        encoding="utf-8")
        assert treviso.parse_file(path)[1] == treviso.parse_file(FIXTURES / "treviso_1513.xml")[1]


def test_matches_dataset():
    prices = csvstore.read_prices(DATASET / "prices")
    products = csvstore.read_products(DATASET / "products.csv")
    for num, day in ((1479, "2026-09-29"), (1513, "2026-12-23"), (1514, "2026-12-22")):
        got, by = _read(num)
        assert got == date.fromisoformat(day)
        # Il martedi' della vendemmia escono anche i vini: si guardano solo i codici di questo.
        assert {c: v[3] for c, v in by.items()} == {c: prices.get((day, c)) for c in by}, num
        assert all(products[c].unit == v[2] != "unknown" for c, v in by.items())


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
