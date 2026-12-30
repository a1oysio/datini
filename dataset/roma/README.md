# Borsa Merci di Roma — dataset

Prezzi all'ingrosso della [Borsa Merci di Roma](https://www.borsamerciroma.com/), letti
dai listini settimanali in PDF di Agro Camera, azienda speciale della Camera di Commercio
di Roma. Dal 13 maggio 1999.

**Condizioni d'uso.** I listini sono pubblici e portano la dicitura «Copyright Agro
Camera». Si usano citando la fonte, la Borsa Merci di Roma - Agro Camera. Non sono sotto
la CC BY 4.0 del resto del repository. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

| Comparto | Note |
|---|---|
| Frumenti | nazionale (Lazio; Centro fino al 2010), comunitario, estero |
| Sfarinati, cruscami, granturco, orzo, avena, riso, farine di estrazione | |
| Foraggi e mangimi, fave, patate, legumi secchi | |
| Semi in natura e selezionati | erba medica, trifogli, cereali da seme, girasole |
| Oli | di oliva e di semi, sfusi e confezionati |
| Vini | da tavola e DOC del Lazio |
| Pesce conservato, salumi, formaggi, conserve di pomodoro, spezie | |
| Fertilizzanti e anticrittogamici | |
| Agricoltura biologica | dal 2000 |
| Uova e ovoprodotti | dal 2001; prezzi fino al gennaio 2016 |

La sezione «si riporta listino CUN» non c'è: è già in
[`cun-grano-duro`](../cun-grano-duro/README.md).

## Unità

Il listino dichiara in testa l'unità di base: 100 kg fino al 31 gennaio 2002, la tonnellata
dal 7 febbraio 2002. Qui è tutto in `EUR/t`. I listini fino al 6 maggio 1999 restano fuori:
sono al chilo con due soli decimali, o hanno unità diverse da quelle dichiarate.

Alcune voci cambiano unità per un periodo senza che il listino lo dica. Si riconoscono
dall'ordine di grandezza, e sono riportate alla tonnellata:

- al chilo: patate (dal maggio 2000 al gennaio 2002), solfato di rame (inverno 2000-2001),
  pepe, olio biologico, legumi (dal 2020), oli di semi (6 aprile – 4 maggio 2022);
- al quintale: foraggi dall'agosto 2016 al maggio 2017;
- al litro: vini DOC fino al gennaio 2002 (qui in `EUR/1000L`) e latte biologico fino al
  marzo 2001 (qui in `EUR/hL`).

## Cose da sapere

- **Voci.** Una voce è la coppia (percorso, nome), senza l'annata. Una vecchia dicitura
  continua nella nuova solo se il primo listino con il nome nuovo riporta come
  "precedente" il prezzo di quella vecchia. L'elenco è in `exchanges/roma/aliases.py`.
- **Serie spezzate.** Le specifiche di frumento, orzo e foraggi cambiano quasi a ogni
  raccolto (peso specifico, proteine, volpatura; fieno "in campo" o "stipato"): sono voci
  diverse, e molte durano un anno o due.
- **Nomi fino al 2012.** L'archivio del sito mostra i listini vecchi con i nomi del 2012.
- **Tre listini ricostruiti.** Quello del 21 febbraio 2007 è una scansione, quelli del 27
  agosto 2008 e del 10 giugno 2009 sono copie di un altro numero. I prezzi vengono dalla
  colonna "precedente" del listino dopo.
- **Controllo.** Ogni listino riporta anche i prezzi del precedente: su 388.796 confronti
  fra due numeri vicini le differenze sono 266, quasi tutte nei listini copiati o nella paglia, che fra il 2019 e il
  2021 ha due righe con lo stesso nome.
- **Certificato del sito.** È scaduto il 30 dicembre 2026: finché non viene rinnovato i listini
  nuovi non si scaricano. 549 dei PDF di partenza sono stati scaricati senza la verifica del
  certificato e vanno ancora ricontrollati a campione.

## Errori della fonte

Restano come sono pubblicati. I più evidenti:

- 7 maggio 2008: Parmigiano Reggiano 2007 a 820, Fiore Sardo e prosciutti di Norcia e
  Toscano a 770, invece di 8,20 e 7,70;
- tonno estero da 1,730 kg fra 660 e 680 dal 7 maggio 2008 al 25 novembre 2009, invece di
  6,60 – 6,80;
- grano da seme a 60 il 26 settembre 2007, invece di 600;
- colza da seme a 3.620 dal 2002 al 2004, poi 330;
- solfato di rame a 2.445 nel 2008 e fino al maggio 2009, poi 240;
- fagioli Borlotti a 355 fra il settembre 2008 e il settembre 2009, con 3.600 prima e 2.800 dopo;
- legumi, tonno e alici salate, settembre 2020: valori che non c'entrano con quelli dei
  listini vicini (tutti i legumi a 1,64);
- massimo appena più basso del minimo: Gaspe small-regular nel 2003, olio di sansa il 28
  marzo e il 4 aprile 2018.
