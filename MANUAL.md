# Manuale operativo

Come mettere in funzione l'aggiornamento automatico e il sito, e cosa fare
quando qualcosa non torna.

---

## 1. Attivazione su GitHub (una volta sola)

### 1.0 In che ordine

**Prima il push, poi le impostazioni.** Su un repository vuoto meta' interfaccia
non e' disponibile: `Settings` → `Pages` spesso non mostra nemmeno il selettore
della sorgente finche' non esiste un branch, e la scheda `Actions` mostra il
catalogo dei template invece dei workflow — non sceglierne nessuno, i due
workflow sono gia' in `.github/workflows/` e GitHub li trova da solo al push.

```bash
# 1. un repository vuoto (senza README, licenza o .gitignore generati da
#    GitHub: sono gia' nel progetto e costringerebbero a un merge)
gh repo create spai --public

# 2. il codice
git clone https://github.com/a1oysio/spai.git && cd spai
git remote set-url origin git@github.com:<utente>/spai.git
git push -u origin main     # il branch DEVE chiamarsi main: i workflow lo citano

# 3. le impostazioni: paragrafi 1.1 - 1.4
# 4. rilancia il workflow fallito: paragrafo 1.5
```

Il primo push fa partire `pages.yml` da solo — al primo commit `site/`,
`dataset/` e `pipeline/` sono tutti percorsi nuovi — e quel primo tentativo
**fallisce**, perche' Pages non e' ancora configurato. E' atteso: si rilancia a
mano dopo il paragrafo 1.1.

**Con un fork** i passi 1 e 2 non servono: il codice c'e' gia'. Serve invece un
passo in piu': GitHub disattiva le Actions sui fork, e i workflow pianificati
restano fermi finche' non le riattivi dalla scheda `Actions` del fork
("I understand my workflows, go ahead and enable them"). Poi i paragrafi
1.1 - 1.4, e lancia `pages.yml` a mano: senza un push non parte da solo.

Link diretti, per non cercarli nei menu:

| Impostazione | Indirizzo |
|---|---|
| Permessi | `/settings/actions` |
| Pages | `/settings/pages` |
| Secret | `/settings/secrets/actions` |
| Etichetta | `/labels` |

Il **cron** comincia a contare solo quando il workflow e' sul branch di default:
prima, per GitHub, non esiste. La prima esecuzione automatica sara' quindi il
giorno seguente.

### 1.1 Abilita GitHub Pages

`Settings` → `Pages` → **Source: GitHub Actions**.

Non scegliere "Deploy from a branch": i JSON del sito non sono versionati, li
genera il workflow a ogni deploy. Versionare sia i CSV sia i JSON significherebbe
committare due volte gli stessi dati.

### 1.2 Dai al workflow il permesso di committare

`Settings` → `Actions` → `General` → `Workflow permissions` →
**Read and write permissions**.

### 1.3 Crea l'etichetta per le segnalazioni

Non serve farlo a mano: l'etichetta `pipeline` la crea il workflow stesso,
appena prima di aprire la issue di un guasto. Senza, il passo che apre la issue
fallirebbe a sua volta e il guasto resterebbe muto.

### 1.4 Token per tenere vivo il cron — consigliato

GitHub **disattiva i workflow schedulati dopo 60 giorni** senza attività nel
repository, e i commit fatti con il token predefinito non sempre contano come
attività. Un repository che aggiorna solo dati rischia quindi di spegnersi da
solo dopo due mesi.

Rimedio: un token personale a scadenza lunga.

1. `Settings` → `Developer settings` → `Personal access tokens` →
   `Fine-grained tokens` → `Generate new token`
2. Repository: solo questo. Permessi: **Contents: Read and write**
3. Copia il token
4. Nel repository: `Settings` → `Secrets and variables` → `Actions` →
   `New repository secret`, nome **`DATA_PAT`**

Il workflow lo usa se c'è e ricade sul token predefinito se manca:

```yaml
token: ${{ secrets.DATA_PAT || secrets.GITHUB_TOKEN }}
```

Il token ha un secondo effetto utile: un push fatto con `GITHUB_TOKEN` non
innesca altri workflow, quindi senza `DATA_PAT` il sito si aggiorna tramite il
trigger `workflow_run` invece che direttamente sul push.

### 1.5 Prima esecuzione

`Actions` → `Aggiorna i dati` → `Run workflow`.

Verifica poi che `Pubblica il sito` sia partito e che
`https://spai.markets/` risponda (in un fork senza dominio proprio:
`https://<utente>.github.io/spai/`).

