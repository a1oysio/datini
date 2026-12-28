"""Guasti della fonte e giorni di chiusura: cosa ferma l'aggiornamento e cosa no.

``python -m tests.test_update`` (o pytest).  Non serve la rete ne' poppler: le
risposte della fonte sono finte.
"""
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from exchanges.bologna.pdfwords import Page, Word
from pipeline import bologna, energia, update

FIXTURE = Path(__file__).parent / "fixtures" / "1451.xml"
LAST = 1451

# Il n. 1476, com'e' stato pubblicato.
CLOSED = ('<?xml version="1.0" encoding="UTF-8"?><rilevazione><nome>LUNEDI\'  28  DICEMBRE 2026 '
          "** CHIUSO PER FESTIVITA' NATALIZIE **</nome><commissioni/></rilevazione>")
SUSPENDED = CLOSED.replace("CHIUSO PER FESTIVITA' NATALIZIE", "SOSPESA PER FERIE")
NOT_FOUND = "<!DOCTYPE html><html><head><title>Pagina non trovata</title><meta></head></html>"


def _run(answers: dict[int, object]) -> dict:
    """Aggiorna un dataset che finisce al n. 1451.  ``answers``: per numero, lo
    stato HTTP o il testo servito con 200; dove manca, 500 come la fonte."""
    def fetch_one(num, dest, overwrite, timeout):
        answer = answers.get(num, 500)
        if isinstance(answer, int):
            return answer, None
        path = dest / f"{num}.xml"
        path.write_text(answer, encoding="utf-8")
        return 200, path

    with tempfile.TemporaryDirectory() as tmp:
        dataset = Path(tmp) / "verona"
        dataset.mkdir()
        meta = dataset / "meta.json"
        meta.write_text(f'{{"last_issue_number": {LAST}}}')
        with mock.patch.object(update.fetcher, "fetch_one", fetch_one):
            try:
                return update.update(dataset, Path(tmp) / "xml", sleep=0, recheck=2)
            except SystemExit:
                assert [p.name for p in dataset.iterdir()] == ["meta.json"], "dataset toccato"
                raise


def _fails(fn, *args) -> None:
    try:
        fn(*args)
    except SystemExit:
        return
    raise AssertionError(f"doveva fermarsi: {args}")


KNOWN = {LAST: FIXTURE.read_text(encoding="utf-8")}


def test_unpublished_numbers_are_not_a_failure():
    # Il 1450 e i numeri nuovi rispondono 500: buchi, non guasti.
    stats = _run(KNOWN)
    assert (stats["last_issue"], stats["parsed"], stats["downloaded"]) == (LAST, 1, 0)


def test_source_down_is_a_failure():
    _fails(_run, {**KNOWN, LAST + 1: 0})            # rete assente
    _fails(_run, {**KNOWN, LAST + 1: 503})
    _fails(_run, {})                                # 500 anche per l'ultimo noto
    _fails(_run, {**KNOWN, LAST + 1: NOT_FOUND})    # pagina d'errore servita con 200


def test_unreadable_bulletin_with_prices_is_a_failure():
    _fails(_run, {**KNOWN, LAST + 1: SUSPENDED.replace(
        "<commissioni/>", "<prodotti><prodotto><id>1</id></prodotto></prodotti>")})


def test_closing_days_are_skipped():
    rows = _run(KNOWN)["new_rows"]
    for notice in (CLOSED, SUSPENDED):
        stats = _run({**KNOWN, LAST + 1: notice})
        assert (stats["last_issue"], stats["new_rows"]) == (LAST + 1, rows)


def test_energia_closing_day_is_skipped():
    with tempfile.TemporaryDirectory() as tmp:
        for text, failed in ((SUSPENDED, 0), (NOT_FOUND, 1)):
            path = Path(tmp) / "1.xml"
            path.write_text(text, encoding="utf-8")
            assert energia.merge([(1, path)], {}, {})["failed"] == failed


def test_pdf_notice_is_skipped_but_a_changed_layout_is_not():
    def parse_file(path):
        raise ValueError("nessun prezzo trovato")
    source = bologna.Source(bologna.exchange, None, SimpleNamespace(parse_file=parse_file))
    for words, failed in ((0, 0), (12, 0), (372, 1)):     # 372: il listino vero piu' corto
        pages = [Page(1, 595, 842, [Word(0, 1, 0, 1, "x")] * words)]
        with mock.patch.object(bologna, "read_pages", lambda path: pages, create=True):
            stats = bologna.merge([Path("a.pdf")], {}, bologna.Codebook({}), source)
        assert stats["failed"] == failed, words


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
