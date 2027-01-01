# Prezzi all'ingrosso di Bolzano — dataset

Prezzi all'ingrosso in provincia di Bolzano, letti dai
[listini mensili](https://www.wifo.bz.it/it/temi/rilevazioni-dei-prezzi/prezzi-all-ingrosso.html)
in PDF dell'IRE, l'istituto di ricerca economica della Camera di commercio. Dal gennaio 2025: i
listini precedenti non sono online.

**Condizioni d'uso.** I listini sono pubblici; sulla pagina non abbiamo trovato una licenza
dichiarata. Si usano citando la fonte, l'IRE. Non sono sotto la CC BY 4.0 del resto del repository.
Leggi anche il [DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`.

## Che cosa c'è

Vini DOC dell'Alto Adige, birra, mele per varietà, categoria e calibro, mele biologiche, latte,
burro e formaggi, bestiame da macello, sementi, concimi, fitofarmaci, legna, cippato e segatura.
Cereali e mangimi non si rilevano più dall'aprile 2015.

Di 197 voci, 9 non hanno mai avuto un prezzo. Sei sono fitofarmaci presenti solo nel listino di
gennaio 2025.

## Unità

Quelle del listino: `EUR/kg`, `EUR/L`, `EUR/100kg` per i concimi, `EUR/t`, `EUR/m3`. `EUR/mst` è il
metro stero, un metro cubo spazi d'aria compresi. `EUR/pz` è la bottiglia da 0,75 l, la cassa o il
sacco: lo dice il nome della voce.

## Cose da sapere

- **La data.** La rilevazione è mensile: qui porta la data dell'ultimo giorno del mese.
- **Minimo e massimo.** Sono calcolati dall'IRE sulle segnalazioni di un campione di operatori. Il
  listino ha anche una media, che non riportiamo.
- **Due mesi mancanti.** Nei PDF di marzo e maggio 2026 i prezzi sono disegnati, non scritti, e la
  lettura automatica non li vede.

## Errori della fonte

Restano come sono pubblicati:

- **fitofarmaci:** da maggio 2025 a febbraio 2026 zolfi bagnabili, Ditianone, Captano e Penconazolo
  hanno spesso il prezzo di un'altra voce (2,60 – 2,90, quello degli olii bianchi). Nel novembre
  2026 il massimo del Captano è 3.016,00 €/kg;
- **minimo più alto del massimo:** mele Kanzi I 70/75 da maggio a luglio 2025, Fuji II 80+ nel maggio
  2025 e nell'aprile 2026, zolfi bagnabili nel luglio 2025, Penconazolo e cippato di abete
  scortecciato nel settembre 2026.
