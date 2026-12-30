# CUN Grano duro — dataset

Prezzi indicativi del grano duro nazionale formulati ogni settimana dalla
[Commissione Unica Nazionale](https://www.listinicun.it/pages/Home?cod=11), letti
dai suoi listini PDF. Dal 30 marzo 2026, la prima riunione.

**Perché c'è.** Con la partenza della CUN le borse merci delle Camere di commercio hanno
sospeso la propria rilevazione del grano duro convenzionale (art. 6-bis del D.L.
51/2015). In questo repository [Bologna](../bologna/README.md) si ferma al 26 marzo 2026
e [Foggia](../foggia/README.md) al 25; continuano solo le voci del biologico.

**Condizioni d'uso.** Prezzi pubblici: citare come fonte la Commissione Unica Nazionale
del grano duro. Il riferimento ufficiale resta il suo listino. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Cose da sapere

- **Voci.** Sedici: quattro zone (Nord, Centro, Sud, Isole) per quattro qualità. Le
  specifiche tra parentesi (proteine, peso specifico, bianconatura) non sono nel nome:
  cambiano da zona a zona e il listino le ha ritoccate. Si leggono nel PDF.
- **Non unire le serie a quelle delle borse.** Qualità, zone e metodo sono diversi:
  il primo prezzo della CUN non è il seguito dell'ultimo di Bologna o di Foggia.
- **Unità.** €/t, franco partenza, I.V.A. esclusa.
- **Non formulato.** Quando la Commissione non trova un prezzo il campo è vuoto.
- **Numero del listino.** La CUN non lo dà: `last_issue_number` in `meta.json` è la
  settimana dell'anno.
- **Da dove viene lo storico.** L'archivio della CUN è riservato agli utenti
  registrati. I listini passati vengono dalle copie che pubblica la
  [Camera di commercio di Bologna](https://www.bo.camcom.it/it/borsa-merci/home); quelli
  nuovi direttamente dalla CUN.
- **Settimane recuperate.** Del 13 aprile, 13 luglio e 14 settembre 2026 la copia non
  c'è: i prezzi vengono dalla colonna "riunione precedente" del listino dopo.
- **Settimane assenti.** Il 10 e 17 agosto, il 7 e il 28 dicembre 2026: il listino dopo
  riporta come precedente la riunione prima di quelle date. Per il 28 dicembre si saprà
  dal primo listino del 2027.

## Come si controlla la lettura

Ogni listino ripete i prezzi della riunione precedente: su 464 confronti nessuna
differenza.
