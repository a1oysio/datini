"""Borsa Merci di Pescara: indice e parser, su tre listini veri in tests/fixtures/ --
l'uscita di ``pdftotext -tsv``.

    python -m tests.test_pescara
"""
import gzip
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.pescara import fetcher, parser
from exchanges.pescara.aliases import canonical
from pipeline import csvstore

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "pescara"
FILES = {"2017-09-11": 24, "2022-08-22": 20, "2026-12-14": 34}


def _read(day: str):
    text = gzip.open(FIXTURES / f"pescara_{day}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), f"{day}_n{FILES[day]:02d}.pdf")


def _find(entries, path: str, name: str):
    found = [e for e in entries if e.path[0].startswith(path) and e.name.startswith(name)]
    assert len(found) == 1, (path, name, len(found))
    return found[0].low, found[0].high, found[0].unit


def test_index():
    page = "".join(f'<a href="output_allegato.php?id={i}">{t}</a>' for i, t in enumerate((
        "Listino n. 34 del 14/12/2026", "Listino n° 7 del 26/03/202", "Listino n. 24 del 10.09.2026",
        "Listino n. 23 del 04/09/2017", "")))
    assert [b.filename for b in fetcher.parse_index(page)] == [
        "2026-03-26_n07.pdf", "2026-09-10_n24.pdf", "2026-12-14_n34.pdf"]
    try:
        fetcher.parse_index('<a href="output_allegato.php?id=1">Listino di dicembre</a>')
    except ValueError:
        return
    raise AssertionError("un titolo senza data deve fermare l'indice")


def test_due_impaginazioni():
    meta, entries = _read("2017-09-11")
    assert (meta.issue_date.isoformat(), len(entries)) == ("2017-09-11", 124)
    assert _find(entries, "Cereali", "Grano tenero > kg hl 79") == (170, 180, "EUR/t")
    assert _find(entries, "Vini DOP", "Cerasuolo d’Abruzzo D.O.P. a gr. 12,50/13,00") == (6.1, 6.2, "EUR/grado-100kg")
    assert _find(entries, "Bovini da allevamento", "Giovenche") == (1400, 1800, "EUR/pz")

    _, entries = _read("2026-12-14")            # nome su due colonne, listino precedente accanto
    assert len(entries) == 139
    assert _find(entries, "Sfarinati", "Farina di grano tenero tipo 00 in sacchi carta da kg 25 W 200/220")[:2] == (465, 515)
    assert _find(entries, "Suini", "Magroni Kg. 65-90") == (None, None, "EUR/kg")       # "vedi quotazioni CUN"
    assert {e.prev_date.isoformat() for e in entries} == {"2026-11-30"}


def test_avanzi_di_correzioni():
    # N. 20 del 2022: "3" sotto "355,00", "19,00" sotto "18,00-19,00"...
    _, entries = _read("2022-08-22")
    assert len(entries) == 128
    assert _find(entries, "Cereali", "Grano tenero > kg hl 79")[:2] == (355, 365)
    assert _find(entries, "Cereali", "Avena")[:2] == (290, 300)
    assert _find(entries, "Uve", "Montepulciano su telone gr. 18,00-19,00 BABO 2^ qual.") == (None, None, "EUR/100kg")
    assert _find(entries, "Oli commestibili", "Olio di semi “Soia”")[:2] == (None, 72)
    # Scritto "100 kg", ma e' il prezzo della confezione.
    assert _find(entries, "Oli commestibili", "Olio extra vergine di oliva prod. Abruzzo Prov.di Pescara "
                 "acidità max 0,60 in confezioni") == (35, 40, "EUR/pz")


def test_annata():
    for raw in ("Olio di semi “Mais” 2022", "Olio di semi “Mais”"):
        assert canonical("Oli commestibili", raw, "100 kg") == ("Olio di semi “Mais”", "EUR/100kg")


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
