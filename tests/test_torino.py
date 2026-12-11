"""Borsa Merci di Torino: l'elenco dei listini e il parser, su tre listini veri
(2011, 2019, 2026) in tests/fixtures/ -- l'uscita di ``pdftotext -tsv``, senza rete
e senza poppler.  ``python -m tests.test_torino`` (o pytest).
"""
import csv
import gzip
from datetime import date
from pathlib import Path

from exchanges.bologna.pdfwords import parse_tsv
from exchanges.torino import fetcher, parser
from exchanges.torino.aliases import canonical

FIXTURES = Path(__file__).parent / "fixtures"
DATASET = Path(__file__).parent.parent / "dataset" / "torino"


def _read(name: str):
    text = gzip.open(FIXTURES / f"torino_{name}.tsv.gz", "rt", encoding="utf-8").read()
    return parser.parse_pages(parse_tsv(text), f"{name}.pdf")


def test_index():
    page = """
    <a href="/sites/default/files/prezzi-merci/766_BM_46_2026.pdf">46 del 03/12/2026</a>
    <a href="/sites/default/files/prezzi-merci/766_BM_46_2026.pdf">46 del 03/12/2026</a>
    <a href="/sites/default/files/prezzi-merci/609%20BM_35_2023.pdf">35 del 31/08/2023</a>
    <a href="/sites/default/files/prezzi-merci/000_BM__01_2011.pdf">13.01.2011</a>
    <a href="/sites/default/files/prezzi-merci/393_BM_10_2019.pdf">10 del 07/03/2019</a>
    <a href="/sites/default/files/prezzi-merci/393_BM_10b_2019.pdf">10 del 07/03/2019</a>
    <a href="/sites/default/files/420_BM_37_2019.pdf">37 del 26/09/2019</a>
    <a href="/sites/default/files/prezzi-merci/BM_Regolamento.pdf">Regolamento generale</a>
    """
    got = [(b.number, b.date, b.url.rsplit("/", 1)[-1]) for b in fetcher.parse_index(page)]
    assert got == [
        (1, date(2011, 1, 13), "000_BM__01_2011.pdf"),
        (10, date(2019, 3, 7), "393_BM_10b_2019.pdf"),     # la riedizione vale piu' dell'originale
        (37, date(2019, 9, 26), "420_BM_37_2019.pdf"),
        (35, date(2023, 8, 31), "609%20BM_35_2023.pdf"),
        (46, date(2026, 12, 3), "766_BM_46_2026.pdf"),
    ]


def test_matches_dataset():
    """Come per le altre borse: il listino riletto dice quello che sta nei CSV."""
    with (DATASET / "products.csv").open(encoding="utf-8") as fh:
        codes = {(r["category_path"], r["name"]): r["code"] for r in csv.DictReader(fh)}
    for name in ("2011-01-13_n01", "2019-10-10_n38", "2026-12-03_n46"):
        meta, entries = _read(name)
        with (DATASET / "prices" / f"{meta.issue_date.year}.csv").open(encoding="utf-8") as fh:
            published = {r["code"]: tuple(float(r[k]) if r[k] else None for k in ("low", "high"))
                         for r in csv.DictReader(fh) if r["date"] == meta.issue_date.isoformat()}
        assert {codes[" > ".join(e.path), e.name]: (e.low, e.high) for e in entries} == published, name


def _by_name(entries):
    out = {(e.path, e.name): e for e in entries}
    assert len(out) == len(entries), "voci duplicate"
    return out


