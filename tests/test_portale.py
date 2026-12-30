"""Il portale prezzi delle Camere di commercio: indice, colonne e voci di Pavia, su CSV
veri in tests/fixtures/pavia/.  ``python -m tests.test_portale``.
"""
import tempfile
from datetime import date
from pathlib import Path

from exchanges.pavia import parser as pavia
from exchanges.pavia.aliases import canonical
from exchanges.portale import parser as portale
from exchanges.portale.fetcher import parse_index
from pipeline import csvstore

ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures" / "pavia"
DATASET = ROOT.parent / "dataset" / "pavia"


def _read(rel: str):
    meta, entries = pavia.parse_file(FIXTURES / rel)
    by = {(" > ".join(e.path), e.name): e for e in entries}
    assert len(by) == len(entries), "voci doppie"
    return meta, by


def test_index():
    page = ('<a href="?listCategory=12">Rilevazione dal 9 al 22 novembre 2026 - Commissione '
            'del 23 novembre 2026</a><a href="?listCategory=7">Rilevazione del  1° marzo 2010</a>')
    assert [(b.number, b.date, b.filename) for b in parse_index(page, "http://x", "28")] == [
        (12, date(2026, 11, 23), "28/2026-11-23_n12.csv"), (7, date(2010, 3, 1), "28/2010-03-01_n7.csv")]


def test_first_bulletin():
    # Senza rilevazione precedente: la prima coppia e' "n.q." e non va letta come prezzo.
    meta, by = _read("27/2009-01-16_n1949.csv")
    assert meta.issue_date == date(2009, 1, 16)
    e = by["Broni > Vini D.O.C.", "Riesling O.P."]
    assert (e.unit, e.prev_date, e.low, e.high) == ("EUR/L", None, 0.8, 0.9)


def test_rename_keeps_series():
    # Il 9 novembre 2018 "Thaibonnet" diventa "lungo B", con lo stesso prezzo.
    _, by = _read("28/2018-11-09_n6461.csv")
    e = by["Mortara > Riso: Parboiled", "Lungo B"]
    assert (e.prev_low, e.prev_high, e.low, e.high) == (820.0, 850.0, 820.0, 850.0)
    assert canonical("28", "Riso: Parboiled (merce in sacconi da 1t) [Euro/t] null", "Thaibonnet") \
        == ("Riso: Parboiled", "Lungo B")


def test_names():
    for raw, want in (
        (("Grano tenero (umid.14% - imp.2%)", "Biscottiero (p.s. > 72) - prot. max 10,5"),
         ("Grano tenero", "Biscottiero")),
        (("Vini D.O.C (contratti per merce franco cantina) [Euro/l.] - Produzione 2018 .",
          "Moscato I.G.T.2018"), ("Vini D.O.C.", "Moscato I.G.T.")),
        (("Cascami di frumento tenero (sacchi carta) [Euro/t] null", "Tritello"),
         ("Cascami di frumento tenero (in sacchi carta)", "Tritello")),
        (("Legna da ardere (franco magazzino acquirente)", "Legna in pezzatura"), None),
    ):
        assert canonical("", *raw) == want, raw


def test_columns_from_header():
    # Cuneo: codice di riga, unita', IVA; "Prezzo massimo" non contiene "max".
    header = ";ORZO ;Unita' di misura;Prezzo minimo;Prezzo massimo;Prezzo minimo;Prezzo massimo;IVA;Osservazioni;"
    text = ("Cereali ;\nrilevazione settimanale del  28 agosto 2017;\n"
            ";;;rilevazione 07/08/2017;;rilevazione 28/08/2017;\n" + header
            + "\n90;Orzo nazionale ;t;1.153,00;1.158,00;150,00;n.q.;4%;Rinfusa;\n")

    class Exchange:
        ROOTS, UNITS = {"8": "Cereali"}, {}

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "8" / "2017-08-28_n1.csv"
        path.parent.mkdir()
        path.write_text(text, encoding="cp1252")
        _, (e,) = portale.parse_file(path, Exchange, lambda c, g, n, note: (g, f"{n} {note}"))
        assert (e.path, e.name, e.unit) == (("Cereali", "ORZO"), "Orzo nazionale Rinfusa", "EUR/t")
        assert (e.low, e.high, e.prev_low, e.prev_high) == (150.0, None, 1153.0, 1158.0)
        path.write_text(text.replace("150,00", "15o"), encoding="cp1252")
        try:
            portale.parse_file(path, Exchange, lambda *a: a[1:3])
        except ValueError as exc:
            assert "illeggibile" in str(exc)
        else:
            raise AssertionError("prezzo illeggibile accettato")


def test_matches_dataset():
    prices = csvstore.read_prices(DATASET / "prices")
    products = csvstore.read_products(DATASET / "products.csv")
    codes = {(p.category_path, p.name): c for c, p in products.items()}
    for path in sorted(FIXTURES.glob("*/*.csv")):
        meta, by = _read(str(path.relative_to(FIXTURES)))
        for key, e in by.items():
            assert prices[meta.issue_date.isoformat(), codes[key]] == (e.low, e.high), key
            assert products[codes[key]].unit == e.unit != "unknown", key


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