Se il dataset e' gia' aggiornato, questa prima esecuzione trovera' **zero
bollettini nuovi** e non committera' nulla: e' il comportamento corretto, non un
guasto. Per vedere l'automazione lavorare davvero occorre attendere il
bollettino successivo; nel frattempo il log del passo di sondaggio mostra quali
numeri ha provato.

---

## 2. Cosa succede da solo

```
ogni giorno alle 06:37 e alle 19:37 UTC
        │
        ├─ pipeline.update    ┬─ riscarica gli ultimi 8 bollettini già acquisiti
        │                     │  e adotta i valori che la fonte ha corretto
        │                     └─ sonda i numeri successivi all'ultimo noto,
        │                        scarica quelli che esistono, li unisce ai CSV
        │
        ├─ pipeline.validate  ┬─ errori → NIENTE commit, apre una issue
        │                     └─ solo avvisi → prosegue
        │
        ├─ git commit         solo se dataset/ è cambiato davvero
        │
        └─ Pubblica il sito   rigenera i JSON dai CSV e fa il deploy su Pages
```

Il sondaggio si ferma dopo **6 numeri consecutivi mancanti**: la borsa salta
qualche numero (bollettini mensili, settimane di chiusura), quindi il primo 404
non significa "non c'è altro".

Non tutti i bollettini con una data sono listini. Quelli intitolati "RILEVAZIONE
N. x DEL 15 …" o "… DEL 30 …" sono le **medie quindicinali**: finiscono in
`dataset/verona/averages/`, mai in `prices/`, perché il 15 e il 30 possono
essere giorni di mercato e la media prenderebbe il posto della quotazione vera.

Una quindicina di richieste al giorno, una al secondo, con uno `User-Agent` che
rimanda al repository.

### Perché tutti i giorni

La borsa pubblica due o tre bollettini a settimana, in giorni non fissi. Sondare
ogni giorno rende l'orario irrilevante: se un giorno il cron di GitHub slitta o
salta — succede, il cron di Actions è "best effort" — l'indomani si recupera da
solo. L'operazione è idempotente: se non c'è niente di nuovo non committa nulla.

### Perché ricontrollare i bollettini già presi

La borsa a volte pubblica l'XML **prima** del bollettino PDF ufficiale, e quella
prima versione può avere dati incompleti o sbagliati. Nei giorni seguenti l'XML
viene riallineato al PDF **senza cambiare numero**: leggendo solo i numeri nuovi
la prima versione resterebbe nei CSV per sempre.

Da qui la finestra di ricontrollo: a ogni esecuzione gli ultimi 8 numeri già
acquisiti vengono riscaricati e riconfrontati riga per riga. Otto numeri sono
circa tre settimane — la borsa ne pubblica due o tre a settimana — cioè molto più
del ritardo con cui il PDF segue l'XML. Costa otto richieste al giorno.

Quando un valore cambia:

- il CSV prende quello nuovo, perché è quello che la fonte considera valido oggi;
- il vecchio finisce in `dataset/verona/revisions.csv` con data, codice,
  bollettino e istante del rilevamento;
- il messaggio di commit lo dice: `(77 rettifiche della fonte)`;
- `pipeline.validate` lo segnala come avviso, non come errore: non è un guasto
  nostro.

Chi tiene una copia locale delle ultime settimane deve saperlo: **una riga già
pubblicata può cambiare**. È la ragione per cui il registro esiste.

---

## 3. Operazioni manuali

Con il virtualenv attivo (`source .venv/bin/activate`).

### Aggiornare adesso, senza aspettare il cron

Da GitHub: `Actions` → `Aggiorna i dati` → `Run workflow`.

In locale:

```bash
python -m pipeline.update
python -m pipeline.validate
git add dataset && git commit -m "dati: aggiornamento manuale"
```

### Vedere cosa arriverebbe, senza scrivere niente

```bash
python -m pipeline.update --dry-run
```

### Ricontrollare più indietro degli 8 numeri di default

Se il sospetto è che una correzione della fonte sia sfuggita — per esempio dopo
giorni di cron fermo:

```bash
python -m pipeline.update --recheck 40      # circa tre mesi
python -m pipeline.update --recheck 0       # solo i numeri nuovi, nessun ricontrollo
```

Da GitHub è il campo `recheck` di `Run workflow`. Un ricontrollo molto ampio
costa una richiesta al secondo per numero: `--recheck 400` sono sette minuti.

### Ripartire da un bollettino preciso

Se il sondaggio si è fermato troppo presto, per esempio perché la borsa ha
saltato più di sei numeri di fila:

