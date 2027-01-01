# SPAI – Storico dei prezzi agricoli italiani

[![Aggiorna i dati](https://github.com/a1oysio/spai/actions/workflows/update-data.yml/badge.svg)](https://github.com/a1oysio/spai/actions/workflows/update-data.yml)
[![Pubblica il sito](https://github.com/a1oysio/spai/actions/workflows/pages.yml/badge.svg)](https://github.com/a1oysio/spai/actions/workflows/pages.yml)
[![Codice: MIT](https://img.shields.io/badge/codice-MIT-blue.svg)](LICENSE)
[![Dati: CC BY 4.0](https://img.shields.io/badge/dati-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)

Serie storiche dei prezzi all'ingrosso dei prodotti agricoli rilevati dalle
borse merci italiane, in formato aperto (CSV) e aggiornate automaticamente ogni
giorno.

Fino al dicembre 2026 il progetto si chiamava Datini. Il sito e l'interfaccia
JSON sono ora su `spai.markets`: gli indirizzi sotto `a1oysio.github.io/spai/`
vengono reindirizzati, quelli sotto `a1oysio.github.io/datini/` no. I percorsi
sotto `api/` sono gli stessi.

**[Consulta i grafici](https://spai.markets/)** ·
**[Scarica i dati](dataset/)** ·
**[Avvertenze](DISCLAIMER.md)**

## Perché

Le Camere di Commercio pubblicano i listini delle borse merci, ma come bollettini
settimanali separati (XML o PDF) senza uno storico consultabile: per ricostruire
l'andamento di un prezzo su più anni bisogna aprire centinaia di file. Questo
progetto li scarica, li converte in CSV con uno schema stabile e documentato, e
li mantiene aggiornati.

## Copertura

| Borsa | Fonte | Dal | Comparti | Documentazione |
|---|---|---|---|---|
| Borsa Merci di Verona | Camera di Commercio di Verona, bollettini XML | 2016 | cereali, sfarinati, mangimi, semi oleosi, foraggi, vini e uve, ortofrutta, avicunicoli, suini, lattiero-caseari | [`dataset/verona/`](dataset/verona/README.md) |
| Borsa Merci di Bologna | AGER per la Camera di Commercio di Bologna, listini PDF | 2004 | frumenti, granoturco, cereali minori, farine, semi oleosi, risi, foraggi, sementi | [`dataset/bologna/`](dataset/bologna/README.md) |
| Borsa Merci di Foggia | Camera di Commercio di Foggia, listini PDF | 2021 | grano duro, grano tenero, cereali minori e legumi, granoturco, foraggi, semole e farine, cruscami, paste | [`dataset/foggia/`](dataset/foggia/README.md) |
| Prodotti olivicoli di Foggia | Camera di Commercio di Foggia, listini PDF | 2024 | olio extravergine, vergine e lampante, DOP e IGP, olive da olio e da mensa | [`dataset/foggia-olivicoli/`](dataset/foggia-olivicoli/README.md) |
| Borsa Merci di Torino | Camera di commercio di Torino, listini PDF | 2011 | frumenti, farine, mais, semi oleosi, risi, legumi, sementi, foraggi, anticrittogamici, fertilizzanti | [`dataset/torino/`](dataset/torino/README.md) |
| CUN Grano duro | Commissione Unica Nazionale, listini PDF | 2026 | grano duro per zona (Nord, Centro, Sud, Isole) e qualità | [`dataset/cun-grano-duro/`](dataset/cun-grano-duro/README.md) |
| Borsa Merci di Treviso | Camera di Commercio di Treviso - Belluno, listini XML | 2018 | cereali, farine, mangimi, vini (Prosecco), uve, pollame vivo e macellato | [`dataset/treviso/`](dataset/treviso/README.md) |
| Granaria di Milano | Associazione Granaria di Milano, listini PDF | 2023 | frumenti, sfarinati, mais, biologico, semi oleosi, oli vegetali e d'oliva, farine di estrazione, foraggi, risoni e risi | [`dataset/milano/`](dataset/milano/README.md) |
| Borse Merci di Pavia | Camera di Commercio di Cremona - Mantova - Pavia, listini CSV | 2008 | risoni e risi (Mortara), cereali, foraggi, bestiame e cipolle (Voghera), vini (Broni), uve, pioppi | [`dataset/pavia/`](dataset/pavia/README.md) |
| Borsa Merci di Mantova | Camera di Commercio di Cremona - Mantova - Pavia, pagine HTML | 2001 | cereali, foraggi, bovini, Grana Padano, Parmigiano Reggiano e burro, risoni, pioppi, uve; fino al 2014-2018 carni suine e suini | [`dataset/mantova/`](dataset/mantova/README.md) |
| Borsa Merci di Roma | Agro Camera per la Camera di Commercio di Roma, listini PDF | 1999 | frumenti, sfarinati, cereali minori, foraggi, sementi, patate, legumi, oli d'oliva e di semi, vini del Lazio, pesce conservato, salumi, formaggi, fertilizzanti, biologico; uova fino al 2016 circa | [`dataset/roma/`](dataset/roma/README.md) |
| Prezzi all'ingrosso di Cuneo | Camera di commercio di Cuneo, listini CSV | 2010 | bovini piemontesi e altre razze, ovini, carcasse, cereali e foraggi, frutta, nocciole, ortaggi, vini e uve, formaggi, avicoli, miele | [`dataset/cuneo/`](dataset/cuneo/README.md) |
| Borsa Merci di Parma | Camera di commercio dell'Emilia, listini CSV | 2023 | Parmigiano Reggiano, prosciutto di Parma e salumi, derivati del pomodoro, cereali e farine, foraggi, zangolato, siero, uve | [`dataset/parma/`](dataset/parma/README.md) |
| Borsa Merci di Piacenza | Camera di commercio dell'Emilia, listini CSV | 2024 | cereali e cascami, Grana Padano, burro, foraggi, bestiame, aglio e cipolle, farine, pioppi, vini e uve dei Colli Piacentini | [`dataset/piacenza/`](dataset/piacenza/README.md) |
| Borsa Merci di Reggio Emilia | Camera di commercio dell'Emilia, listini CSV | 2024 | Parmigiano Reggiano e zangolato, bovini, foraggi, cereali, riso, farine e cruscami, Lambrusco e mosti, latte | [`dataset/reggio-emilia/`](dataset/reggio-emilia/README.md) |
| Borsa Merci di Bari | Camera di Commercio di Bari, listini PDF | 2020 | grano duro e tenero, cereali minori, farine, semole e cruscami, risi, legumi, biologico, oli d'oliva, di sansa e di semi, olive, vini, uve e mosti, mandorle, ortofrutta | [`dataset/bari/`](dataset/bari/README.md) |
| Borsa Merci di Perugia | Camera di commercio dell'Umbria, listini PDF | 2025 | frumento tenero, farine e semole, cruscami, cereali minori, tartufi e zafferano, biologico, legumi, oli d'oliva e di semi, vini, bovini da allevamento e da macello, ovini, equini, avicoli, fieno e paglia | [`dataset/perugia/`](dataset/perugia/README.md) |
| Prezzi agricoli delle Marche | AGER Borsa Merci, listini PDF | 2019 | frumento duro e tenero, orzo, sorgo, granoturco, cruscami, farine di soia, favino, ceci, piselli, sementi, olive, uve, fieno e paglia | [`dataset/marche/`](dataset/marche/README.md) |
| Borsa Merci di Pescara | Camera di commercio Chieti Pescara, listini PDF | 2017 | cereali, farine, semole e paste, foraggi, legumi, sementi, oli d'oliva e di semi, olive, vini e uve d'Abruzzo, bovini, ovini | [`dataset/pescara/`](dataset/pescara/README.md) |
| Prezzi all'ingrosso di Bolzano | IRE, Camera di commercio di Bolzano, listini PDF mensili | 2025 | mele per varietà e calibro, mele biologiche, vini DOC dell'Alto Adige, birra, latte e formaggi, bestiame da macello, sementi, fertilizzanti, fitofarmaci, legna e cippato | [`dataset/bolzano/`](dataset/bolzano/README.md) |
| Olio di oliva della Calabria | Camera di commercio di Catanzaro, Crotone e Vibo Valentia, listini PDF | 2023 | olio extravergine, biologico, Calabria IGP, vergine, lampante, sansa greggia; fermo al giugno 2026 | [`dataset/catanzaro/`](dataset/catanzaro/README.md) |
| Prodotti petroliferi di Verona | Camera di Commercio di Verona, rilevazioni quindicinali XML | 2016 | gasolio da riscaldamento, autotrazione e agricolo, olio combustibile, GPL | [`dataset/verona-energia/`](dataset/verona-energia/README.md) |

I conteggi aggiornati (prodotti, rilevazioni, ultimo bollettino) sono in
`dataset/<borsa>/meta.json`, rigenerato a ogni aggiornamento.

## Gli indici SPAI

Un prezzo nazionale per prodotto, calcolato dalle piazze che lo quotano: per ora
**soia** (`SPAI-SOIA`, dal 2009) e **mais** (`SPAI-MAIS`, dal 2004), in euro per
tonnellata. Si aggiornano ogni giorno in cui almeno una piazza pubblica il listino.

Il metodo: di ogni piazza si prende l'ultimo prezzo (a metà fra minimo e massimo),
se non ha più di 28 giorni; con almeno tre piazze l'indice è la mediana. Quando le
borse smettono di quotare, come d'estate per la soia, l'indice si ferma. I panieri,
solo merce nazionale e convenzionale, e il calcolo sono in
[`pipeline/indices.py`](pipeline/indices.py).

È un'elaborazione di SPAI, non una quotazione ufficiale: vedi
[DISCLAIMER.md](DISCLAIMER.md#gli-indici-spai).

## I dati

```
dataset/<borsa>/
├── products.csv        catalogo dei prodotti, con unità di misura e categoria
├── prices/<anno>.csv   quotazioni (minimo e massimo; per i petroliferi netto,
│                       con accisa, IVA e al consumo), un file per anno
├── averages/<anno>.csv medie quindicinali della borsa, tenute a parte (solo Verona)
├── revisions.csv       valori corretti dalla fonte dopo la prima pubblicazione
├── meta.json           ultimo bollettino, conteggi, data di generazione
├── datapackage.json    descrittore Frictionless: file, colonne, tipi, licenza
└── exchange.json       scheda della borsa: nome, città, sezione, ente, fonte, avvertenze
```

`datapackage.json` segue lo standard [Frictionless Data
Package](https://datapackage.org/): con `frictionless`, R (`frictionless`) o
altri strumenti compatibili una borsa si carica con tipi e valori mancanti già
dichiarati. Lo rigenera la pipeline a ogni aggiornamento.

Prima di usarli:

- **Un campo prezzo vuoto non è uno zero.** Il prodotto non è stato quotato in
  quella rilevazione. La riga è presente comunque: anche l'assenza di
  quotazione è un'informazione.
- **Le unità di misura sono diverse.** A Verona l'unità non è un campo della
  fonte: è ricavata dal testo delle categorie (`CEREALI (prezzo base per
  Tonnellata)`). Oltre metà delle rilevazioni non è in euro/tonnellata: non
  sommare né confrontare prodotti con unità diverse.
- **Le ultime settimane possono cambiare.** Le borse a volte correggono un
  bollettino già pubblicato senza cambiarne il numero. La pipeline ricontrolla
  ogni giorno i bollettini recenti, adotta la versione corretta e registra il
  valore precedente in `revisions.csv`.

I dati non vengono corretti dal progetto: dove la fonte contiene un errore, il
valore resta quello pubblicato e viene segnalato. Dettagli in
[DISCLAIMER.md](DISCLAIMER.md).

### Esempio

```python
import pandas as pd
from pathlib import Path

base = Path("dataset/verona")
prezzi = pd.concat(pd.read_csv(f) for f in sorted((base / "prices").glob("*.csv")))
prodotti = pd.read_csv(base / "products.csv")
df = prezzi.merge(prodotti[["code", "name", "unit"]], on="code")
```

### Tutto in un file

Per ogni borsa il sito pubblica un unico CSV compresso, con prezzi e anagrafica
già uniti (`date, code, name, category_path, unit, low, high`; per i
petroliferi i quattro prezzi al posto di `low, high`):

```python
df = pd.read_csv("https://spai.markets/api/verona/all.csv.gz")
```

`verona`, `bologna`, `foggia`, `foggia-olivicoli`, `torino`, `cun-grano-duro`, `treviso`, `milano`, `pavia`, `cuneo`, `mantova`, `roma`, `parma`, `piacenza`, `reggio-emilia`, `bari`, `perugia`, `marche`, `pescara`, `bolzano`, `catanzaro`, `verona-energia`. Si rigenera a ogni aggiornamento.

### Interfaccia JSON

Il sito non ha un backend: legge file JSON statici, che chiunque può usare.
L'indirizzo base è `https://spai.markets/api/`.

| Percorso | Contenuto |
|---|---|
| `index.json` | Le borse: `{"exchanges": [{slug, name, place, section, lat, lon, publisher, license, meta, …}]}` |
| `<borsa>/index.json` | La scheda della borsa e il catalogo: `{"exchange": …, "products": [{code, name, path, group, category, unit, n, first, last}]}` |
| `<borsa>/series/<code>.json` | Una serie: `{"code", "name", "unit", "points": [[data, minimo, massimo], …]}`, solo le rilevazioni quotate |
| `<borsa>/all.csv.gz` | La borsa intera in CSV, vedi sopra |
| `indici/index.json` | Gli indici SPAI, con le piazze di ciascuno e il loro ultimo prezzo |
| `indici/series/<ticker>.json` | Un indice: `"points": [[data, piazza più bassa, piazza più alta, mediana], …]` |

Per i petroliferi ogni prodotto diventa tre serie, `<code>-netto`,
`<code>-accisa` e `<code>-consumo`, con minimo uguale al massimo. Questi nomi e
queste forme sono stabili: un cambiamento incompatibile verrà annunciato nel
README prima di essere pubblicato.

## Architettura

```
exchanges/   scaricamento e lettura delle fonti (XML di Verona e Treviso, PDF di Bologna, Foggia, Torino, Milano, Roma, Bari, Perugia, Marche, Pescara, Bolzano, Catanzaro e CUN, CSV di Pavia, Cuneo, Parma, Piacenza e Reggio Emilia, HTML di Mantova)
pipeline/    update, rebuild, validate, publish
dataset/     i CSV: la sorgente di verità
site/        sito statico; site/api/ è generato al deploy e non è versionato
```

Non c'è un database: i CSV sono la sorgente e ogni comando li legge e li
riscrive direttamente. Le scritture sono deterministiche, quindi due esecuzioni
sugli stessi dati producono CSV identici byte per byte (in `meta.json` cambia
solo `generated_at`).

Dipendenze minime: `requests` per lo scaricamento e `pdftotext`
(`poppler-utils`) per i listini PDF. Parsing, validazione e
pubblicazione usano solo la libreria standard.

## Aggiornamento automatico

Un workflow GitHub Actions gira due volte al giorno: cerca i bollettini nuovi, ricontrolla
quelli recenti, valida il dataset e committa solo se qualcosa è cambiato. Se il
controllo di qualità trova un errore non pubblica nulla e apre una issue. Un
secondo workflow rigenera e pubblica il sito su GitHub Pages. I test dei parser
(`tests/`, su bollettini veri in `tests/fixtures/`) girano a ogni modifica del
codice.

## Uso in locale

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python -m pipeline.update --dry-run    # mostra cosa arriverebbe di nuovo
python -m pipeline.validate            # controllo di qualità
python -m tests.test_parsers           # i parser rileggono bollettini noti
python -m pipeline.publish             # genera i JSON del sito
cd site && python -m http.server 8000  # sito su http://localhost:8000
```

Il [manuale operativo](MANUAL.md) descrive tutte le operazioni: attivazione su un
fork, ricostruzione dall'archivio, gestione dei guasti, aggiunta di una nuova
borsa.

## Contribuire

Segnalazioni e proposte sono benvenute: vedi [CONTRIBUTING.md](CONTRIBUTING.md).

## Licenze

Codice: [MIT](LICENSE). Dati di Verona (borsa merci e prodotti petroliferi):
[CC BY 4.0](LICENSE-DATA), fonte Camera di Commercio di Verona. I dati di Bologna vengono
dai listini pubblici e di libera consultazione della borsa: chiunque può usarli
citando la fonte, vedi [`dataset/bologna/README.md`](dataset/bologna/README.md). Lo
stesso vale per i listini pubblici della Camera di Commercio di Foggia, vedi
[`dataset/foggia/README.md`](dataset/foggia/README.md), per quelli della Borsa Merci di
Roma, vedi [`dataset/roma/README.md`](dataset/roma/README.md), e di quelle di Cremona - Mantova -
Pavia, di Cuneo, dell'Emilia, dell'Umbria, dell'AGER per le Marche e dell'IRE di Bolzano, che non dichiarano una licenza, vedi
[`dataset/pavia/README.md`](dataset/pavia/README.md),
[`dataset/mantova/README.md`](dataset/mantova/README.md),
[`dataset/cuneo/README.md`](dataset/cuneo/README.md),
[`dataset/parma/README.md`](dataset/parma/README.md),
[`dataset/piacenza/README.md`](dataset/piacenza/README.md),
[`dataset/reggio-emilia/README.md`](dataset/reggio-emilia/README.md),
[`dataset/perugia/README.md`](dataset/perugia/README.md),
[`dataset/marche/README.md`](dataset/marche/README.md) e
[`dataset/bolzano/README.md`](dataset/bolzano/README.md). Bari e Pescara chiedono
un'autorizzazione per la riproduzione, vedi
[`dataset/bari/README.md`](dataset/bari/README.md) e
[`dataset/pescara/README.md`](dataset/pescara/README.md). I dati di Torino, Treviso e Catanzaro
hanno una licenza più restrittiva, CC BY-NC-ND 3.0 IT: vedi
[`dataset/torino/README.md`](dataset/torino/README.md),
[`dataset/treviso/README.md`](dataset/treviso/README.md) e
[`dataset/catanzaro/README.md`](dataset/catanzaro/README.md). I dati di Milano sono di
proprietà dell'Associazione Granaria di Milano: si citano e **non si rivendono**, vedi
[`dataset/milano/README.md`](dataset/milano/README.md). I prezzi della
CUN del grano duro sono pubblici: si usano citando la fonte, vedi
[`dataset/cun-grano-duro/README.md`](dataset/cun-grano-duro/README.md).

Questa è una ricostruzione non ufficiale: per usi contrattuali, fiscali o legali
fa fede esclusivamente il listino pubblicato dalla Camera di Commercio.
