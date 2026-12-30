# Borsa Merci di Reggio Emilia — dataset

Prezzi all'ingrosso rilevati a Reggio Emilia, letti dai CSV che la
[Camera di commercio dell'Emilia](https://prezzi.emilia.camcom.it/ingrosso/reggio-emilia/)
pubblica sul suo portale prezzi. Dal 10 settembre 2024; il latte dal 12 giugno 2024.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul portale non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Camera di commercio
dell'Emilia. Non sono sotto la CC BY 4.0 del resto del repository. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Parmigiano Reggiano per stagionatura, zangolato e siero, bovini da macello e da allevamento,
foraggi e paglia, cereali, risoni e risi, farine e cruscami, farine di soia, Lambrusco e
mosti, prezzo a riferimento del latte a uso industriale (pochi valori l'anno).

## Cose da sapere

- **Voci.** I listini non riportano la rilevazione precedente: si uniscono solo le diciture
  uguali scritte in modo diverso.
- **Annate.** Non sono nel nome: il listino ne quota una per volta e la serie passa da un
  raccolto all'altro. Il fieno "in campo" e quello "in cascina" sono voci diverse.
- **Consegna.** Il 29 ottobre 2024 i titoli cambiano: i cereali da "franco produttore o
  grossista" a "franco partenza", farine e proteici da "franco Reggio Emilia" a "franco
  arrivo". Le voci continuano.
- **Vini e mosti.** `EUR/grado-100kg` sono euro al quintale per grado. Spergola e Malvasia
  sono in euro al quintale.
- **Uve.** Mancano per scelta: ogni listino ripete gli stessi prezzi della vendemmia 2021.
