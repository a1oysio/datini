"""Gli indici SPAI: un prezzo nazionale per prodotto, dalle piazze che lo quotano.

Per ogni giorno di listino si prende l'ultimo prezzo di ogni piazza del paniere (media di
minimo e massimo), se non ha piu' di ``MAX_AGE`` giorni: l'indice e' la mediana, in EUR/t.
Con meno di ``MIN_MARKETS`` piazze non c'e' valore, come d'estate per la soia.

Non e' un indice a catena, di quelli che sommano le variazioni: con le pause estive l'errore
si accumulava, fino al 48% sulla soia del 2009.  La mediana dei livelli non ha memoria.

Gli indici non stanno in ``dataset/``: ``pipeline.publish`` li ricalcola a ogni deploy.
"""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import median
from typing import NamedTuple, Optional

from pipeline import csvstore

SLUG = "indici"
UNIT = "EUR/t"
MAX_AGE = 28
MIN_MARKETS = 3


class Market(NamedTuple):
    name: str
    exchange: str               # la cartella in dataset/
    codes: tuple[str, ...]      # piu' d'uno se la voce ha cambiato codice; per ultimo quello in corso


# Solo merce nazionale e convenzionale, quotata a tonnellata.
INDICES = {
    "SPAI-SOIA": ("Soia nazionale", (
        Market("Bologna", "bologna", ("650",)),
        Market("Cuneo", "cuneo", ("268",)),
        Market("Mantova", "mantova", ("35",)),
        Market("Milano", "milano", ("192",)),
        Market("Mortara", "pavia", ("76",)),
        Market("Pavia-Voghera", "pavia", ("16", "402")),
        Market("Torino", "torino", ("56",)),
        Market("Treviso", "treviso", ("256",)),
        Market("Verona", "verona", ("73",)),
    )),
    "SPAI-MAIS": ("Mais nazionale", (
        Market("Bologna", "bologna", ("1127",)),
        Market("Cuneo", "cuneo", ("250",)),
        Market("Mantova", "mantova", ("32",)),
        Market("Milano", "milano", ("4",)),
        Market("Mortara", "pavia", ("72",)),
        Market("Pavia-Voghera", "pavia", ("12", "399")),
        Market("Perugia", "perugia", ("27",)),
        Market("Roma", "roma", ("33",)),
        Market("Torino", "torino", ("42",)),
        Market("Treviso", "treviso", ("244",)),
        Market("Verona", "verona", ("14",)),
    )),
}

INFO = {
    "slug": SLUG,
    "name": "Indici SPAI",
    "section": "Indici SPAI",
    "publisher": "Elaborazione di SPAI sui listini delle borse merci: non è una quotazione ufficiale",
    "description": "Un prezzo nazionale per prodotto, che si aggiorna ogni giorno in cui almeno una "
                   "piazza pubblica il listino.",
    "license": "elaborazione da più fonti: valgono le condizioni di ogni borsa. Torino e Treviso sono "
               "CC BY-NC-ND 3.0 IT, Milano vieta la rivendita",
    "notes": [
        f"L'indice è la mediana dell'ultimo prezzo di ogni piazza, preso a metà fra minimo e massimo. "
        f"Contano i prezzi degli ultimi {MAX_AGE} giorni e servono almeno {MIN_MARKETS} piazze.",
        "La banda del grafico va dalla piazza più bassa alla più alta.",
        "Quando le borse smettono di quotare, come d'estate per la soia, l'indice si ferma.",
        "Le condizioni di resa non sono uguali dappertutto: c'è chi quota franco partenza e chi "
        "franco arrivo. Parte della differenza fra una piazza e l'altra viene da qui.",
    ],
}

Quote = tuple[float, float]                         # minimo e massimo
Point = tuple[str, float, float, float]             # data, piazza piu' bassa, piu' alta, mediana


def _back(day: str, days: int) -> str:
    return (date.fromisoformat(day) - timedelta(days=days)).isoformat()


def mid(quote: Quote) -> float:
    return sum(quote) / 2


