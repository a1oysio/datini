# Borsa Merci di Parma — dataset

Prezzi all'ingrosso rilevati a Parma, letti dai CSV che la
[Camera di commercio dell'Emilia](https://prezzi.emilia.camcom.it/ingrosso/parma/) pubblica
sul suo portale prezzi. Dal 6 ottobre 2023.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul portale non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Camera di commercio
dell'Emilia. Non sono sotto la CC BY 4.0 del resto del repository. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Parmigiano-Reggiano per stagionatura, prosciutto di Parma e altri salumi, derivati del
pomodoro, cereali e farine, foraggi e paglia anche biologici, zangolato, siero di latte,
uve durante la vendemmia.

## Cose da sapere

- **Periodo.** I listini da gennaio a settembre 2023 sul portale ci sono solo in PDF e qui
  mancano.
- **Voci.** I listini non riportano la rilevazione precedente: si uniscono solo le diciture
  uguali scritte in modo diverso.
- **Foraggi.** L'annata fa parte del nome, perché per qualche mese il listino quota insieme
  il raccolto vecchio e il nuovo.
- **Voci rifatte dalla fonte.** Mortadella e frumenti biologici cambiano fasce il 12 luglio
  2024; il prosciutto di Parma passa da 12 a 14 mesi di stagionatura nel luglio 2026.
- **Grano duro.** Le quotazioni non biologiche si fermano al 27 marzo 2026.
- **Barattoli, tubetti, bottiglie e sacchi** di derivati del pomodoro sono in `EUR/pz`: il
  peso è nel nome.
