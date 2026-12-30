# Prezzi agricoli delle Marche — dataset

Prezzi all'ingrosso dei prodotti agricoli delle Marche, letti dalle
[rilevazioni settimanali](https://www.agerborsamerci.it/listino-borsa/rilevazione-prezzi-regione-marche/)
in PDF dell'AGER, l'associazione che gestisce la Borsa Merci di Bologna. Dal 6 marzo 2019, con i
prezzi del 27 febbraio riportati dal primo listino.

**Condizioni d'uso.** I listini sono pubblici; sul sito non abbiamo trovato una licenza
dichiarata. Si usano citando la fonte, l'AGER. Non sono sotto la CC BY 4.0 del resto del
repository. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Frumento duro e tenero, orzo, sorgo, granoturco, crusca e farinaccio, farine di soia, favino,
ceci, piselli, sementi da foraggio, olive, uve, fieno e paglia. Sono prezzi indicativi, franco
camion partenza magazzino venditore, IVA esclusa.

Di 71 voci, 5 non hanno mai avuto un prezzo: tre frumenti duri, le lenticchie e la voce unica
«Uve» del 2019.

## Unità

La base è la tonnellata (`EUR/t`). Sementi, olive e uve sono in `EUR/100kg`. Per olive, uve e
trifoglio il listino non scrive l'unità, e in alcuni anni passa alla tonnellata senza dirlo
(olive a 50-90 nel 2021 e a 550-700 nel 2022): i prezzi da 150 in su sono divisi per dieci.
È una nostra deduzione dai valori.

## Cose da sapere

- **Non è una borsa merci.** I dati vengono dalla «Rilevazione dei prezzi indicativi materie prime
  agricole, produzione Regione Marche», fatta da un gruppo di lavoro di soci dell'AGER, che ha
  sede a Bologna. Valgono per la regione: sulla mappa il punto è al centro delle Marche.
- **Un prezzo solo.** Quando il listino stampa solo il massimo o solo il minimo, come per la
  farina di soia convenzionale, i due valori qui sono uguali.
- **Favino.** Dal luglio 2020 il minimo è del favino nero e il massimo del bianco: non è una forbice.
- **Serie spezzate.** I frumenti cambiano nome quando cambiano peso specifico, proteine o
  volpati, quasi sempre a luglio. Sono voci distinte.
- **Grano duro.** Dall'aprile 2026 quasi tutto è affidato alla CUN, che è in
  [`cun-grano-duro`](../cun-grano-duro/README.md).
- **Settimane riprese dal listino dopo.** Ogni listino riporta anche la settimana prima. Vengono
  da lì il 27 febbraio e il 30 ottobre 2019, l'11 marzo e il 2 dicembre 2020, il 24 febbraio 2021,
  l'8 e il 22 giugno 2022, il 2 agosto 2023 e il 25 marzo 2026: online mancano, o sono una
  scansione, un Excel o un'immagine.
- **Un buco.** Il listino del 26 febbraio 2020 è una scansione e quello dopo non lo riporta.
- **Controllo.** Su circa 12.100 confronti fra un listino e la colonna «settimana precedente» del
  successivo le differenze sono 8, tutte nei PDF.

## Errori della fonte

Restano come sono pubblicati:

- frumento tenero fino, 9 luglio 2025: minimo più alto del massimo (222 – 217), invertito nel
  listino dopo;
- olive, 21 settembre 2022: 25 €/100kg; il listino dopo sposta lo stesso prezzo sulle uve nere.
