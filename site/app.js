/* Dashboard dei prezzi delle borse merci.
   Sito statico: la prima pagina legge api/index.json e mette le borse sulla
   mappa, una per città (?c=<città>); scelta una sezione (?b=<nome>) tutto arriva da api/<nome>/index.json e
   api/<nome>/series/<code>.json. */
'use strict';

const $ = (sel) => document.querySelector(sel);
const fmtNum = (n) => n.toLocaleString('it-IT');
// Tre decimali sotto i 10 euro: il gasolio si legge al millesimo di euro al litro.
const fmtPrice = (v) => v == null ? '—'
  : v.toLocaleString('it-IT', { maximumFractionDigits: Math.abs(v) < 10 ? 3 : 2 });

const REPO = 'https://github.com/a1oysio/spai';

let EXCHANGE = null, API = '';
let CATALOG = [];
let META = {};
let chart = null, sLow = null, sHigh = null, sMid = null, sBox = null;
let lastPriceLine = null, lastPriceOwner = null;
let current = null, currentPoints = [], range = 0;
// '' = una barra per rilevazione; 'W' | 'M' | 'Y' = raggruppate per periodo.
let bucket = '', view = 'line';
// I periodi disegnati adesso, e l'indice per data: il crosshair restituisce una
// data, non l'oggetto, e cercarla nell'array a ogni movimento del mouse sarebbe
// una scansione lineare per pixel.
let currentBuckets = [], bucketIndex = new Map();

/* ---------- avvio ---------- */

async function fetchJson(url) {
  const res = await fetch(url);
  return res.ok ? res.json() : null;
}

async function boot() {
  const params = new URLSearchParams(location.search);
  const slug = params.get('b');
  // Il nome finisce in un indirizzo: si accetta solo quello di una cartella.
  const data = slug && /^[a-z0-9-]+$/.test(slug)
    ? await fetchJson(`api/${slug}/index.json`) : null;
  // Senza borsa, o con una che non esiste, si torna all'elenco.
  if (!data) return bootHome(params);

  EXCHANGE = data.exchange;
  API = `api/${EXCHANGE.slug}`;
  META = EXCHANGE.meta || {};
  // Senza quotazioni non c'è nulla da disegnare: restano nei CSV, non in elenco.
  CATALOG = (data.products || []).filter((p) => p.n > 0);
  // Le voci ancora nel listino (anche se non quotate, come le olive fuori
  // stagione) e quelle che la borsa ha smesso di pubblicare: dove ogni ritocco
  // a una dicitura apre una voce nuova, le cessate sono la maggioranza.  Di
  // norma si vedono solo le prime; le altre restano a un clic, in coda.
  // 60 giorni: a Verona qualche voce esce una volta al mese.
  if (META.last_date) {
    const cut = new Date(META.last_date);
    cut.setDate(cut.getDate() - 60);
    const iso = cut.toISOString().slice(0, 10);
    CATALOG.forEach((p) => { p.live = (p.listed || p.last) >= iso; });
    CATALOG = CATALOG.filter((p) => p.live).concat(CATALOG.filter((p) => !p.live));
  } else {
    CATALOG.forEach((p) => { p.live = true; });
  }

  // Lo stesso prodotto in due rami (il Carnaroli di Mortara e quello di Pavia): in elenco
  // si distinguono solo dal ramo.
  const rami = new Map();
  const key = (p) => `${p.name}|${p.category}`;
  CATALOG.forEach((p) => rami.set(key(p), (rami.get(key(p)) || new Set()).add(p.group)));
  CATALOG.forEach((p) => {
    p.where = rami.get(key(p)).size > 1 && p.group !== p.category
      ? `${p.group} · ${p.category}` : p.category || p.group;
  });

  document.title = `${EXCHANGE.name} — SPAI`;
  $('#exchange').hidden = false;
  // Gli indici vengono da più borse: niente città, niente CSV unico, niente conteggi.
  const isIndex = EXCHANGE.slug === 'indici';
  $('#crumb-city').hidden = $('#stats').hidden = isIndex;
  if (!isIndex) {
    $('#crumb-place').textContent = EXCHANGE.place;
    $('#crumb-place').href = placeUrl(EXCHANGE.place);
    $('#nav-csv').href = `${REPO}/tree/main/dataset/${EXCHANGE.slug}`;
    // Generato al deploy da pipeline.publish: prezzi e anagrafica in un CSV solo.
    $('#nav-bulk').href = `${API}/all.csv.gz`;
    $('#nav-bulk').hidden = false;
  }
  $('#crumb-section').textContent = EXCHANGE.section;
  if (EXCHANGE.source_url) {
    $('#nav-source').href = EXCHANGE.source_url;
    $('#nav-source').hidden = false;
  }

  $('#stats').innerHTML = statsHtml(META);
  renderAbout();
  fillSelect('#group', CATALOG.map((p) => p.group));
  fillSelect('#unit', CATALOG.map((p) => p.unit));
  renderList();

  ['#q', '#group', '#unit', '#live'].forEach((sel) =>
    $(sel).addEventListener('input', renderList));

  document.querySelectorAll('[data-range]').forEach((b) =>
    b.addEventListener('click', () => {
      range = Number(b.dataset.range);
      document.querySelectorAll('[data-range]').forEach((o) =>
        o.setAttribute('aria-pressed', String(o === b)));
      applyRange();
    }));

  $('#bucket').addEventListener('change', (e) => { bucket = e.target.value; applyRange(); });
  $('#view').addEventListener('change', (e) => { view = e.target.value; applyRange(); });

  $('#csv').addEventListener('click', downloadCsv);
  $('#back').addEventListener('click', showList);

  // Su telefono il riquadro cambia misura anche senza un resize della finestra
  // (rotazione, barra dell'indirizzo che si ritrae, passaggio elenco/scheda).
  const box = $('#chart');
  if (window.ResizeObserver) {
    new ResizeObserver(() => resizeChart()).observe(box);
  } else {
    window.addEventListener('resize', resizeChart);
  }
  window.addEventListener('orientationchange', () => setTimeout(resizeChart, 250));

  const code = params.get('p');
  if (code && CATALOG.some((p) => p.code === code)) select(code);
}

