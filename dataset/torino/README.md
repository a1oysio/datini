# Borsa Merci di Torino — dataset

Prezzi settimanali all'ingrosso accertati alla Borsa Merci di Torino, letti dai
listini PDF della [Camera di commercio di Torino](https://www.to.camcom.it/borsa-merci-di-torino).
Dal 13 gennaio 2011, fertilizzanti compresi.

**Condizioni d'uso.** Il sito della Camera dichiara la licenza
[CC BY-NC-ND 3.0 Italia](https://creativecommons.org/licenses/by-nc-nd/3.0/it/)
([note legali](https://www.to.camcom.it/note-legali)): citare la fonte, nessun uso
commerciale, nessuna opera derivata. Questi dati **non** sono sotto la CC BY 4.0
del resto del repository.

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Cose da sapere

- **Voci.** Una voce è la coppia (categoria, nome). Le sole riscritture della
  stessa dicitura sono unite (`exchanges/torino/aliases.py`); una specifica
  diversa è una voce diversa.
- **Unità.** €/t, I.V.A. esclusa. I sacchi (`SACCHI`) sono `unknown`.
- **Minimo maggiore del massimo.** Qualche riga è così nel listino (per esempio
  il concime 8-24-24 nel 2015) ed è lasciata com'è.
- **Date.** Fa fede la data stampata nel PDF. Eccezione: il n. 39 del 2015 si dice
  del 15 settembre ma è del 15 ottobre.
- **Riedizioni.** Il n. 10 del 2019 e il n. 22 del 2021 esistono in due versioni:
  vale la seconda.
