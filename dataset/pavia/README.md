# Borse Merci di Pavia — dataset

Prezzi all'ingrosso delle sale della provincia di Pavia, letti dai CSV che la
[Camera di Commercio di Cremona - Mantova - Pavia](https://www.paviaprezzi.it/ingrosso/)
pubblica sul suo portale prezzi. Dal 24 dicembre 2008.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul portale non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Camera di Commercio
di Cremona - Mantova - Pavia. Non sono sotto la CC BY 4.0 del resto del repository. Leggi
anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

| Percorso | Contenuto | Periodo | Cadenza |
|---|---|---|---|
| `Mortara` | risoni, risi, sottoprodotti, cereali, risone biologico | dal 2008 | settimanale |
| `Pavia` | cereali, risoni, risi, foraggi | 2008 – ottobre 2025 | settimanale |
| `Voghera` | cereali, foraggi, cipolle e patate, biologico | 2008 – ottobre 2025 | settimanale |
| `Pavia-Voghera` | il listino unico che sostituisce i due sopra | dall'ottobre 2025 | settimanale |
| `Voghera > Bestiame` | bovini piemontesi, limousine, garonesi, incroci | dal 2008 | settimanale |
| `Pavia > Bestiame` | vitelli, vitelloni, vacche | 2008 – 2010 | settimanale |
| `Pavia > Pioppi` | pioppelle, piante in piedi, tronchi | dal 2009 | mensile |
| `Broni` | vini dell'Oltrepò sfusi, in damigiana, in bottiglia | dal 2009 | mensile |
| `Uve` | uve dell'Oltrepò | dal 2009 | alla vendemmia |

## Cose da sapere

- **Voci.** Una voce è la coppia (percorso, nome). Dai titoli sono tolte le condizioni di
  vendita e l'annata di produzione; dai nomi il peso specifico, le proteine e la resa, che
  la commissione ritocca quasi a ogni raccolto. La qualità di riferimento quindi si sposta
  un po' da un'annata all'altra dentro la stessa serie.
- **Voci unite.** Una vecchia dicitura continua nella nuova solo se il primo listino con il
  nome nuovo riporta, come rilevazione precedente, il prezzo di quella vecchia: per esempio
  "Thaibonnet" diventa "Lungo B" nel 2018, "Roma" diventa "Roma e similari". L'elenco è in
  `exchanges/pavia/aliases.py`.
- **Pavia-Voghera.** Il listino unico è un'altra rilevazione: le sue voci non continuano
  quelle delle due piazze.
- **Unità.** È nel titolo del listino o del gruppo: €/t per i cereali, €/kg per bestiame e
  ortaggi, €/100 kg per uve e legname, €/litro per i vini sfusi, €/pezzo per bottiglie e
  pioppelle.
- **Uve 2009.** Il listino del 2010 riporta per il 2009 prezzi diversi da quelli usciti
  allora (Moscato 53 invece di 62,50): qui restano quelli del listino del 2009.
- **Settimane senza prezzi.** D'agosto e nella primavera del 2020 mancano molti listini: la
  fonte non li elenca.
- **Legna da ardere.** È nel listino dei pioppi ma non è un prodotto agricolo: non c'è.

## Errori della fonte

Restano come sono pubblicati. I più evidenti:

- Mortara, Sant'Andrea, settembre 2020: minimo 1,00 al posto di un "non quotato";
- Mortara, Altre Indica, 30 novembre e 7 dicembre 2012: massimo 30.000 invece di 300;
- Voghera, foraggi, maggio 2022 e maggio – agosto 2025: valori da 4 a 36 in un listino in
  €/t, probabilmente al quintale;
- Pavia, granoturco al 30% di umidità, settembre e ottobre 2021: come sopra, da 13,5 a 27;
- Broni, Riesling O.P., 3 luglio 2026: minimo (1,30) più alto del massimo (1,10).
