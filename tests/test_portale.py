"""Il portale prezzi delle Camere di commercio: indice, colonne e voci di Pavia, Cuneo,
Parma, Piacenza e Reggio Emilia, su CSV veri in tests/fixtures/.  ``python -m tests.test_portale``.
"""
import tempfile
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from exchanges.cuneo import parser as cuneo
from exchanges.cuneo.aliases import canonical as cuneo_canonical
from exchanges.pavia import parser as pavia
from exchanges.parma import parser as parma
from exchanges.pavia.aliases import canonical
from exchanges.piacenza import parser as piacenza
from exchanges.portale import parser as portale
from exchanges.portale import fetcher
from exchanges.portale.fetcher import parse_index
from exchanges.reggio_emilia import parser as reggio_emilia
from pipeline import bologna, csvstore
from pipeline.pavia import PAVIA

ROOT = Path(__file__).parent
FIXTURES = ROOT / "fixtures"
DATASET = ROOT.parent / "dataset"


def _read(rel: str, exchange=pavia):
    slug = exchange.__name__.split(".")[1].replace("_", "-")
    meta, entries = exchange.parse_file(FIXTURES / slug / rel)
    by = {(" > ".join(e.path), e.name): e for e in entries}
    assert len(by) == len(entries), "voci doppie"
    return meta, by


def test_index():
    page = ('<a href="?listCategory=12">Rilevazione dal 9 al 22 novembre 2026 - Commissione '
            'del 23 novembre 2026</a><a href="?listCategory=7">Rilevazione del  1° marzo 2010</a>')
    assert [(b.number, b.date, b.filename) for b in parse_index(page, "http://x", "28")] == [
        (12, date(2026, 11, 23), "28/2026-11-23_n12.csv"), (7, date(2010, 3, 1), "28/2010-03-01_n7.csv")]


def test_blocked_server():
    import requests

    def run(*answers):
        answers, waits = list(answers), []

        class Session:
            def get(self, url, **_):
                answer = answers.pop(0)
                if answer is None:
                    raise requests.ConnectTimeout("bloccato")
                return answer
        fetcher._session = None
        with patch.object(requests, "Session", Session), patch.object(fetcher.time, "sleep", waits.append):
            got = []
            while answers:
                try:
                    got.append(fetcher._get("http://x", 1))
                except requests.ConnectTimeout:
                    got.append("errore")
        fetcher._session = None
        return got, waits

    # Cade a meta': aspetta e riprende.  Mai risposto, o caduto del tutto: errore.
    pause = fetcher.PAUSE
    assert run("a", None, "b") == (["a", "b"], [pause, 60])
    assert run(None) == (["errore"], [])
    assert run("a", None, None, None) == (["a", "errore"], [pause, 60, 180])


def test_weekly_recheck():
    lunedi = datetime(2027, 1, 4, 14)
    assert bologna.recheck_today(PAVIA, lunedi)
    assert not bologna.recheck_today(PAVIA, lunedi.replace(hour=0))
    assert not bologna.recheck_today(PAVIA, lunedi.replace(day=5))
    assert bologna.recheck_today(bologna.BOLOGNA, lunedi.replace(hour=0))

    # Gli altri giorni: la data nuova e il numero uscito in ritardo, non i gia' visti.
    meta = csvstore.read_meta(DATASET / "pavia" / "meta.json")
    last, number = date.fromisoformat(meta["last_date"]), meta["last_issue_number"]
    listed = [fetcher.Bulletin(number - 1, last, "28", "visto"), fetcher.Bulletin(number, last, "28", "visto"),
              fetcher.Bulletin(number + 1, last - timedelta(2), "27", "in ritardo"),
              fetcher.Bulletin(number + 2, last + timedelta(7), "28", "nuovo")]
    for only_unseen, want in (True, ["in ritardo", "nuovo"]), (False, ["in ritardo", "visto", "visto", "nuovo"]):
        asked = []
        fake = SimpleNamespace(list_bulletins=lambda: sorted(listed, key=lambda b: (b.date, b.number)),
                               fetch=lambda b, *_, **__: (200, asked.append(b.url) or Path(b.filename)))
        with patch.object(bologna, "merge", return_value={"failed": 0, "new_rows": 0, "before": {}, "origin": {}}):
            bologna.update(DATASET / "pavia", Path("unused"), 30, 0, True, replace(PAVIA, fetcher=fake), only_unseen)
        assert asked == want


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