```bash
python -m pipeline.update --from 1450
```

Da GitHub lo stesso parametro è il campo `from` di `Run workflow`.

### Conservare gli XML scaricati

Di norma i file grezzi vengono buttati dopo il parsing: pesano una cinquantina di
MB e non sono versionati. Per tenerne un archivio locale:

```bash
python -m pipeline.update --staging data/verona
```

### Ricostruire tutto dall'archivio XML

Serve dopo aver toccato il parser o le regole sulle unità di misura: rilegge
tutti i bollettini e riscrive i CSV da zero.

```bash
python -m pipeline.rebuild          # da data/verona
python -m pipeline.validate
```

Richiede l'archivio completo. Se non ce l'hai, ricostruiscilo — ci vuole una
mezz'ora, una richiesta al secondo:

```bash
python -m pipeline.update --from 1 --staging data/verona
```

L'operazione è deterministica: due esecuzioni sugli stessi file danno CSV
identici byte per byte. E `rebuild` e `update` producono lo stesso risultato,
perché scrivono entrambi attraverso `pipeline/csvstore.py`.

### Rigenerare i JSON del sito

```bash
python -m pipeline.publish
```

Normalmente non serve: lo fa il workflow a ogni deploy. Utile per provare il sito
in locale:

```bash
python -m pipeline.publish
cd site && python -m http.server 8000
```

### datapackage.json non allineato

`pipeline.validate` controlla che `dataset/<borsa>/datapackage.json` descriva i
file che ci sono davvero. La pipeline lo riscrive a ogni aggiornamento; se un
CSV è stato toccato a mano:

```bash
python -m pipeline.validate --fix-datapackage
```

Una colonna nuova va descritta in `csvstore.FIELDS`, altrimenti la validazione
fallisce.

---

## 4. Il sito

`https://spai.markets/` — catalogo con ricerca, filtri per
comparto e unità, grafico per prodotto con banda minimo-massimo, statistiche,
download della singola serie in CSV.

È **statico**: HTML, CSS e JavaScript, senza alcun server. GitHub Pages non
esegue codice. I dati arrivano da `site/api/`, generato dai CSV al momento del
deploy:

| File | Contenuto |
|------|-----------|
| `site/api/index.json` | elenco delle borse, per la prima pagina |
| `site/api/<borsa>/index.json` | scheda della borsa e catalogo completo, ~150 KB |
| `site/api/<borsa>/series/<code>.json` | una serie, scaricata solo quando si apre |

La prima pagina è una mappa con un pallino per città; `?c=<città>` ne apre il
pannello, con le sezioni che la borsa pubblica (a Verona i prodotti agricoli e i
petroliferi). `?b=<borsa>` apre il catalogo di una sezione,
`?b=<borsa>&p=<codice>` un prodotto. Una borsa è una cartella di `dataset/` con
dentro `products.csv`: `pipeline.publish` le pubblica tutte. Quello che il sito
dice di ciascuna — nome, città, ente, fonte, descrizione, avvertenze — sta in
`dataset/<borsa>/exchange.json`, scritto a mano; `meta.json` invece lo rigenera
la pipeline e non va toccato.

Le cartelle con lo stesso `place` stanno sotto un pallino solo e si distinguono
per `section`; `lat` e `lon` dicono dove posarlo. `site/italia.svg` viene da
Natural Earth (pubblico dominio) in proiezione lineare: se si ridisegna con altri
limiti va aggiornata anche la costante `MAP` di `app.js`.

Il Nord è troppo fitto per scriverci i nomi: le città dentro i limiti di `NORTH`
(`app.js`) hanno sulla mappa solo un puntino, e nome e pallino nel riquadro
ingrandito, che è la stessa `italia.svg` spostata. Se cambiano quei limiti va
aggiornata la proporzione di `.north` in `style.css`.

Scaricare i 4 MB dell'intero dataset per disegnare un grafico sarebbe
inaccettabile: da qui la divisione.

`app.js` e `style.css` arrivano al browser con l'hash del loro contenuto
nell'indirizzo (`app.js?v=8ed9ab3a`). Pages serve gli asset con `max-age=600`, e
senza quell'hash dopo un deploy il browser può tenersi per dieci minuti il
JavaScript vecchio accanto all'HTML nuovo: i controlli si vedono ma non
rispondono. Lo stamp lo mette `pages.yml` sul runner, subito prima dell'upload,
quindi nel repository i riferimenti restano puliti. Se un giorno un asset viene
rinominato e il passo non trova più niente da marchiare, il deploy fallisce
invece di pubblicare pagine che si romperanno al deploy successivo.

