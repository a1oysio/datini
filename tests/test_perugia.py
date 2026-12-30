"""Borsa Merci di Perugia: indice e parser, su due listini veri in tests/fixtures/ --
l'uscita di ``pdftotext -tsv``.

    python -m tests.test_perugia
"""
import gzip
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.perugia import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "perugia"
FILES = {"2025-01-07": 1, "2026-12-22": 46}


def _read(day: str):
    text = gzip.open(FIXTURES / f"perugia_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), f"{day}_n{FILES[day]:02d}.pdf")


def _find(entries, path: str, name: str):
    found = [e for e in entries if path in " > ".join(e.path) and e.name.startswith(name)]
    assert len(found) == 1, (path, name, len(found))
    return found[0].low, found[0].high, found[0].unit


def test_index():
    url = "https://www.umbria.camcom.it/++api++/listini/"
    items = [{"title": t, "@id": url + str(i)} for i, t in enumerate((
        "Listino borsa merci n. 44 del 1° dicembre 2026", "Listino borsa merci n.32 dell'8 settembre 2026",
        "Listino borsa merci n. 6 del 17 febbraio", "Multimedia"))]
    found = fetcher.parse_index(items)
    assert [b.filename for b in found] == ["2026-02-17_n06.pdf", "2026-09-08_n32.pdf", "2026-12-01_n44.pdf"]
    assert found[-1].url == "https://www.umbria.camcom.it/listini/0/@@download/file_principale"
    try:
        fetcher.parse_index([{"title": "Listino di dicembre", "@id": url}])
    except ValueError:
        return
    raise AssertionError("un titolo senza data deve fermare l'indice")


def test_voci():
    meta, entries = _read("2026-12-22")
    assert (meta.issue_date.isoformat(), len(entries)) == ("2026-12-22", 280)
    assert _find(entries, "Teneri", "Fino") == (228, 234, "EUR/t")
    # Il nome comincia sotto il numero, o continua due righe piu' giu'.
    assert _find(entries, "Duri", "Sotto-mercantile") == (None, None, "EUR/t")
    assert _find(entries, "Sfuso", "Olio extra vergine di oliva, produzione nazionale (con") == (4.5, 5, "EUR/kg")
    assert _find(entries, "tipici", "zafferano") == (22000, 25000, "EUR/kg")            # quotato al grammo
    assert _find(entries, "Mosti e vini", "vino DOC rosso") == (100, 120, "EUR/100kg")
    assert _find(entries, "Bestiame da macello > Vacche", "Chianina 1° qualità") == (2.62, 2.86, "EUR/kg")
    assert _find(entries, "scorte morte", "Letame ovino") == (40, 44, "EUR/m3")


def test_prezzi_una_riga_sotto():
    # N. 1 del 2025: i prezzi di manze e vacche sono una riga piu' in basso.
    _, entries = _read("2025-01-07")
    path = "Bestiame da allevamento > Manze"
    assert _find(entries, path, "Razza Chianina da 12 a 14")[:2] == (3.22, 4.57)
    assert _find(entries, path, "Frisona")[:2] == (1.76, 2.17)
    path = "Bestiame da allevamento > Vacche"
    assert _find(entries, path, "Razza Chianina")[:2] == (2.74, 5.04)
    assert _find(entries, path, "Frisona – Pezzata nera 2°")[:2] == (0.72, 1.1)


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
