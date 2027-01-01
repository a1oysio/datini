"""Prezzi all'ingrosso di Padova: indice e parser, su listini veri in tests/fixtures/ --
l'uscita di ``pdftotext -tsv``.

    python -m tests.test_padova
"""
import gzip
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.padova import fetcher, parser
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "padova"
FILES = {("cereali", "2026-12-18"): 30, ("cereali", "2026-11-06"): 30, ("vini", "2026-09-25"): 72,
         ("vini", "2018-04-27"): 22, ("bovini", "2018-05-07"): 31, ("bovini", "2026-12-21"): 31}


def _read(category: str, day: str):
    text = gzip.open(FIXTURES / f"padova_{category}_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), category, f"{day}_n01.pdf")[1]


def _find(entries, path: str, name: str):
    found = [e for e in entries if " > ".join(e.path) == path and e.name.startswith(name)]
    assert len(found) == 1, (path, name, len(found))
    return found[0].low, found[0].high, found[0].unit


def test_index():
    def items(*titles):
        return [{"title": t, "@id": f"https://x/{i}"} for i, t in enumerate(titles)]
    found = fetcher.parse_index(items(
        "Rilevazione uve e vini 25 09 2026", "Rilevazione vini 27 04 2018.pdf", "Rilevazione vini 27 04 2018.xls",
        "Medie delle rilevazioni vini - Gennaio 2018.pdf", "avviso mancata rilevazione 06 08 2021.pdf",
        "Rilevazione vini 23 08 2024"), "vini")         # l'ultimo ha i caratteri illeggibili
    assert [b.filename for b in found] == ["vini/2018-04-27_n17.pdf", "vini/2026-09-25_n39.pdf"]
    assert found[1].url == "https://x/0/@@download/file_principale"
    try:
        fetcher.parse_index(items("Rilevazione vini di dicembre"), "vini")
    except ValueError:
        return
    raise AssertionError("un titolo senza data deve fermare l'indice")


def test_quante_voci():
    for key, n in FILES.items():
        assert len(_read(*key)) == n, key


def test_cereali():
    entries = _read("cereali", "2026-12-18")
    assert _find(entries, "Cereali > Granoni (mais) nazionali", "Giallo alimentare") == (280, 287, "EUR/t")
    # La variazione (-11, -9) sta nelle colonne accanto e non e' un prezzo.
    assert _find(entries, "Materie prime per mangimifici > Semi oleosi e proteici",
                 "Farina di estrazione di soja (prot. 46,5%)") == (502, 508, "EUR/t")
    assert _find(entries, "Cereali > Altri cereali", "Sorgo") == (None, None, "EUR/t")
    assert {e.prev_date for e in entries} == {None}
    # Una riga senza niente nelle colonne dei prezzi: non quotata.
    assert _find(_read("cereali", "2026-11-06"), "Cereali > Granoni (mais) nazionali",
                 "Giallo ibrido nazionale da essiccare") == (None, None, "EUR/t")


def test_bovini():
    entries = _read("bovini", "2026-12-21")
    assert _find(entries, "Bestiame bovino > Da macello > Vitelloni femmine", "Limousine") == (4.92, 5.07, "EUR/kg")
    # La riga senza virgolette: il "kg" del peso fa parte del nome.
    assert _find(entries, "Bestiame bovino > Da ristallo > Vitelli femmine",
                 "Vitelli Charollaise e incroci francesi 350 kg") == (4.51, 4.70, "EUR/kg")
    assert _find(_read("bovini", "2018-05-07"), "Bestiame bovino > Da ristallo > Vitelli femmine da latte",
                 "Blue Belga") == (5.44, 6.01, "EUR/kg")


def test_uve_e_vini():
    entries = _read("vini", "2026-09-25")
    assert _find(entries, "Uve", "Friulara DOCG Bagnoli") == (80, 100, "EUR/100kg")
    assert _find(entries, "Vini", "Colli Euganei Serprino DOC") == (1.20, 1.35, "EUR/L")
    assert _find(entries, "Vini", "Cabernet (gradi 11-12) IGT") == (5.60, 6.10, "EUR/grado-hL")
    assert _find(entries, "Vini", "Mosto concentrato")[2] == "EUR/grado-100kg"
    assert {e.prev_date.isoformat() for e in entries} == {"2026-09-18"}
    # A fine settembre ci sono due annate: la 2025 in "Vini", la 2026 a parte.
    assert sum(e.path == parser.NEW_WINE for e in entries) == 25
    assert _find(_read("vini", "2018-04-27"), "Vini", "Colli Euganei Serprino DOC") == (1.55, 1.75, "EUR/L")


def test_matches_dataset():
    codes = {(p.category_path, p.name): c for c, p in csvstore.read_products(DATASET / "products.csv").items()}
    prices = csvstore.read_prices(DATASET / "prices")
    for category, day in FILES:
        for e in _read(category, day):
            assert prices[day, codes[" > ".join(e.path), e.name]] == (e.low, e.high), (day, e.name)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