I JSON sotto `api/` non sono marchiati: lì la cache di dieci minuti significa
soltanto vedere i prezzi di ieri per dieci minuti in più, e si risolve da sé.

Sul grafico si sceglie il **raggruppamento** — ogni rilevazione, per settimana,
per mese, per anno — e la **forma**: linea con banda, oppure rettangoli
minimo-massimo. Raggruppando, il minimo e il massimo sono gli estremi toccati nel
periodo e la linea è la media delle rilevazioni, non il centro della banda: un
mese con tre settimane a 200 e una a 300 vale 225, non 250.

I rettangoli non sono candele, benché la libreria li disegni con una serie
`candlestick`. La fonte pubblica un minimo e un massimo di rilevazione, non
apertura e chiusura: costruire un OHLC vero significherebbe inventare due valori
su quattro. Apertura e chiusura valgono quindi quanto minimo e massimo, così il
corpo copre esattamente l'escursione, senza stoppini e con un colore solo — il
verde/rosso indicherebbe una direzione che la fonte non pubblica.

---

## 5. Quando qualcosa non va

### Il workflow ha aperto una issue

Le fonti fallite non sono state toccate: i loro CSV restano quelli dell'ultima
esecuzione riuscita. Le altre possono essere state aggiornate normalmente: il
log dice quali passi sono falliti. Riproduci in locale:

```bash
python -m pipeline.update --dry-run
python -m pipeline.validate
```

### La validazione fallisce

Il gate distingue due cose:

| | Significato | Effetto |
|---|---|---|
| **Errore** | La nostra pipeline si è rotta | Blocca la pubblicazione |
| **Avviso** | La fonte ha pubblicato qualcosa di strano | Si segnala e si prosegue |

Sono errori: CSV malformato, data illeggibile, codice assente dal catalogo,
coppia (data, codice) duplicata, unità sconosciuta, prezzo negativo o nullo,
numero di righe che diminuisce.

Sono avvisi: minimo maggiore del massimo, valori oltre dieci volte la mediana
storica, prodotti mai quotati, rettifiche fatte dalla fonte.

Un'**unità sconosciuta** è quasi sempre una categoria nuova con una dicitura mai
vista: aggiungi il pattern in `exchanges/verona/units.py`, poi `rebuild`.

Un **calo del numero di righe** significa che il parser ha smesso di riconoscere
qualcosa. Non forzare il commit: capisci prima cosa è cambiato nella fonte.

### Un prezzo già pubblicato è cambiato

Guarda `dataset/verona/revisions.csv`: se la riga c'è, è la borsa che ha
riallineato l'XML al bollettino PDF, e il valore nuovo è quello buono. Se la riga
**non** c'è ed è cambiata lo stesso, allora è la pipeline ad aver fatto qualcosa
di imprevisto, e va indagata.

### Il cron ha smesso di partire

Quasi certamente i 60 giorni di inattività (§ 1.4). In `Actions` il workflow
appare disabilitato, con un pulsante per riattivarlo. Configura `DATA_PAT`
perché non succeda più.

### Il sito non si aggiorna

Controlla che `Pubblica il sito` sia partito. È innescato dal push su `dataset/`
e, in assenza di `DATA_PAT`, dal trigger `workflow_run` al termine di
`Aggiorna i dati`. Si può sempre lanciare a mano da `Actions`.

---

## 6. Rapporto con agx-scraper

