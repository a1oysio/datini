# Olio di oliva della Calabria — dataset

Prezzi all'ingrosso dell'olio di oliva in Calabria, letti dai
[listini](https://czkrvv.camcom.it/informazione-economica/prezzi/) in PDF della commissione prezzi
della Camera di commercio di Catanzaro, Crotone e Vibo Valentia. Dal 26 ottobre 2023, quasi ogni
settimana nella stagione dell'olio, più di rado in primavera e d'estate.

**Condizioni d'uso.** Il sito della Camera dichiara la licenza
[CC BY-NC-ND 3.0 Italia](https://creativecommons.org/licenses/by-nc-nd/3.0/it/)
([note legali](https://czkrvv.camcom.it/note-legali/)): citare la fonte, nessun uso commerciale,
nessuna opera derivata. Questi dati **non** sono sotto la CC BY 4.0 del resto del repository.
Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Cose da sapere

- **La serie si ferma al 18 giugno 2026.** Da luglio la Camera pubblica i prezzi solo come immagini
  fra le notizie del sito, e qui non si leggono. In passato ha caricato i PDF a blocchi, mesi dopo:
  se lo rifà, la serie riprende da sola.
- **Voci e unità.** Sette voci, sempre le stesse, in `EUR/t`: prezzi alla produzione, merce alla
  rinfusa, franco luogo di conservazione, IVA esclusa.
- **19 dicembre 2024.** Il collegamento sul sito apre il listino del 12: i prezzi del 19 vengono
  dalla colonna «riunione precedente» del listino del 9 gennaio 2025.
- **Controllo.** Ogni listino ripete i prezzi della riunione prima. Su 630 confronti le differenze
  sono 12, tutte nei PDF: il 31 ottobre, il 7 novembre 2024, il 13 marzo, il 6 giugno e il 30 ottobre
  2025. Vale il listino della data.
