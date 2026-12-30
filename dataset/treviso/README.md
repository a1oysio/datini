# Borsa Merci di Treviso — dataset

Prezzi all'ingrosso rilevati alla Borsa Merci di Treviso, dagli XML del
[portale prezzi](https://portaleprezzitrevisobelluno.it/it/borsa-merci/borsa-merci) della
Camera di Commercio di Treviso - Belluno. Dal gennaio 2018.

**Condizioni d'uso.** Il sito della Camera dichiara la licenza
[CC BY-NC-ND 3.0 Italia](https://creativecommons.org/licenses/by-nc-nd/3.0/it/): citare la
fonte, nessun uso commerciale, nessuna opera derivata. Questi dati **non** sono sotto la
CC BY 4.0 del resto del repository.

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`. Il `code` però è
quello della fonte, stabile dal 2018: una serie non si spezza quando la borsa ritocca un
nome, e `products.csv` riporta l'ultimo.

## Cose da sapere

- **Tre listini.** Cereali, farine e mangimi il mercoledì; vini e pollame il martedì;
  uve da vino durante la vendemmia. Nei CSV stanno insieme.
- **Unità.** L'XML non le dice: vengono dalla colonna "Unità di misura" dei PDF, con la
  regola in `exchanges/treviso/__init__.py`.

  | Unità | Voci |
  |---|---|
  | `EUR/t` | cereali, semi oleosi, prodotti della molitoria, mangimi |
  | `EUR/L` | vini DOC e DOCG; Glera, Sauvignon, Manzoni bianco e novello IGT |
  | `EUR/grado-hL` | gli altri vini IGT e i vini generici: il prezzo si moltiplica per il grado alcolico |
  | `EUR/grado-100kg` | mosti concentrati |
  | `EUR/kg` | uve, pollame |
  | `EUR/pz` | pulcini e pollastre |

  Un vino IGT a 6 `EUR/grado-hL` e uno a 1,2 `EUR/L` non si confrontano direttamente.
- **Prezzi indicativi.** Lo scrive la Camera su ogni listino.
- **Titolo delle uve.** Nell'XML manca: `UVE DA VINO` all'inizio del percorso viene dal PDF.
- **Petroliferi.** Lo stesso portale pubblica i prodotti petroliferi di Treviso e di
  Belluno: qui non ci sono.

## Come si controlla la lettura

Un listino a caso per tipo e per anno, 27 in tutto, confrontato con il suo PDF riga per
riga: 2.852 righe, prezzi e unità uguali. La data di tutti i 900 listini coincide con
quella dell'archivio.
