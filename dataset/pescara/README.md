# Borsa Merci di Pescara — dataset

Prezzi all'ingrosso del mercato di Pescara, letti dai
[listini](https://www.chpe.camcom.it/pagina182556_listini-prezzi.html) in PDF della Camera di
commercio Chieti Pescara. Dal 16 gennaio 2017, circa 34 listini l'anno.

**Condizioni d'uso.** In fondo al suo sito la Camera scrive: «Qualunque utilizzo è vietato se non
autorizzato dall'ente». Non abbiamo questa autorizzazione: i dati sono qui per consultazione, con
la fonte citata, e si tolgono se la Camera lo chiede. Per riusarli va chiesto il permesso alla
Camera di commercio Chieti Pescara. Non sono sotto la CC BY 4.0 del resto del repository.
Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Cereali, farine e cruscami, semole e paste, foraggi e paglia, legumi secchi, seme certificato, oli
d'oliva e di semi, olive, vini e uve d'Abruzzo, bovini da allevamento e da macello, suini, ovini.

Di 284 voci, 33 non hanno mai avuto un prezzo: soprattutto uve, frumenti duri e olive.

## Unità

Quelle del listino: `EUR/t`, `EUR/kg`, `EUR/100kg`, `EUR/pz` per capi e confezioni, e
`EUR/grado-100kg` per i vini, cioè euro per grado alcolico e per quintale.

## Cose da sapere

- **Annate.** Oli, olive, uve e vini portano l'annata nel nome, una per volta. Qui è tolta e la
  serie continua: il cambio di annata può spiegare un salto di prezzo.
- **Nomi.** Refusi, abbreviazioni e trattini che vanno e vengono sono uniti in una voce sola. Dal
  20 ottobre al 1° dicembre 2025 la fonte taglia la fine di alcuni nomi: è rimessa quella degli
  altri listini.
- **Serie spezzate.** I grani cambiano peso specifico e proteine quasi ogni luglio, le uve e i
  vini il grado: sono voci distinte.
- **CUN.** I suini non hanno un prezzo dal giugno 2018, e dal 2021 il listino rimanda alla
  Commissione Unica Nazionale. Lo stesso per il grano duro dopo il 23 marzo 2026: vedi
  [`cun-grano-duro`](../cun-grano-duro/README.md).
- **Bestiame.** Dal 2026 le voci dei bovini sono tutte nuove. Quelle da macello raddoppiano fra il
  12 e il 26 gennaio 2026: la testata del listino passa da «peso vivo» a «peso morto».
- **Pause e buchi.** Niente listini ad agosto e a fine anno, né dal 9 marzo al 18 maggio 2020.
  Mancano il 4 settembre 2017, dove il sito apre un altro listino, e il 20 marzo 2023, una
  scansione.
- **Controllo.** I prezzi letti sono stati confrontati con una seconda estrazione dei PDF: nessuno
  manca. Dal 2026 i listini riportano anche i prezzi del precedente: su circa 3.300 confronti
  nessuna differenza.

## Errori della fonte

Restano come sono pubblicati, con il minimo più alto del massimo:

- tritello e cruschello di grano duro in sacchi, 25 maggio 2020: 159 – 151;
- agnelli di 2ª qualità, 18 e 25 novembre 2024: 4,89 – 4,10.

È invece corretta l'unità dell'olio extravergine in confezioni da 5 litri: nel 2022 il listino
scrive «100 kg», ma 35-40 euro sono il prezzo della confezione.