/* ---------- prima pagina ---------- */

async function bootHome(params) {
  const data = await fetchJson('api/index.json');
  const list = (data && data.exchanges) || [];

  // Quando la borsa era una sola i link avevano soltanto ?p=<codice>: finché
  // resta l'unica continuano ad aprire il loro prodotto.
  const code = params.get('p');
  if (code && !params.get('b') && list.length === 1) {
    location.replace(`?b=${list[0].slug}&p=${encodeURIComponent(code)}`);
    return;
  }

  // Verona pubblica due listini, ma la borsa è una: un pallino per città.
  const places = new Map();
  list.forEach((x) => {
    const key = x.place.toLowerCase();
    places.set(key, (places.get(key) || []).concat(x));
  });

  $('#home').hidden = false;
  // Il Nord è troppo fitto per i nomi: sulla mappa ha solo puntini, i nomi
  // stanno nel riquadro ingrandito. Tastiera e lettori di schermo usano quelli.
  const cities = [...places.values()].map(([x]) => x);
  const north = cities.filter(inNorth);
  const pin = (x, box) => `
    <a class="pin ${x.label || ''}" data-place="${escapeHtml(x.place)}" href="${placeUrl(x.place)}" style="${pinPosition(x, box)}"><span>${escapeHtml(x.place)}</span></a>`;
  const dot = (x) => `
    <a class="dot" data-place="${escapeHtml(x.place)}" href="${placeUrl(x.place)}" style="${pinPosition(x, MAP)}" title="${escapeHtml(x.place)}" tabindex="-1" aria-hidden="true"></a>`;
  $('#pins').innerHTML = `<a class="frame" href="#nord" style="${boxStyle(MAP, NORTH)}" aria-label="Vai al riquadro del Nord"></a>`
    + north.map(dot).join('') + cities.filter((x) => !inNorth(x)).map((x) => pin(x, MAP)).join('');
  $('#pins-north').innerHTML = north.map((x) => pin(x, NORTH)).join('');
  $('#nord img').style = boxStyle(NORTH, MAP);

  renderTickers();

  const show = () => showPlace(places);
  $('#home').addEventListener('click', (e) => {
    const pin = e.target.closest('[data-place]');
    // Ctrl, Maiusc e simili aprono un'altra scheda: ci pensa il browser.
    if (!pin || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (pin.href !== location.href) history.pushState(null, '', pin.href);
    show();
    $('#place').focus({ preventScroll: true });
    // Su telefono il pannello sta sotto la mappa, fuori dallo schermo.
    if (matchMedia('(max-width: 820px)').matches) $('#place').scrollIntoView();
  });
  window.addEventListener('popstate', show);
  show();
}

// Gli indici nazionali sopra la presentazione. Se mancano, la pagina resta com'era.
async function renderTickers() {
  const data = await fetchJson('api/indici/index.json').catch(() => null);
  if (!data) return;
  $('#tickers').innerHTML = `
    <h3>I prezzi in Italia</h3>
    ${data.products.map((p) => `
      <a class="ticker" href="?b=indici&p=${p.code}">
        <b>${escapeHtml(p.name)}</b>
        <span class="v">${fmtPrice(p.now[0])} <small>${escapeHtml(p.unit)}</small></span>
        <span class="m">${tickerNote(p)}</span>
      </a>`).join('')}`;
  $('#tickers').hidden = false;
}

function tickerNote(p) {
  if (p.last < p.listed) return `ora non quotata, ultimo valore del ${fmtDate(p.last)}`;
  return [
    p.before && `${percentHtml(p.now[0], p.before[0])} in 7 giorni`,
    p.year != null && `${percentHtml(p.now[0], p.year)} in un anno`,
    `${p.markets.filter((m) => m.live).length} piazze, al ${fmtDate(p.last)}`,
  ].filter(Boolean).join(' · ');
}

function percentHtml(now, before) {
  const d = Math.round(1000 * (now / before - 1)) / 10;
  const text = d === 0 ? '=' : `${d > 0 ? '▲ +' : '▼ −'}${fmtPrice(Math.abs(d))}%`;
  return `<span class="chg">${text}</span>`;
}

const placeUrl = (place) => `./?c=${encodeURIComponent(place.toLowerCase())}`;

// I limiti di italia.svg, in gradi: la proiezione è lineare.
const MAP = { west: 6.2, east: 18.9, north: 47.4, south: 35.2 };
// Il riquadro ingrandito; la proporzione è in style.css (.north).
const NORTH = { west: 7.3, east: 12.5, north: 46, south: 44.15 };
const inNorth = ({ lat, lon }) =>
  lon > NORTH.west && lon < NORTH.east && lat > NORTH.south && lat < NORTH.north;
const pinPosition = ({ lat, lon }, box) =>
  `left:${100 * (lon - box.west) / (box.east - box.west)}%;` +
  `top:${100 * (box.north - lat) / (box.north - box.south)}%`;
// Dove cade `inner` dentro `outer`, in percentuale; vale anche se è più grande.
const boxStyle = (outer, inner) =>
  `${pinPosition({ lat: inner.north, lon: inner.west }, outer)};` +
  `width:${100 * (inner.east - inner.west) / (outer.east - outer.west)}%;` +
  `height:${100 * (inner.north - inner.south) / (outer.north - outer.south)}%`;

// Il pannello accanto alla mappa: la borsa in ?c=, o la presentazione.
function showPlace(places) {
  const group = places.get(new URLSearchParams(location.search).get('c'));
  $('#place').hidden = !group;
  $('#intro').hidden = Boolean(group);
  document.title = group
    ? `${group[0].place} — SPAI` : 'SPAI – Storico dei prezzi agricoli italiani';
  document.querySelectorAll('[data-place]').forEach((pin) => {
    if (group && pin.dataset.place === group[0].place) pin.setAttribute('aria-current', 'true');
    else pin.removeAttribute('aria-current');
  });
  if (!group) return;
  $('#place').innerHTML = `
    <h2>${escapeHtml(group[0].place)}</h2>
    <p class="lead">${escapeHtml(group[0].publisher || '')}</p>
    ${group.map(sectionHtml).join('')}
    <p><a href="./">Che cos'è SPAI</a></p>`;
}

function sectionHtml(x) {
  const m = x.meta || {};
  return `
    <article class="section">
      <h3><a href="?b=${x.slug}">${escapeHtml(x.section)}</a></h3>
      <div class="when">${fmtNum(m.n_products || 0)} voci, dal ${(m.first_date || '—').slice(0, 4)}. Ultimo listino: ${fmtDate(m.last_date)}</div>
      ${x.description ? `<p>${escapeHtml(x.description)}</p>` : ''}
      ${x.license ? `<p class="lic">Licenza dei dati: ${escapeHtml(x.license)}</p>` : ''}
    </article>`;
}

// La scheda della borsa (dataset/<nome>/exchange.json), nel riquadro di destra
// finché non si apre un prodotto.
function renderAbout() {
  const notes = EXCHANGE.notes || [];
  $('#about').innerHTML = `
    <h2>${escapeHtml(EXCHANGE.name)}</h2>
    ${EXCHANGE.publisher ? `<div>${escapeHtml(EXCHANGE.publisher)}</div>` : ''}
    ${EXCHANGE.description ? `<p>${escapeHtml(EXCHANGE.description)}</p>` : ''}
    ${EXCHANGE.license ? `<p>Licenza dei dati: ${escapeHtml(EXCHANGE.license)}</p>` : ''}
    ${notes.length ? `<ul>${notes.map((n) => `<li>${escapeHtml(n)}</li>`).join('')}</ul>` : ''}`;
}

function resizeChart() {
  const el = $('#chart');
  // A larghezza zero il riquadro è nascosto: ridimensionare romperebbe la scala.
  if (!chart || !el.clientWidth) return;
  chart.applyOptions({ width: el.clientWidth, height: el.clientHeight });
  chart.timeScale().fitContent();
}

// Su schermo stretto elenco e scheda sono due viste alternate (vedi style.css).
function showList() {
  document.body.classList.remove('detail-open');
  const url = new URL(location);
  url.searchParams.delete('p');
  history.replaceState(null, '', url);
  window.scrollTo(0, 0);
}

function statsHtml(meta) {
  const rows = [
    ['Prodotti', fmtNum(meta.n_products || 0)],
    ['Quotazioni', fmtNum(meta.n_quoted || 0)],
    ['Rilevazioni', fmtNum(meta.n_observations || 0)],
    ['Dal', meta.first_date || '—'],
    ['Al', meta.last_date || '—'],
    ['Bollettino', meta.last_issue_number != null ? `n. ${meta.last_issue_number}` : '—'],
    ['Aggiornato', (meta.generated_at || '').slice(0, 10) || '—'],
  ];
  return rows
    .map(([k, v]) => `<div class="stat"><div class="v">${v}</div><div class="k">${k}</div></div>`)
    .join('');
}

function fillSelect(sel, values) {
  const el = $(sel);
  [...new Set(values.filter(Boolean))].sort((a, b) => a.localeCompare(b, 'it'))
    .forEach((v) => {
      const o = document.createElement('option');
      o.value = v; o.textContent = v;
      el.appendChild(o);
    });
}

/* ---------- elenco ---------- */

function renderList() {
  const q = $('#q').value.trim().toLowerCase();
  const group = $('#group').value;
  const unit = $('#unit').value;
  const onlyLive = $('#live').checked;

  const rows = CATALOG.filter((p) =>
    (!onlyLive || p.live) &&
    (!group || p.group === group) &&
    (!unit || p.unit === unit) &&
    (!q || p.name.toLowerCase().includes(q) || p.path.toLowerCase().includes(q)));

  $('#count').textContent =
    `${fmtNum(rows.length)} prodotti su ${fmtNum(CATALOG.length)}`;

  $('#list').innerHTML = rows.map((p) => `
    <div class="item" role="option" data-code="${p.code}"
         aria-selected="${current && current.code === p.code}">
      <div class="n">${escapeHtml(p.name)}<span class="badge">${p.unit}</span></div>
      <div class="p">${priceHtml(p)}</div>
      <div class="m">${escapeHtml(p.where)} · quotato il ${fmtDate(p.last)}</div>
    </div>`).join('');

  $('#list').querySelectorAll('.item').forEach((el) =>
    el.addEventListener('click', () => select(el.dataset.code)));
}

const fmtDate = (iso) => iso ? iso.split('-').reverse().join('/') : '—';

// "280 – 285  ▲ +5": l'ultima quotazione e la variazione dalla precedente.
// Se minimo e massimo si muovono diversamente si mostrano tutte e due.
function priceHtml(p) {
  if (!p.now) return '—';
  const [lo, hi] = p.now;
  const price = lo == null || hi == null || lo === hi
    ? fmtPrice(lo ?? hi) : `${fmtPrice(lo)} – ${fmtPrice(hi)}`;
  // Ancora nel listino ma non quotata (le olive fuori stagione): l'ultimo
  // prezzo è vecchio, e lo si dice invece di mostrarne la variazione.
  if (p.listed && p.last < p.listed) return `${price} ${escapeHtml(p.unit)} · ora non quotato`;
  return `${price} ${escapeHtml(p.unit)} ${changeHtml(p.now, p.before)}${p.markets && p.before ? ' in 7 giorni' : ''}`;
}

function changeHtml(now, before) {
  if (!before) return '';
  // Al millesimo, come fmtPrice: 0,1 + 0,2 non deve diventare una variazione.
  const diff = (a, b) => a == null || b == null ? null : Math.round((a - b) * 1000) / 1000;
  const ds = [diff(now[0], before[0]), diff(now[1], before[1])].filter((d) => d != null);
  if (!ds.length) return '';
  const shown = ds.length === 2 && ds[0] !== ds[1] ? ds : [ds[ds.length - 1]];
  const sign = (d) => (d > 0 ? '+' : d < 0 ? '−' : '') + fmtPrice(Math.abs(d));
  const up = shown.some((d) => d > 0), down = shown.some((d) => d < 0);
  const arrow = up && !down ? '▲' : down && !up ? '▼' : shown.every((d) => d === 0) ? '=' : '▲▼';
  const text = shown.every((d) => d === 0) ? arrow : `${arrow} ${shown.map(sign).join(' / ')}`;
  return `<span class="chg">${text}</span>`;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

/* ---------- dettaglio ---------- */

async function select(code) {
  const meta = CATALOG.find((p) => p.code === code);
  if (!meta) return;
  current = meta;

  const url = new URL(location);
  url.searchParams.set('p', code);
  history.replaceState(null, '', url);

  $('#empty').hidden = true;
  $('#detail').hidden = false;
  // Prima di creare il grafico: su telefono <main> è nascosto finché non c'è
  // questa classe, e un riquadro nascosto ha larghezza zero.
  document.body.classList.add('detail-open');
  window.scrollTo(0, 0);
  $('#title').textContent = meta.name;
  $('#crumb').textContent = `${meta.path} · codice ${meta.code} · ${meta.unit}`;
  renderList();

  const res = await fetch(`${API}/series/${code}.json`);
  const data = await res.json();
  currentPoints = data.points;

  ensureChart();
  applyRange();
  renderFacts();
  renderMarkets();
}

function ensureChart() {
  if (chart) return;
  const el = $('#chart');
  const css = getComputedStyle(document.body);
  const text = css.getPropertyValue('--muted').trim();
  const border = css.getPropertyValue('--border').trim();
  const accent = css.getPropertyValue('--accent').trim();
  const band = css.getPropertyValue('--band').trim();

  chart = LightweightCharts.createChart(el, {
    width: el.clientWidth,
    height: el.clientHeight,
    // Stesso carattere della pagina anche su assi ed etichette del grafico.
    layout: { background: { color: 'transparent' }, textColor: text, fontSize: 11, fontFamily: css.fontFamily },
    grid: { vertLines: { color: border }, horzLines: { color: border } },
    rightPriceScale: { borderColor: border },
    timeScale: { borderColor: border, fixLeftEdge: true, fixRightEdge: true },
    crosshair: { mode: LightweightCharts.CrosshairMode.Normal },
    // Il trascinamento verticale col dito resta alla pagina, non al grafico:
    // altrimenti su telefono lo scorrimento si blocca sopra il riquadro.
    handleScroll: { vertTouchDrag: false },
    localization: {
      locale: 'it-IT',
      priceFormatter: fmtPrice,
    },
  });

  // Vista a linea: due sottili per gli estremi e una spessa per la media in
  // mezzo. Le due sottili non hanno etichetta sull'asse dei prezzi, sono il
  // contorno della banda e non valori da leggere uno per uno.
  sHigh = chart.addLineSeries({ color: band, lineWidth: 1, priceLineVisible: false, lastValueVisible: false });
  sLow = chart.addLineSeries({ color: band, lineWidth: 1, priceLineVisible: false, lastValueVisible: false });
  // Il tratteggio sull'ultima quotazione lo disegna setLastPriceLine: deve
  // restare lo stesso valore in tutt'e due le viste, e il price line automatico
  // della libreria segue la serie, che nella vista a rettangoli e' un'altra.
  sMid = chart.addLineSeries({
    color: accent, lineWidth: 2, priceLineVisible: false, lastValueVisible: false,
  });

  // Vista a rettangoli. La serie e' di tipo candlestick perche' e' l'unica che
  // disegna un corpo fra due prezzi, ma non sono candele: la fonte pubblica un
  // minimo e un massimo, non apertura e chiusura, e inventarli sarebbe inventare
  // dati. Apertura e chiusura valgono quindi quanto minimo e massimo -- il corpo
  // copre l'escursione e niente altro -- con gli stoppini spenti e un colore
  // solo, perche' il verde/rosso indicherebbe una direzione che non esiste.
  sBox = chart.addCandlestickSeries({
    upColor: band, downColor: band,
    borderUpColor: accent, borderDownColor: accent,
    wickVisible: false, borderVisible: true,
    priceLineVisible: false, lastValueVisible: false,
  });

  chart.subscribeCrosshairMove((param) => {
    if (!param.time) { updateLegend(null); return; }
    updateLegend(bucketIndex.get(fmtTime(param.time)) || null);
  });
}

// Il tratteggio orizzontale sull'ultima quotazione: dice a colpo d'occhio dove
// sta oggi il prezzo rispetto a tutto lo storico che gli sta a sinistra.
function setLastPriceLine(series, value, color) {
  if (lastPriceOwner && lastPriceLine) lastPriceOwner.removePriceLine(lastPriceLine);
  lastPriceLine = lastPriceOwner = null;
  if (value == null) return;
  lastPriceOwner = series;
  lastPriceLine = series.createPriceLine({
    price: value, color, lineWidth: 1,
    lineStyle: LightweightCharts.LineStyle.Dashed,
    axisLabelVisible: true, title: '',
  });
}

function applyRange() {
  if (!chart || !currentPoints.length) return;
  let pts = currentPoints;
  if (range) {
    const cut = new Date(currentPoints[currentPoints.length - 1][0]);
    cut.setFullYear(cut.getFullYear() - range);
    const iso = cut.toISOString().slice(0, 10);
    pts = currentPoints.filter((p) => p[0] >= iso);
  }
  if (!pts.length) pts = currentPoints;

  currentBuckets = aggregate(pts, bucket);
  bucketIndex = new Map(currentBuckets.map((b) => [b.time, b]));

  const boxed = view === 'box';
  const pad = rightPad(currentBuckets);
  const line = (pick) => currentBuckets.map((b) => ({ time: b.time, value: pick(b) }));

  // La serie inattiva si svuota invece di nascondersi: una serie nascosta pesa
  // comunque sulla scala dei prezzi, e la banda min-max allargherebbe l'asse
  // anche nella vista a rettangoli, dove non si vede.
  sLow.setData(boxed ? [] : line((b) => b.low));
  sHigh.setData(boxed ? [] : line((b) => b.high));
  sMid.setData(boxed ? [] : line((b) => b.mid).concat(pad));
  sBox.setData(boxed
    ? currentBuckets.map((b) => (
        { time: b.time, open: b.low, high: b.high, low: b.low, close: b.high }
      )).concat(pad)
    : []);

  const last = currentBuckets[currentBuckets.length - 1];
  setLastPriceLine(boxed ? sBox : sMid, last ? last.mid : null,
                   getComputedStyle(document.body).getPropertyValue('--accent').trim());

  chart.timeScale().fitContent();
  updateLegend(null);
}

const MESI = ['gen', 'feb', 'mar', 'apr', 'mag', 'giu',
              'lug', 'ago', 'set', 'ott', 'nov', 'dic'];

// La data che rappresenta il periodo, piu' l'etichetta da mostrare in legenda.
// Il periodo e' identificato dal suo primo giorno: e' quello che l'asse dei
// tempi puo' ordinare, mentre "agosto 2026" non lo e'.
function periodOf(iso, mode) {
  if (mode === 'Y') return { time: `${iso.slice(0, 4)}-01-01`, label: iso.slice(0, 4) };
  if (mode === 'M') {
    const [y, m] = iso.split('-');
    return { time: `${y}-${m}-01`, label: `${MESI[Number(m) - 1]} ${y}` };
  }
  // Settimana ISO, cioe' quella che comincia di lunedi'. La borsa rileva quasi
  // sempre di lunedi', ma non sempre, e due bollettini nella stessa settimana
  // devono cadere nello stesso periodo.
  const t = new Date(`${iso}T00:00:00Z`);
  t.setUTCDate(t.getUTCDate() - ((t.getUTCDay() + 6) % 7));
  const monday = t.toISOString().slice(0, 10);
  return { time: monday, label: `sett. del ${monday}` };
}

// Da rilevazioni a periodi. Minimo e massimo sono gli estremi toccati nel
// periodo; la linea e' la media delle rilevazioni, non il centro della banda:
// un mese con tre settimane a 200 e una a 300 vale 225, non 250.
// Il valore di una rilevazione: il centro fra minimo e massimo, o la mediana delle piazze
// che gli indici portano come quarto valore.
const midOf = (lo, hi, median) => median ?? ((lo != null && hi != null) ? (lo + hi) / 2 : (lo ?? hi));

function aggregate(pts, mode) {
  if (!mode) {
    return pts.map(([d, lo, hi, median]) => (
      { time: d, label: d, low: lo ?? hi, high: hi ?? lo, mid: midOf(lo, hi, median), n: 1 }
    ));
  }

  const acc = new Map();
  for (const [d, lo, hi, median] of pts) {
    const { time, label } = periodOf(d, mode);
    let b = acc.get(time);
    if (!b) { b = { time, label, low: Infinity, high: -Infinity, sum: 0, n: 0 }; acc.set(time, b); }
    b.low = Math.min(b.low, lo ?? hi);
    b.high = Math.max(b.high, hi ?? lo);
    b.sum += midOf(lo, hi, median);
    b.n += 1;
  }
  return [...acc.values()]
    .map(({ time, label, low, high, sum, n }) => ({ time, label, low, high, mid: sum / n, n }))
    .sort((a, b) => a.time < b.time ? -1 : 1);
}

// Un po' d'aria fra l'ultima quotazione e l'asse dei prezzi: appiccicata al
// bordo, l'ultima quotazione e' proprio quella che si legge peggio.
//
// Lo spazio si ottiene con punti whitespace -- date senza valore -- e non con
// `rightOffset`, che con `fixRightEdge: true` viene azzerato dalla libreria
// (maxRightOffset vale 0 quando il bordo destro e' fissato).  Cosi' il grafico
// resta ancorato come prima e in piu' l'asse dei tempi mostra le settimane
// entranti, dove il prossimo bollettino andra' a cadere.
//
// La quantita' e' in proporzione ai punti, non fissa: `fitContent` distribuisce
// la larghezza sul numero di barre, quindi il 4% dei punti da' sempre lo stesso
// margine in pixel, che si guardino dieci anni o un anno.
function rightPad(items) {
  if (!items.length) return [];
  const day = 86400000;
  const at = (iso) => new Date(`${iso}T00:00:00Z`).getTime();
  const last = at(items[items.length - 1].time);
  // Passo fra due periodi: di norma sette giorni, ma la borsa salta settimane e
  // raggruppando per mese o per anno il passo e' tutt'altro.
  const step = items.length > 1 ? Math.max(day, last - at(items[items.length - 2].time)) : 7 * day;
  const n = Math.max(1, Math.round(items.length * 0.04));
  return Array.from({ length: n }, (_, i) => (
    { time: new Date(last + (i + 1) * step).toISOString().slice(0, 10) }
  ));
}

// Con le date in formato 'YYYY-MM-DD' la libreria restituisce un BusinessDay
// ({year, month, day}), non la stringa che le abbiamo passato.
function fmtTime(t) {
  if (t && typeof t === 'object') {
    return `${t.year}-${String(t.month).padStart(2, '0')}-${String(t.day).padStart(2, '0')}`;
  }
  return String(t);
}

function updateLegend(hover) {
  if (!current) return;
  const b = hover || currentBuckets[currentBuckets.length - 1];
  if (!b) return;
  const span = (b.low != null && b.high != null && b.low !== b.high)
    ? `${fmtPrice(b.low)} – ${fmtPrice(b.high)}`
    : fmtPrice(b.high ?? b.low);
  const quante = b.n > 1 ? ` <i>(${b.n} rilevazioni)</i>` : '';
  const coda = hover ? '' : (bucket ? ' <i>(ultimo periodo)</i>' : ' <i>(ultima rilevazione)</i>');
  const value = current.markets
    ? `<b>${fmtPrice(b.mid)}</b> ${current.unit}, piazze ${span}` : `<b>${span}</b> ${current.unit}`;
  $('#legend').innerHTML = `${b.label} &nbsp; ${value}${quante}${coda}`;
}

function renderFacts() {
  const vals = currentPoints
    .map(([, lo, hi, median]) => midOf(lo, hi, median))
    .filter((v) => v != null)
    .sort((a, b) => a - b);
  const median = vals.length ? vals[Math.floor(vals.length / 2)] : null;

  $('#facts').innerHTML = [
    ['Quotazioni', fmtNum(current.n)],
    ['Periodo', `${current.first} → ${current.last}`],
    ['Minimo storico', `${fmtPrice(vals[0])} ${current.unit}`],
    ['Mediana', `${fmtPrice(median)} ${current.unit}`],
    ['Massimo storico', `${fmtPrice(vals[vals.length - 1])} ${current.unit}`],
  ].map(([k, v]) => `<div><span>${k}</span>${v}</div>`).join('');

  // Lo stacco dalla mediana segnala quasi sempre un errore di scala della fonte
  // (es. le olive d.o.p. pubblicate a ~100x fra ottobre e dicembre 2022).
  const odd = median ? vals.filter((v) => v > median * 10 || v < median / 10).length : 0;
  const note = $('#note');
  note.hidden = odd === 0;
  if (odd) {
    note.textContent =
      `${odd} quotazioni si scostano di oltre 10 volte dalla mediana storica. ` +
      `Sono quasi certamente errori di scala nel listino pubblicato dalla Camera ` +
      `di Commercio: i dati sono ripubblicati come sono, senza correzioni.`;
  }
}

// Solo per gli indici: da quali prezzi viene il valore, e quanto ogni piazza se ne scosta.
function renderMarkets() {
  const box = $('#markets');
  box.hidden = !current.markets;
  if (!current.markets) return;
  const index = current.now[0];
  const gap = (m) => {
    if (!m.live) return 'fuori dal calcolo: prezzo vecchio';
    const d = Math.round(100 * (midOf(...m.price) - index)) / 100;
    return d === 0 ? '=' : `${d > 0 ? '+' : '−'}${fmtPrice(Math.abs(d))}`;
  };
  const span = ([lo, hi]) => lo === hi ? fmtPrice(lo) : `${fmtPrice(lo)} – ${fmtPrice(hi)}`;
  box.innerHTML = `
    <table>
      <caption>Le piazze dell'indice, dalla più cara</caption>
      <thead><tr><th>Piazza</th><th>${escapeHtml(current.unit)}</th><th>Listino del</th><th>Sull'indice</th></tr></thead>
      <tbody>${current.markets.map((m) => `
        <tr><td><a href="?b=${m.exchange}&p=${m.code}">${escapeHtml(m.name)}</a></td>
          <td>${span(m.price)}</td><td>${fmtDate(m.date)}</td><td>${gap(m)}</td></tr>`).join('')}
      </tbody>
    </table>
    <p>${escapeHtml(EXCHANGE.publisher)}.</p>
    <ul>${EXCHANGE.notes.map((n) => `<li>${escapeHtml(n)}</li>`).join('')}</ul>
    <p>Licenza dei dati: ${escapeHtml(EXCHANGE.license)}.</p>`;
}

function downloadCsv() {
  const isIndex = Boolean(current.markets);
  const rows = [['date', 'low', 'high', ...(isIndex ? ['index'] : []), 'unit']]
    .concat(currentPoints.map(([d, lo, hi, median]) =>
      [d, lo ?? '', hi ?? '', ...(isIndex ? [median] : []), current.unit]));
  const blob = new Blob([rows.map((r) => r.join(',')).join('\n')],
                        { type: 'text/csv;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `${EXCHANGE.slug}-${current.code}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

boot();
