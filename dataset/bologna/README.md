# Borsa Merci di Bologna — dataset

Prezzi settimanali all'ingrosso rilevati il giovedì alla Borsa Merci di Bologna,
letti dai listini PDF pubblicati da [AGER](https://www.agerborsamerci.it/listino-borsa/settimanale-ager/),
che gestisce la borsa per conto della Camera di Commercio. Dal gennaio 2004.

**Condizioni d'uso.** I listini della borsa sono pubblici e di libera
consultazione; questa cartella li riporta in CSV. Chiunque può usare questi
dati, citando come fonte la Borsa Merci di Bologna (Camera di Commercio di
Bologna, AGER). Il riferimento ufficiale resta il listino pubblicato dalla
Camera di Commercio di Bologna. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Verona](../verona/README.md): stesse colonne, stesso
significato del campo vuoto.

| File | Contenuto |
|------|-----------|
| `products.csv` | Una voce di listino per riga; per Bologna è anche il registro dei codici |
| `prices/<anno>.csv` | Le quotazioni di quell'anno: `date`, `code`, `low`, `high` |
| `revisions.csv` | Valori che la fonte ha corretto dopo la prima acquisizione (compare alla prima rettifica) |
| `meta.json` | Data di generazione, ultimo listino, conteggi |
| `exchange.json` | Scheda della borsa, scritta a mano |

Non c'è `averages/`: delle medie mensili che la borsa pubblica non si acquisisce nulla.

## Che cos'è una voce

I listini di Bologna non hanno codici prodotto. Una voce è identificata da
**dove sta** (`category_path`) e da **come è scritta** (`name`), alla lettera:

```
FRANCO PARTENZA > FRUMENTO TENERO di produzione nazionale 2026
n° 1 - speciali di forza - prot. 13,5% min, p.s. 80 kg/hl min, c.e. 1%
```

Quando la borsa cambia l'annata nel titolo o una caratteristica nel nome
(proteine, peso specifico, resa), quella è **un'altra voce**, con un altro codice.
Per questo molte serie durano un anno; `first_date` e `last_date` in
`products.csv` dicono quale.

Le **semplici riscritture** invece sono unite, sotto l'ultima dicitura usata: nel
giugno 2016 il listino ha cambiato formato e tutti i nomi, e `Crusca e Cruschello`
è diventata `crusca e cruschello`. L'elenco completo, vecchia dicitura → nuova, è
in [`exchanges/bologna/aliases.py`](../../exchanges/bologna/aliases.py). Ci entra
solo un cambio confermato dal prezzo: il primo listino con il nome nuovo riporta,
per la settimana prima, il prezzo che aveva il vecchio. Se in quel momento la voce
non era quotata la conferma manca, e le due serie restano separate.

Gli avvisi `(prezzo nominale)` e `(1a quotazione)`, che la borsa aggiunge al nome
per qualche settimana, sono tolti: per sapere quando c'erano serve il PDF.

Il `code` è un numero progressivo assegnato alla prima comparsa della voce. Non
viene dalla fonte e non ha significato, ma è stabile: `pipeline.rebuild` rilegge
`products.csv` e riusa i codici già assegnati.

Dal testo vengono tolti anche i richiami di nota — `(1)`, `(*)` — e i due punti
finali. Nei listini fino al 2016 alcuni nomi sono troncati dal bordo della
colonna (`… c.e.1% max; p`): restano troncati, com'erano stampati.

## Cose da sapere

- **Unità.** Tutti i prezzi sono in euro per tonnellata, come dichiara la riga
  "Prezzi in €/t" di ogni tabella.
- **Resa.** Dal 9 giugno 2016 il primo livello di `category_path` è `FRANCO
  PARTENZA` o `FRANCO ARRIVO`. Prima il listino dichiarava "resa franco arrivo o
  partenza" per tutto il foglio e la distinzione stava nelle note: il percorso
  comincia direttamente dal titolo. Una voce unita porta il percorso attuale su
  **tutta** la serie, anche per gli anni in cui il listino diceva altro: nel luglio
  2020 frumenti esteri, granoturco e molti cereali minori sono passati da `FRANCO
  PARTENZA` a `FRANCO ARRIVO`, e i risi il contrario, senza che il prezzo cambiasse.
- **Minimo maggiore del massimo.** Per alcune voci le due colonne sono due
  qualità o due provenienze (lo dicono le note del listino), non una forbice.
- **Non quotato.** `n.q.`, il trattino e lo `0,00` con cui il listino riempie le
  celle vuote diventano un campo vuoto. Una voce elencata senza nessuna cella
  non produce righe.
- **Settimane recuperate.** Dei listini del 22 gennaio 2004, 28 maggio 2009, 18
  dicembre 2014 e 22 ottobre 2015 il PDF non è più scaricabile: i loro prezzi
  vengono dalle colonne "settimana precedente" del listino successivo.
- **Grano duro.** Quello convenzionale la borsa l'ha quotato fino al 26 marzo 2026: da
  allora il prezzo lo formula la Commissione Unica Nazionale, in
  [`dataset/cun-grano-duro/`](../cun-grano-duro/README.md). Resta il biologico.
- **Cosa manca.** Il 2003 e le settimane fra il 27 novembre e l'11 dicembre 2014.

## Come si controlla la lettura

Ogni listino riporta, accanto ai prezzi della settimana, quelli della precedente.
Confrontando ogni listino con quello prima si verifica che le colonne siano state
lette giuste: su circa 166 mila confronti le differenze sono qualche decina, e
sono correzioni che la borsa ha fatto da una settimana all'altra.
