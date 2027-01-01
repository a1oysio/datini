"""Prezzi di Bolzano: indice e parser, su listini veri in tests/fixtures/ -- l'uscita di
``pdftotext -tsv``.

    python -m tests.test_bolzano
"""
import gzip
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.bolzano import fetcher, parser
from pipeline import bologna, csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "bolzano"
FILES = {"2025-01-31": 197, "2025-09-30": 191, "2026-11-30": 191}


def _pages(day: str):
    return parse_tsv(gzip.open(FIXTURES / f"bolzano_{day}.tsv.gz", "rt", encoding="utf-8").read())


def _read(day: str, name: str = ""):
    return parser.parse_pages(_pages(day), name or f"{day}_n{int(day[5:7]):02d}.pdf")


def _find(entries, name: str):
    found = [e for e in entries if e.name == name]
    assert len(found) == 1, (name, len(found))
    return found[0].low, found[0].high, found[0].unit


def test_index():
    page = ('<a href="/media/1/listino-prezzi-ingrosso-2026-2.pdf">x</a><a href="/media/2/schede-tecniche.pdf">x</a>'
            '<a href="/media/3/listino-prezzi-ingrosso-2025-12.pdf">x</a><a href="/media/1/listino-prezzi-ingrosso-2026-2.pdf">x</a>')
    found = fetcher.parse_index(page)
    assert [b.filename for b in found] == ["2025-12-31_n12.pdf", "2026-02-28_n02.pdf"]
    assert found[0].url == "https://www.wifo.bz.it/media/3/listino-prezzi-ingrosso-2025-12.pdf"


def test_voci():
    for day, n in FILES.items():
        meta, entries = _read(day)
        assert (meta.issue_date.isoformat(), len(entries)) == (day, n)
    assert _find(entries, "Golden Delicious I 80/85") == (0.98, 1.07, "EUR/kg")
    assert _find(entries, "Kanzi I 90/95") == (None, None, "EUR/kg")                    # "-"
    assert _find(entries, "Pinot grigio dell'Alto Adige, bottiglia da 0,75 l") == (7.37, 11.45, "EUR/pz")
    assert _find(entries, "Nitrato di calcio 15/16") == (70, 76, "EUR/100kg")
    assert _find(entries, "Acuprici a base di Captano 80%") == (14, 3016, "EUR/kg")     # cosi' nella fonte
    # Il nome va a capo sotto i prezzi.
    assert _find(entries, "Refili franco consegna centrale teleriscaldamento Alto Adige") == (31.5, 34, "EUR/mst")
    assert next(e.path for e in entries if e.name == "Orzo") == (
        "Prodotti per l'agricoltura", "Sementi", "Sementi (franco magazzino grossista)")


def test_casi_strani():
    # Nel settembre 2025 il codice sta in fondo alla pagina e la voce in cima a quella dopo.
    assert _find(_read("2025-09-30")[1], "Müller Thurgau dell'Alto Adige, bottiglia da 0,75 l") == (6.52, 8.28, "EUR/pz")
    # Nel gennaio 2025 certi numeri di riga sono "###", e sotto l'ultima voce c'e' un avviso.
    entries = _read("2025-01-31")[1]
    assert _find(entries, "Müller Thurgau dell'Alto Adige, bottiglia da 0,75 l") == (6.49, 8.45, "EUR/pz")
    assert _find(entries, "Insetticidi a base di Lufenurone") == (None, None, "EUR/kg")


def test_mese_sbagliato():
    try:
        _read("2026-11-30", "2026-10-31_n10.pdf")
    except ValueError:
        return
    raise AssertionError("il mese del nome e quello del PDF devono essere uguali")


def test_listino_disegnato():
    # Solo numeri di riga: va saltato, non contato come guasto.
    pages, real = _pages("2026-03-31"), bologna.read_pages
    bologna.read_pages = lambda path: pages
    try:
        assert bologna._is_notice(Path("2026-03-31_n03.pdf"))
    finally:
        bologna.read_pages = real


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
