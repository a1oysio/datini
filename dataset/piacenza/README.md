# Borsa Merci di Piacenza — dataset

Prezzi all'ingrosso rilevati a Piacenza, letti dai CSV che la
[Camera di commercio dell'Emilia](https://prezzi.emilia.camcom.it/ingrosso/piacenza/)
pubblica sul suo portale prezzi. Dal 25 luglio 2024.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul portale non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Camera di commercio
dell'Emilia. Non sono sotto la CC BY 4.0 del resto del repository. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Cereali e cascami, Grana Padano, burro e siero, foraggi, bestiame, ortaggi (aglio, cipolle,
pomodoro, scalogno, cavoli), farine, pioppi, vini e uve dei Colli Piacentini. Manca per
scelta la legna da ardere.

## Cose da sapere

- **Consegna.** Cereali franco arrivo, cascami franco molino, bestiame franco stalla del
  venditore, farine in sacchi franco magazzino del panificatore, vini franco cantina,
  ortaggi da produttore a grossista.
- **Voci.** I listini non riportano la rilevazione precedente: si uniscono solo le diciture
  uguali scritte in modo diverso. Dove cambiano peso specifico o proteine la voce è nuova.
- **Annate.** Non sono nel nome: il listino ne quota una per volta e la serie passa da un
  raccolto all'altro. Per i vini in bottiglia l'annata è un intervallo che si sposta.
- **Bestiame.** Le voci sono ancora in listino, ma senza quotazioni dal 13 marzo 2025. Il
  titolo dei vitelli da latte comprende anche vitelloni, manze e vacche: qui stanno a parte.
  Manze, manzette e vacche da latte sono al capo (`EUR/pz`).
- **Uve.** Sono quotate per valle. Quelle biologiche valgono il 20% in più, dice il listino.

## Errori della fonte

- Uve da vino da tavola, Val d'Arda e Val Chero, settembre 2025 e settembre 2026: «Uve
  Rosse» compare due volte, senza prezzi, al posto di «Uve Bianche».