Il parser di Verona è condiviso con [agx-scraper](https://github.com/a1oysio/agx-scraper),
uno strumento locale per ispezionare i dati e sperimentare nuove borse.

Quattro file sono **copie identiche**, e un `diff` basta a vedere se hanno preso
strade diverse:

```
exchanges/verona/parser.py
exchanges/verona/processors.py
exchanges/verona/units.py
exchanges/verona/fetcher.py     ← tranne lo User-Agent, che indica questo repo
```

Due file differiscono per costruzione:

- `exchanges/__init__.py` — qui contiene solo i dataclass `PriceRecord` e
  `FileMetadata`, senza la classe base degli adapter né il registro, che servono
  soltanto all'app Flask;
- `exchanges/verona/__init__.py` — qui è vuoto, là contiene l'adapter.

**Questo repository è quello autorevole** per il parser di Verona. Le correzioni
si fanno qui e semmai si riportano in agx-scraper, non il contrario.

---

## 7. Aggiungere un'altra borsa

Le fonti sono fatte diversamente, quindi ognuna ha la sua strada fino ai
CSV; da lì in poi (validazione, pubblicazione, sito) è tutto comune.

| | Verona | Bologna | Foggia | Petroliferi di Verona |
|---|---|---|---|---|
| Fonte | XML, un indirizzo per numero | PDF, elencati in una pagina | PDF, elencati in una pagina | XML, numeri presi dall'indice della pagina |
| Codice in `exchanges/` | `verona/` | `bologna/` | `foggia/` | `verona/energia.py` |
| Aggiornamento | `python -m pipeline.update` | `… --exchange bologna` | `… --exchange foggia` | `… --exchange verona-energia` |
| Ricostruzione | `python -m pipeline.rebuild` | `… --exchange bologna` | `… --exchange foggia` | `… --exchange verona-energia` |
| Logica | `pipeline/update.py`, `rebuild.py` | `pipeline/bologna.py` | `pipeline/bologna.py` (via `pipeline/foggia.py`) | `pipeline/energia.py` |
| Archivio locale | `data/verona/*.xml` | `data/bologna/<anno>/*.pdf` | `data/foggia/<anno>/*.pdf` | `data/verona-energia/*.xml` |

`pipeline.validate` e `pipeline.publish` lavorano su tutte le cartelle di
`dataset/`. Il workflow aggiorna prima Verona, poi Bologna, Foggia e i
petroliferi; se uno di questi fallisce Verona viene pubblicata lo stesso e il
guasto apre comunque la issue.

I petroliferi hanno uno schema dei prezzi diverso (netto, con accisa, IVA, al
consumo invece di minimo e massimo): `pipeline.validate` riconosce i due schemi
dall'intestazione, e `pipeline.publish` trasforma ogni prezzo in una voce del
sito con minimo = massimo (`energia.for_site`). La numerazione è condivisa con la
borsa merci: lo stesso numero su `borsa-merci/` è una media quindicinale, per
questo l'archivio è in una cartella a parte. Per ricostruirlo:

```bash
python -m exchanges.verona.energia --dest data/verona-energia   # ~260 file, ~5 minuti
python -m pipeline.rebuild --exchange verona-energia
```

### Bologna: quando il listino cambia impaginazione

I PDF si leggono con `pdftotext` (pacchetto `poppler-utils`), usando la posizione
delle parole sulla pagina. La parte che non cambia — trovare la testata "min max
min max", incolonnare i prezzi — è in `exchanges/bologna/table.py`. Quello che
cambia da un'epoca all'altra — come si riconosce un titolo, dove finisce la
tabella — è in `exchanges/bologna/layouts/`, un file per epoca:

| File | Vale da | Formato |
|---|---|---|
| `a3.py` | 2004 | un foglio, tre tabelle affiancate |
| `a4.py` | 9 giugno 2016 | più pagine, una tabella per pagina |

Se un giorno la lettura si rompe o comincia a produrre voci strane, **non si
modifica un lettore esistente**: si aggiunge un file con una sottoclasse di
quello più vicino, la si registra in `layouts/__init__.py` con la data da cui
vale, e gli anni prima restano letti esattamente come prima. Poi:

```bash
python -m exchanges.bologna.fetcher --dest data/bologna   # archivio PDF, ~1 ora
python -m pipeline.rebuild --exchange bologna
git diff --stat dataset/bologna       # deve cambiare solo quello che ci si aspetta
```

Quando la borsa riscrive un nome senza cambiare prodotto né prezzo, la vecchia
dicitura si collega alla nuova in `exchanges/bologna/aliases.py` e si rifà il
`rebuild`. Che cosa si unisce e che cosa no: `dataset/bologna/README.md`.

### Foggia

Foggia passa per la stessa strada di Bologna (`pipeline/bologna.py`, con
`Source`): cambiano solo l'elenco (`exchanges/foggia/fetcher.py`) e la lettura
del PDF (`exchanges/foggia/parser.py`). Il listino è un foglio Excel: i nomi
vanno a capo dentro la cella e si riattaccano ai prezzi per vicinanza; il
docstring del parser spiega le regole. Se compare una voce strana, il primo
sospetto è un sottotitolo nuovo da aggiungere a `_SUB` nel parser.

```bash
python -m exchanges.foggia.fetcher --dest data/foggia     # ~250 PDF, ~25 minuti
python -m pipeline.rebuild --exchange foggia
```

Il listino dei prodotti olivicoli (dall'ottobre 2024) è un secondo dataset,
`dataset/foggia-olivicoli/`, con lo stesso parser e un'altra cartella della
fonte (`exchanges/foggia/olivicoli.py`):

```bash
python -m exchanges.foggia.olivicoli --dest data/foggia-olivicoli   # ~100 PDF
python -m pipeline.rebuild --exchange foggia-olivicoli
```

### Torino

Anche Torino passa per `pipeline/bologna.py`, via `pipeline/torino.py`. I link ai
listini si leggono da un'unica pagina; il testo dei PDF si legge per coordinate.
Le diciture diverse dello stesso prodotto si uniscono in
`exchanges/torino/aliases.py`; le date sbagliate nella fonte in `_MISDATED` del
parser.

```bash
python -m exchanges.torino.fetcher --dest data/torino     # ~770 PDF, ~30 minuti
python -m pipeline.rebuild --exchange torino
python -m tests.test_torino
```

### CUN del grano duro

Passa anche questa per `pipeline/bologna.py`, via `pipeline/cun.py`. La pagina della
CUN mostra solo l'ultimo listino, e l'archivio è riservato agli utenti registrati: il
fetcher, lanciato da solo, ricostruisce lo storico dalle copie della Camera di
commercio di Bologna. Se l'aggiornamento salta una settimana la recupera la colonna
"precedente" del listino dopo; se ne salta di più, si rifà il giro qui sotto.

```bash
python -m exchanges.cun.fetcher --dest data/cun-grano-duro     # ~35 PDF, ~2 minuti
python -m pipeline.rebuild --exchange cun-grano-duro
python -m tests.test_cun
```

### Treviso

Il portale di Treviso è parente di quello di Verona: XML numerati, con codici prodotto
stabili. Li legge il parser di Verona, e i CSV li scrive `pipeline/energia.py` (con
`Source`, via `pipeline/treviso.py`). I numeri si prendono dalle pagine dell'archivio,
perché lo stesso contatore numera anche i petroliferi.

L'unità di misura c'è solo nei PDF. La regola è in `unit_of`
(`exchanges/treviso/__init__.py`): se compare una voce `unknown`, si apre il PDF dello
stesso numero (`…/download/report/pdf/<numero>`), si legge la colonna "Unita' di misura"
e si aggiunge il caso.

```bash
python -m exchanges.treviso --dest data/treviso     # ~900 file, ~35 minuti
python -m pipeline.rebuild --exchange treviso
python -m tests.test_treviso
```

### Mantova

Stessa strada di Treviso (`pipeline/mantova.py`), con pagine HTML al posto degli XML: un
listino ha un numero e una pagina per categoria, che `exchanges/mantova/` riunisce in un
file solo. Il numero in vigore si legge dalla home: quelli dopo non vanno scaricati,
perché possono già rispondere con prezzi non definitivi.

Il server regge **una richiesta alla volta**: con venti insieme si blocca per tutti.

Dai server di GitHub il sito **non accetta connessioni**: l'aggiornamento automatico lascia
un avviso e passa oltre, e i listini nuovi, uno a settimana, si caricano da un computer in
Italia:

```bash
git pull --rebase
python -m pipeline.update --exchange mantova
python -m pipeline.validate
git add dataset/mantova && git commit -m "dati: Mantova" && git push
```

I codici sono della fonte, che qualche volta li riusa per un prodotto diverso: quelli
divisi sono in `_SPLIT`. Se `validate` segnala un salto, si confrontano le diciture prima
e dopo; se è cambiato il prodotto si aggiunge il codice, con la data.

```bash
python -m exchanges.mantova --dest data/mantova     # ~1300 listini, diverse ore, riprendibile
python -m pipeline.rebuild --exchange mantova
python -m tests.test_mantova
```

### Milano

Milano passa per `pipeline/bologna.py`, via `pipeline/milano.py`. L'elenco dei listini
è l'interfaccia pubblica di WordPress del sito; il parser è una sottoclasse di `Layout`
di Bologna. Le diciture diverse dello stesso prodotto si uniscono in
`exchanges/milano/aliases.py`. Il sito limita chi fa molte richieste: se risponde 503 si
aspettano un paio d'ore e si rilancia, riparte da dove era arrivato.

```bash
python -m exchanges.milano.fetcher --dest data/milano     # ~150 PDF, ~15 minuti
python -m pipeline.rebuild --exchange milano
python -m tests.test_milano
```

### Roma

Roma passa per `pipeline/bologna.py`, via `pipeline/roma.py`. Tre cose da sapere:

- **Certificato.** Il server non manda il certificato intermedio e `requests` da solo
  rifiuta la connessione. Il fetcher lo scarica dall'indirizzo scritto nel certificato del
  sito e lo accetta solo se `openssl` lo riconduce alle radici di sistema. Un errore di
  certificato si risolve lì, mai con `verify=False`.
  Se il certificato è scaduto non c'è niente da risolvere: il workflow lascia un avviso, salta
  Roma e riprende da solo al rinnovo.
- **Unità.** La fonte dichiara solo la base (tonnellata, prima 100 kg). Quelle delle
  altre voci sono in `unit_of`, in `exchanges/roma/aliases.py`: se cambia un titolo si
  controllano.
- **File sbagliati.** Una scansione o la copia di un altro listino si aggiunge a
  `FROM_NEXT`, in `exchanges/roma/parser.py`: i prezzi si prendono dalla colonna
  "precedente" del numero dopo.

```bash
python -m exchanges.roma.fetcher --dest data/roma     # ~1300 PDF, un'ora circa, riprendibile
python -m pipeline.rebuild --exchange roma
python -m tests.test_roma
```

### Bari

Bari passa per `pipeline/bologna.py`, via `pipeline/bari.py`. Quattro listini a settimana,
uno per commissione, con una pagina per anno e per listino:
`https://www.ba.camcom.it/info/listino-<listino>-<anno>`. Le diciture sono riportate alla
stessa forma in `exchanges/bari/aliases.py`; una varietà nuova di ortofrutta va aggiunta a
`GROUPS`, nello stesso file, o resta senza gruppo.

```bash
python -m exchanges.bari.fetcher --dest data/bari     # ~1300 PDF, un'ora e mezza, riprendibile
python -m pipeline.rebuild --exchange bari
python -m tests.test_bari
```

### Perugia

Perugia passa per `pipeline/bologna.py`, via `pipeline/perugia.py`. **Online restano solo due
anni di listini**: i PDF scaricati in `data/perugia` vanno tenuti. Un titolo di gruppo nuovo
ferma la lettura: si aggiunge a `TITLES`, in `exchanges/perugia/aliases.py`, con il suo livello.

```bash
python -m exchanges.perugia.fetcher --dest data/perugia     # ~90 PDF, due minuti
python -m pipeline.rebuild --exchange perugia
python -m tests.test_perugia
```

### Marche

Passano per `pipeline/bologna.py`, via `pipeline/marche.py`. Una pagina sola elenca tutti i
listini dal 2019. Una voce che comincia con parole nuove ferma la lettura: si aggiunge a `GROUPS`,
in `exchanges/marche/aliases.py`. Lì `to_quintale` decide se un prezzo senza unità è al quintale
o a tonnellata: se olive, uve o trifoglio passano i 150 € al quintale, la soglia va rivista.

```bash
python -m exchanges.marche.fetcher --dest data/marche     # ~370 PDF, riprendibile
python -m pipeline.rebuild --exchange marche
python -m tests.test_marche
```

### Pescara

Passa per `pipeline/bologna.py`, via `pipeline/pescara.py`. L'aggiornamento legge la pagina
dell'anno in corso e, a gennaio, anche quella dell'anno prima. Un titolo di gruppo nuovo ferma la
lettura: si aggiunge a `TITLES`, in `exchanges/pescara/aliases.py`. Le diciture unite sono in
`_REWRITES`, i nomi tagliati dalla fonte in `_CUT`; le date sbagliate nell'elenco del sito stanno in
`_TYPOS`, in `exchanges/pescara/fetcher.py`.

```bash
python -m exchanges.pescara.fetcher --dest data/pescara     # ~340 PDF, riprendibile
python -m pipeline.rebuild --exchange pescara
python -m tests.test_pescara
```

### Bolzano

Passa per `pipeline/bologna.py`, via `pipeline/bolzano.py`. Il listino è mensile: vale la data
dell'ultimo giorno del mese. Un'unità nuova ferma la lettura: si aggiunge a `_UNITS`, in
`exchanges/bolzano/parser.py`. Se un PDF ha i prezzi disegnati invece che scritti (marzo e maggio
2026) l'aggiornamento lo salta con un avviso, e quel mese resta vuoto finché l'IRE non lo ripubblica.

```bash
python -m exchanges.bolzano.fetcher --dest data/bolzano     # ~23 PDF da 3,5 MB
python -m pipeline.rebuild --exchange bolzano
python -m tests.test_bolzano
```

### Catanzaro (olio di oliva della Calabria)

Passa per `pipeline/bologna.py`, via `pipeline/catanzaro.py`. L'aggiornamento legge le pagine degli
ultimi due anni. Le voci sono sette, in `_NAMES`, in `exchanges/catanzaro/parser.py`: se cambiano la
lettura si ferma. Dal luglio 2026 i prezzi escono solo come immagini fra le notizie del sito; se la
Camera carica i PDF, come ha fatto più volte a blocchi, entrano da soli.

```bash
python -m exchanges.catanzaro.fetcher --dest data/catanzaro     # ~90 PDF
python -m pipeline.rebuild --exchange catanzaro
python -m tests.test_catanzaro
```

### Padova

Passa per `pipeline/bologna.py`, via `pipeline/padova.py`. L'indice viene dall'API JSON del sito
(Plone), una sezione per listino, in `LISTS`. Un'intestazione di gruppo nuova ferma la lettura: si
aggiunge a `HEADINGS`, in `exchanges/padova/parser.py`, e una riga di note a `_TEXT`. Un PDF
illeggibile dei vini va in `_WRONG`, in `exchanges/padova/fetcher.py`: i suoi prezzi si prendono dal
listino dopo.

```bash
python -m exchanges.padova.fetcher --dest data/padova     # ~855 PDF, riprendibile
python -m pipeline.rebuild --exchange padova
python -m tests.test_padova
```

### Pavia, Cuneo, Parma, Piacenza e Reggio Emilia

Passano per `pipeline/bologna.py`, via `pipeline/<borsa>.py`. I listini sono CSV di un
portale comune a più Camere di Commercio: indice, download e parser stanno in
`exchanges/portale/`, in `exchanges/<borsa>/` ci sono le categorie, l'inizio
del percorso di ognuna (`ROOTS`) e le diciture unite (`aliases.py`). Una categoria nuova va aggiunta a mano
a `CATEGORIES`: il numero è nell'indirizzo della pagina (`?category=…`).

Ogni aggiornamento scarica solo i listini mai visti: quelli con una data nuova, o con un
numero oltre l'ultimo se escono in ritardo. Gli ultimi 30 si ricontrollano **una volta a
settimana**, un giorno per borsa da lunedì (Pavia) a venerdì (Reggio Emilia), nell'esecuzione
di giorno (`recheck_day`): una rettifica della fonte arriva quindi con qualche giorno di
ritardo. `--recheck 30` lo forza.

Le cinque borse stanno su **un solo server**, che dal 31 dicembre 2026 dopo una trentina di
connessioni ravvicinate smette di rispondere per qualche minuto. Per questo il fetcher usa
una connessione sola, lascia 10 secondi fra una richiesta e l'altra (`PAUSE`) e, se la
connessione cade, aspetta e riprende dallo stesso listino.

```bash
python -m exchanges.pavia.fetcher --dest data/pavia     # ~3100 CSV, 9-10 ore, riprendibile
python -m pipeline.rebuild --exchange pavia
python -m exchanges.cuneo.fetcher --dest data/cuneo     # ~6400 CSV, circa 20 ore, riprendibile
python -m pipeline.rebuild --exchange cuneo
python -m exchanges.parma.fetcher --dest data/parma     # ~1100 CSV, oltre 3 ore
python -m pipeline.rebuild --exchange parma
python -m exchanges.piacenza.fetcher --dest data/piacenza     # ~400 CSV, oltre un'ora
python -m pipeline.rebuild --exchange piacenza
python -m exchanges.reggio_emilia.fetcher --dest data/reggio-emilia     # ~430 CSV, oltre un'ora
python -m pipeline.rebuild --exchange reggio-emilia
python -m tests.test_portale
```

### Un'altra borsa ancora

Perché un'altra borsa arrivi fino ai CSV serve:

1. il nuovo modulo in `exchanges/<nome>/`, che restituisca `PriceRecord` con
   `category_path` e `units` **corretti** — mai un'unità fissa: a Verona oltre
   metà delle rilevazioni non è in euro/tonnellata;
2. un modulo `pipeline/<nome>.py` con il suo aggiornamento e la sua
   ricostruzione, sul modello di `pipeline/bologna.py`, e la voce in
   `--exchange` di `pipeline/update.py` e `pipeline/rebuild.py`;
3. un passo nel workflow `update-data.yml`;
4. scrivere `dataset/<nome>/exchange.json` sul modello di quello di Verona: il
   sito e `pipeline.publish` sono già multi-borsa, il pallino compare da solo
   sulla mappa. Se il nome finisce su un pallino vicino, `"label": "above"`, `"below"` o
   `"left"` lo sposta sopra, sotto o a sinistra; `"up"` e `"down"`, anche insieme a `"left"`,
   di mezza riga. Vale per la mappa e per il riquadro del Nord: va guardato anche a
   larghezza di telefono, dove i nomi sono più vicini. Servono `place`, `lat`, `lon` e `section`: li controlla
   `python -m tests.test_publish`.