def compute(quotes: dict[str, dict[str, Quote]]) -> list[Point]:
    """La serie dell'indice da ``{piazza: {data: (minimo, massimo)}}``."""
    by_day: dict[str, dict[str, float]] = defaultdict(dict)
    for market, series in quotes.items():
        for day, quote in series.items():
            by_day[day][market] = mid(quote)

    latest: dict[str, tuple[str, float]] = {}
    out = []
    for day in sorted(by_day):
        latest.update({m: (day, price) for m, price in by_day[day].items()})
        oldest = _back(day, MAX_AGE)
        live = [price for quoted, price in latest.values() if quoted >= oldest]
        if len(live) >= MIN_MARKETS:
            out.append((day, *(round(x, 2) for x in (min(live), max(live), median(live)))))
    return out


def value_before(points: list[Point], days: int) -> Optional[float]:
    """L'indice di ``days`` giorni prima dell'ultimo; None se allora era fermo."""
    target = _back(points[-1][0], days)
    past = [p for p in points if _back(target, MAX_AGE) <= p[0] <= target]
    return past[-1][3] if past else None


def load(root: Path) -> dict[str, tuple[dict[str, dict[str, Quote]], str]]:
    """Per ogni indice le quotazioni delle piazze e l'ultimo listino, quotato o no."""
    wanted: dict[tuple[str, str], tuple[str, str]] = {}
    for ticker, (_, markets) in INDICES.items():
        for m in markets:
            wanted.update({(m.exchange, code): (ticker, m.name) for code in m.codes})

    out = {t: ({m.name: {} for m in markets}, "") for t, (_, markets) in INDICES.items()}
    for exchange in sorted({e for e, _ in wanted}):
        products = csvstore.read_products(root / exchange / "products.csv")
        for e, code in wanted:
            if e == exchange and (code not in products or products[code].unit != UNIT):
                raise ValueError(f"paniere degli indici: {exchange} {code} manca o non è in {UNIT}")
        for (day, code), (low, high) in sorted(csvstore.read_prices(root / exchange / "prices").items()):
            if (exchange, code) not in wanted:
                continue
            ticker, market = wanted[(exchange, code)]
            quotes, listed = out[ticker]
            out[ticker] = (quotes, max(listed, day))
            if low is not None or high is not None:
                quotes[market][day] = (low if low is not None else high,
                                       high if high is not None else low)
    return out


def publish(root: Path, out_dir: Path) -> dict[str, int]:
    """Scrive ``index.json`` e una serie per indice, nella forma delle borse.  In piu' ogni
    punto ha la mediana per quarto valore, e ogni prodotto le sue piazze."""
    series_dir = out_dir / "series"
    series_dir.mkdir(parents=True, exist_ok=True)

    index, sizes = [], {}
    for ticker, (quotes, listed) in load(root).items():
        name, markets = INDICES[ticker]
        points = compute(quotes)
        last = points[-1][0]
        week, year = value_before(points, 7), value_before(points, 365)
        rows = []
        for m in markets:
            if not quotes[m.name]:
                continue
            day = max(quotes[m.name])
            rows.append({"name": m.name, "exchange": m.exchange, "code": m.codes[-1], "date": day,
                         "price": list(quotes[m.name][day]), "live": day >= _back(last, MAX_AGE)})
        index.append({
            "code": ticker, "name": name, "category": INFO["section"], "group": INFO["section"],
            "path": INFO["section"], "unit": UNIT,
            "n": len(points), "first": points[0][0], "last": last,
            # Un listino senza prezzo di pochi giorni dopo non vuol dire che la stagione e' finita.
            "listed": listed if last < _back(listed, MAX_AGE) else last,
            "now": [points[-1][3]] * 2,
            "before": [week] * 2 if week is not None else None,
            "year": year,
            "markets": sorted(rows, key=lambda r: (-mid(r["price"]), r["name"])),
        })
        (series_dir / f"{ticker}.json").write_text(
            json.dumps({"code": ticker, "unit": UNIT, "name": name, "points": points},
                       separators=(",", ":")), encoding="utf-8")
        sizes[ticker] = len(points)

    (out_dir / "index.json").write_text(
        json.dumps({"exchange": INFO, "products": index}, ensure_ascii=False,
                   separators=(",", ":")), encoding="utf-8")
    return sizes
