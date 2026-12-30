# Borsa Merci di Bari — dataset

Prezzi all'ingrosso rilevati dalle commissioni della
[Borsa Merci di Bari](https://www.ba.camcom.it/bari/borsa-merci), letti dai listini
settimanali in PDF della Camera di Commercio di Bari. Dal 7 gennaio 2020.

**Condizioni d'uso.** Le note legali del sito della Camera dicono: «La riproduzione del
contenuto del sito è consentita esclusivamente dietro autorizzazione scritta della Camera
di Commercio di Bari». SPAI **non ha questa autorizzazione**: riporta i prezzi, che sono
rilevazioni pubbliche, senza fini di lucro e citando la fonte, e li toglie se la Camera lo
chiede. Questi dati non sono sotto la CC BY 4.0 del resto del repository: chi vuole
riusarli si rivolga alla Camera. Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

| Listino | Giorno | Voci |
|---|---|---|
| Cereali e legumi | martedì | grano duro e tenero, granturco, orzo, avena, farine, semole, cruscami, risi, legumi, biologico |
| Olio | martedì | oli d'oliva, di sansa e di semi, oleine, sanse; olive da olio durante la raccolta |
| Vino | giovedì | vini DOC, IGT e comuni, mosti; uve da vino durante la vendemmia |
| Ortofrutta e mandorle | martedì | mandorle in guscio e sgusciate, ortaggi, funghi, uva da tavola, ciliegie, fioroni, angurie, meloni |

Il listino dei fiori della Camera non c'è.

## Unità

Cereali e mandorle in `EUR/t`, olio e ortofrutta in `EUR/kg`, insalate e altri ortaggi
venduti a gabbia o a pezzo in `EUR/pz` (il peso della gabbia è nel nome), vini DOC e IGT in
`EUR/hL`, vini comuni in `EUR/grado-hL`, uve, olive e mosti in `EUR/100kg`, mosti muti in
`EUR/grado-100kg`.

## Cose da sapere

- **Voci.** Una voce è la coppia (percorso, nome). Le diciture scritte in modo diverso da un
  anno all'altro sono riportate alla stessa forma, vedi `exchanges/bari/aliases.py`.
- **Serie spezzate.** Quando cambia una specifica nasce una voce nuova. Succede quasi a ogni
  raccolto per i grani duri, nel maggio-luglio 2025 per tutta la merce d'importazione, che da
  «franco porto Bari» passa a «franco camion partenza» da porto e da magazzino, e per le uve
  da vino, che la commissione raggruppa in modo diverso di anno in anno.
- **Grano duro.** Dalla primavera 2026 quello nazionale non biologico non è quotato: il listino rimanda alla
  CUN, che è in [`cun-grano-duro`](../cun-grano-duro/README.md).
- **Settimane mancanti.** Dodici PDF sono avvisi senza prezzi. Al posto del listino
  dell'ortofrutta del 15 aprile 2025 il sito pubblica quello dei cereali.
- **Date.** Valgono quelle del nome del file. Nell'ortofrutta del 31 marzo e del 7 aprile
  2020 e nel vino del 21 ottobre 2021 la data stampata è rimasta quella di un numero prima.
- **Controllo.** Il listino dei cereali riporta la variazione dalla settimana prima: su
  14.090 variazioni confrontate, 17 non tornano con i prezzi pubblicati, che restano come sono.
