# Granaria di Milano — dataset

Prezzi settimanali all'ingrosso rilevati il martedì sulla piazza di Milano, letti dai
listini PDF dell'[Associazione Granaria di Milano](https://www.granariamilano.it/). Dal
19 dicembre 2023.

**Condizioni d'uso.** I dati sono di proprietà dell'Associazione Granaria di Milano, che
è la fonte prima e va sempre citata. **È vietato rivenderli.** Non sono sotto la CC BY
4.0 del resto del repository, né sotto un'altra licenza aperta; le condizioni
dell'Associazione sono nell'ultima pagina di ogni listino. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Cose da sapere

- **Voci.** Una voce è la coppia (comparto, nome). I numeri delle note tra parentesi,
  che cambiano ogni anno, sono tolti; restano le lettere dell'origine: (A) Italia, (B)
  Unione Europea, (C) resto del mondo. Le sole riscritture della stessa dicitura sono
  unite (`exchanges/milano/aliases.py`).
- **Unità.** €/t, imballaggio e I.V.A. esclusi, franco Milano salvo diversa indicazione
  nel nome o nel comparto.
- **Risoni.** La resa ("r 55-58") cambia a ogni raccolto e non è nel nome: la serie
  continua, ma la qualità di riferimento si sposta un po' da un'annata all'altra. L'elenco
  delle varietà invece fa parte del nome: quando cambia nasce una voce nuova.
- **Grano duro.** Milano ha continuato a quotarlo anche dopo la partenza della
  [CUN](../cun-grano-duro/README.md). Quello del Centro dal 7 luglio 2026 è dichiarato
  franco partenza, ed è una voce nuova.
- **Prodotti convenzionali.** Il comparto ripete alcuni prodotti elencati altrove (soia,
  oli, farine) con un altro prezzo: sono voci distinte.
- **Celle tolte.** In una decina di casi il foglio della borsa scrive nella cella la
  variazione al posto del prezzo ("453 – 6"): il 6 diventa un campo vuoto.
- **Numero del listino.** Non c'è: `last_issue_number` in `meta.json` è la settimana
  dell'anno.
- **Settimane assenti.** 13 agosto e 24 dicembre 2024, 12 e 19 agosto 2025, 6 gennaio
  2026: il listino dopo riporta come precedente quello prima di queste date. Il 19
  dicembre 2023 e il 30 dicembre 2024 vengono dalla colonna "precedente" del listino dopo.

## Come si controlla la lettura

Ogni listino ripete i prezzi della settimana prima: su circa 26 mila confronti le
differenze sono 12. Nove sono risoni del 20 agosto 2024, che la settimana dopo l'Associazione
riporta come non quotati; le altre sono valori corretti o illeggibili nella fonte.