def test_2026():
    meta, entries = _read("2026-12-03_n46")
    assert (meta.issue_number, meta.issue_date, len(entries)) == (46, date(2026, 12, 3), 135)
    by = _by_name(entries)
    urea = by[(("4° GRUPPO", "FERTILIZZANTI", "Azotati semplici"), "Urea agricola 46%")]
    assert (urea.low, urea.high, urea.prev_low, urea.prev_high) == (630, 640, 630, 640)
    assert urea.date == date(2026, 12, 3) and urea.prev_date == date(2026, 11, 26)
    assert urea.unit == "EUR/t"
    # Il prezzo migliaia col punto, la variazione scartata, la settimana prima distinta.
    glutine = by[(("2° GRUPPO", "Amidi"), "Glutine di mais prot. 58% s.t.q.")]
    assert (glutine.low, glutine.high, glutine.prev_low, glutine.prev_high) == (1055, 1065, 1035, 1045)
    # NQ e' assente, non zero.
    assert by[(("1° GRUPPO", "FRUMENTI TENERI", "Nazionali"), "Altri usi 72/74 um. 14%")].low is None
    # Righe rientrate: il genitore entra nel nome.
    assert (("1° GRUPPO", "FARINE E CASCAMI", "Cascami di frumento tenero"), "Tritello - sacco") in by
    assert any(n.startswith("Di soia tostata - estera b) proteine 46,50%") for _, n in by)
    # I sacchi non sono €/t.
    assert by[(("4° GRUPPO", "SACCHI"), "Di juta 70x120 aperto - per sacco")].unit == "unknown"


def test_2019():
    meta, entries = _read("2019-10-10_n38")
    assert (meta.issue_number, meta.issue_date) == (38, date(2019, 10, 10))
    by = _by_name(entries)
    # In questo listino la categoria sta in mezzo a nomi su due righe.
    forza = [e for (p, n), e in by.items() if n.startswith("Frumento di forza")]
    assert len(forza) == 1 and (forza[0].low, forza[0].high) == (212, 222)


def test_2011():
    # Testata solo nella prima pagina, titoli in maiuscolo, e righe "z 0,00" di riempimento.
    meta, entries = _read("2011-01-13_n01")
    assert (meta.issue_number, meta.issue_date) == (1, date(2011, 1, 13))
    by = _by_name(entries)
    assert not any(e.name.lower() == "z" for e in entries)
    # Migliaia senza punto ("1220,00"): perderle lascia la voce non quotata.
    rice = by[(("3° GRUPPO", "RISI E SOTTOPRODOTTI", "Risi (in confezione)"), "Superfini - Arborio")]
    assert (rice.low, rice.high) == (1220, 1260)
    nitrato = by[(("4° GRUPPO", "FERTILIZZANTI", "Azotati semplici"), "Nitrato ammonico 26%")]
    assert (nitrato.low, nitrato.high, nitrato.prev_low, nitrato.prev_high) == (280, 295, 275, 290)
    assert (("4° GRUPPO", "FERTILIZZANTI", "Azotati semplici"), "Calciocianamide - oleata 20/21% (polvere)") in by
    # Stesse chiavi dei listini recenti: gruppo senza sottotitolo, esteri, niente trattino.
    wheat = ("1° GRUPPO", "FRUMENTI TENERI")
    assert (wheat + ("Esteri",), "Statunitense: NorthernSpring c.e.2% prot.15%") in by
    assert (wheat + ("Esteri",), "Canadese a) Western Red Spring n.2 c.e.1% prot.15%") in by
    assert (wheat + ("Nazionali",), "Altri usi 65/70") in by


def test_fertilizer_names():
    path = ("4° GRUPPO", "FERTILIZZANTI")
    for old, new in (
        ("Nitrato di calcio 15/16%", "Nitrato di calcio 16%"),
        ("Calciocianamide - granulare 19/21%", "Calciocianamide - granulare 21%"),
        ("Perfosfato minerale granulare 19/21% di P 2 O 5",
         "Perfosfato minerale granulare 21% di P2 O5"),
        ("Triplogranulare 40 / 46 %", "Triplogranulare 46%"),
        ("18 - 46 - 0", "18-46-0"),
        ("Calciocianamide - oleata 20/21% (polvere)",) * 2,
    ):
        assert canonical(path, old) == (path, new), old


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
