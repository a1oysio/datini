# Prezzi all'ingrosso di Cuneo — dataset

Prezzi all'ingrosso della provincia di Cuneo, letti dai CSV che la
[Camera di commercio di Cuneo](https://www.cuneoprezzi.it/ingrosso/) pubblica sul suo
portale prezzi. Dal 5 novembre 2010.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul portale non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Camera di commercio
di Cuneo. Non sono sotto la CC BY 4.0 del resto del repository. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

| Percorso | Contenuto | Periodo |
|---|---|---|
| `Bestiame` | bovini da allevamento e da macello per razza, ovini e caprini | dal 2010 |
| `Carcasse bovine` | prezzi medi per categoria, conformazione e ingrassamento | dal 2010 |
| `Cereali e derivati` | frumento, orzo, granoturco, farine, legumi, foraggi, sementi | dal 2010 |
| `Frutta all'ingrosso` | mele, pesche, kiwi, susine, piccoli frutti, castagne | dal 2010 |
| `Frutta alla produzione` | come sopra, alla produzione | 2019 – 2022 |
| `Ortofrutta all'ingrosso, media mensile` | frutta e ortaggi senza varietà | 2010 – 2022 |
| `Ortaggi alla produzione` | ortaggi | dal 2012 |
| `Nocciole` | Piemonte I.G.P. e Tonda Gentile Trilobata | dal 2010 |
| `Vini DOC e DOCG`, `Uve da vino` | Barolo, Barbaresco, Barbera, Dolcetto, Arneis… | dal 2010 |
| `Avicoli, conigli e uova` | polli, galline, faraone; conigli fino al 2018, uova fino al 2019 | dal 2010 |
| `Avicunicoli macellati` | polli, galline, anatre, faraone, conigli | dal 2012 |
| `Miele` | per fiore e confezione | dal 2010 |
| `Lattiero-caseari` | burro e formaggi, con le DOP cuneesi | 2010 – 2021 |
| `Salumi`, `Tartufi` | | 2012 – 2022, 2013 – 2022 |
| `Suini` | da allevamento, da macello, scrofe | 2010 – 2018 |

Mancano per scelta i petroliferi, la legna, i prezzi annuali di San Martino e le copie dei
listini della CUN (suini e conigli).

## Cose da sapere

- **Voci.** Una voce è la coppia (percorso, nome). Una vecchia dicitura continua nella nuova
  solo se il primo listino con il nome nuovo riporta sotto di lui il prezzo di quella
  vecchia; dove la rilevazione precedente non c'è si uniscono solo i refusi. Così qualche
  fascia di peso dei bovini si sposta dentro la stessa serie: le femmine piemontesi "da 400
  a 450 kg" fino all'ottobre 2015 erano "da 350 a 430". L'elenco è in
  `exchanges/cuneo/aliases.py`.
- **Vini.** L'annata fa parte del nome. Ogni annata resta in listino un paio d'anni.
- **Nocciole.** `EUR/punto-100kg` sono euro al quintale per ogni punto di resa in
  sgusciato: 8,55 con una resa del 46% fa 393,30 €/100 kg. Fino al giugno 2021 l'IVA è
  compresa, dopo è esclusa: sono due percorsi diversi.
- **Carcasse.** Ogni sigla (`U2`, `R3`) è una media pesata dei capi macellati nella
  settimana. Con pochi capi il valore salta molto da una settimana all'altra.
- **Vacche frisone.** Dal 24 febbraio 2025 il prezzo è "a peso morto" e quasi raddoppia:
  sono voci nuove.
- **Valori non significativi.** Dove la fonte scrive `-3,00` (nota "rilevazioni statistiche
  non significative") il campo è vuoto.

## Errori della fonte

Restano come sono pubblicati. I più evidenti:

- uova, novembre e dicembre 2010: massimo 2,00, più basso del minimo;
- media mensile dell'ortofrutta: cardi dell'ottobre 2012, asparagi del maggio 2014 e rape
  dell'ottobre 2015 al chilo in un listino al quintale;
- massimo appena più basso del minimo: zucchini chiari (31 agosto 2012), anatre femmine
  macellate (28 marzo 2014), mele Gala 65/75 in borse (4 e 11 dicembre 2015);
- conigli macellati, 13 e 20 luglio 2018: massimo 379,00 invece di 3,79;
- Raschera d'Alpeggio, settembre e ottobre 2017: 14.000 invece di 1.400;
- melata di bosco, 9 dicembre 2013: massimo 40,00 invece di 4,00.
