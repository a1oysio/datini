# Borsa Merci di Perugia — dataset

Prezzi all'ingrosso del mercato di Perugia, letti dai
[listini settimanali](https://www.umbria.camcom.it/tutelare-limpresa-e-il-consumatore/borsa-merci/listini-borsa-merci)
in PDF della Camera di commercio dell'Umbria. Dal 7 gennaio 2025, con i prezzi del 17
dicembre 2024 riportati dal primo listino.

**Condizioni d'uso.** I listini sono pubblici; sul sito non abbiamo trovato una licenza
dichiarata. Si usano citando la fonte, la Camera di commercio dell'Umbria. Non sono sotto la
CC BY 4.0 del resto del repository. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Frumento tenero e (fino al marzo 2026) duro, farine e semole, cruscami, granturco, cereali minori, tartufi e
zafferano, biologico, farine zootecniche, legumi, oli d'oliva e di semi, sementi, vini;
bovini da allevamento e da macello, ovini, equini, avicoli e conigli; fieno, paglia e letame.

Di 294 voci, 65 non hanno mai avuto un prezzo: soprattutto suini, uova, legumi e il grano tenero di forza.

## Unità

La base è la tonnellata (`EUR/t`) per le merci e il chilo peso vivo (`EUR/kg`) per gli
animali. Dove il listino ne scrive un'altra accanto alla voce vale quella: lo zafferano, al
grammo, è riportato a `EUR/kg`, le uova, alla decina, a `EUR/100pz`.

## Cose da sapere

- **Serie corta.** La Camera tiene online solo gli ultimi due anni.
- **Voci.** Una voce è la coppia (percorso, nome). I numeri delle righe non contano: la fonte
  li sposta quando aggiunge una voce.
- **Serie spezzate.** I frumenti cambiano peso specifico dal 1° luglio 2025. Il tartufo nero
  estivo diventa «uncinato» dal 7 ottobre 2025, e passa da 90-100 a 350-400 €/kg.
- **Grano duro.** È quotato fino al 24 marzo 2026; poi la Borsa rimanda alla CUN, che è in
  [`cun-grano-duro`](../cun-grano-duro/README.md).
- **Listini particolari.** Quello del 16 giugno 2026 è online senza la parte del bestiame.
  Nei primi due del 2025 i prezzi di manze e vacche da allevamento sono stampati una riga più
  in basso: qui sono al loro posto, come li ripete il terzo.
- **Controllo.** Ogni listino riporta anche i prezzi del precedente: su circa 25.000 confronti
  le differenze sono 29, tutte nei PDF.

## Errori della fonte

Restano come sono pubblicati:

- vacche da macello Simmental di 1ª qualità, dal 4 febbraio al 23 settembre 2025: minimo più
  alto del massimo (2,25 – 1,89); il listino del 30 settembre corregge il minimo in 1,75;
- crusca e cruschello cubettato di duro, 25 marzo 2025: 184 – 155, corretto poi in 184 – 185;
- animali da industria, 20 maggio 2025: 0,26 invece di 0,86;
- ceci di produzione locale: 43 – 47 dall'agosto al novembre 2025, 380 – 420 nell'agosto 2026, 38 – 42 a
  settembre; il listino dice sempre «al quintale».