def test_cuneo_breeds():
    # Il titolo della razza, su una riga sola, vale per tutti i gruppi che seguono.
    _, by = _read("14/2026-12-14_n20599.csv", cuneo)
    cattle = "Bestiame > Bovini da macello > "
    assert {k[0].removeprefix(cattle).split(" > ")[0] for k in by if k[0].startswith(cattle)} >= {
        "Razza Piemontese", "Limousine", "Razza Frisona"}
    # Il 30 ottobre 2015 cambia la fascia di peso, non il prezzo.
    _, by = _read("14/2015-10-30_n5191.csv", cuneo)
    e = by[cattle + "Razza Piemontese > Vitellone inferiore a 24 mesi > Della coscia", "Femmine (da Kg. 400 a Kg. 450)"]
    assert (e.prev_low, e.prev_high, e.low, e.high) == (3.7, 3.85, 3.7, 3.85)


def test_cuneo_unclosed_quote():
    # Una riga del 2026 ha una virgoletta di troppo: le sette righe dopo non vanno perse.
    _, by = _read("21/2026-11-11_n20468.csv", cuneo)
    e = by["Uve da vino > Vini DOC", "LANGHE FAVORITA"]
    assert (e.unit, e.low, e.high) == ("EUR/kg", 0.89, 1.0)


def test_cuneo_names():
    for raw, want in (
        (("8", "FRUMENTO DON MAX 1.250", "Thai Bonnet"), ("Cereali e derivati > Frumento", "Lungo B")),
        (("8", "CASCAMI", "Crusca", "Sacco merce"), ("Cereali e derivati > Cascami", "Crusca (in sacchi)")),
        (("8", "LEGUMI SECCHI E DERIVATI", "Fagioli secchi:"), None),
        (("22", "x", "BARBERA D'ALBAD.O.C.G. 2016"), ("Vini DOC e DOCG", "BARBERA D'ALBA D.O.C. 2016")),
        (("12", "Conigli da macello:", "Capponi"), ("Avicoli, conigli e uova > Altri volatili", "Capponi")),
    ):
        assert cuneo_canonical(*raw) == want, (raw, cuneo_canonical(*raw))


def test_emilia():
    _, by = _read("6/2026-12-23_n3991.csv", parma)
    path = "Salumi > Prosciutto di Parma con osso alla produzione per partite intere, stagionatura 14 mesi e oltre"
    assert (path, "Da 9,5 kg e oltre") in by
    # La valle sta sopra le testate; l'annata e il "?/ettogrado" non restano.
    _, by = _read("32/2024-09-19_n630.csv", piacenza)
    e = by["Uve > Val Nure > Uve per vini DOC Colli Piacentini", "Pinot Nero"]
    assert (e.unit, e.low, e.high) == ("EUR/100kg", 55.0, 65.0)
    _, by = _read("20/2026-07-02_n3396.csv", piacenza)
    assert by["Vini > Vini Sfusi", "Vini sfusi in cisterna Rosso"].unit == "EUR/grado-hL"
    e = by["Vini > Vini DOC Colli Piacentini in cisterna", "Barbera"]
    assert (e.unit, e.low, e.high) == ("EUR/L", 0.75, 0.8)
    assert by["Vini > Vini DOC in bottiglia (da l 0,75 vetro compreso, cartone da 12)", "Gutturnio Riserva"].high == 12.0
    # Le uve, ferme al 2021, non si leggono.
    _, by = _read("30/2025-06-03_n1770.csv", reggio_emilia)
    e = by["Vini e mosti > Vini", "Vino Lambrusco Emilia rosso"]
    assert (e.unit, e.low, e.high) == ("EUR/grado-100kg", 5.1, 5.5)
    assert not any("Uv" in name for _, name in by)


def test_matches_dataset():
    for exchange in (pavia, cuneo, parma, piacenza, reggio_emilia):
        slug = exchange.__name__.split(".")[1].replace("_", "-")
        prices = csvstore.read_prices(DATASET / slug / "prices")
        products = csvstore.read_products(DATASET / slug / "products.csv")
        codes = {(p.category_path, p.name): c for c, p in products.items()}
        for path in sorted((FIXTURES / slug).glob("*/*.csv")):
            meta, by = _read(str(path.relative_to(FIXTURES / slug)), exchange)
            for key, e in by.items():
                assert prices[meta.issue_date.isoformat(), codes[key]] == (e.low, e.high), key
                assert products[codes[key]].unit == e.unit != "unknown", key


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
