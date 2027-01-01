# Prezzi all'ingrosso di Padova — dataset

Prezzi all'ingrosso in provincia di Padova, dai tre listini PDF settimanali della
[Camera di Commercio](https://www.pd.camcom.it/it/tutela-impresa-e-consumatore/prezzi).

**Condizioni d'uso.** Le note legali del sito dichiarano la licenza
[CC BY-NC-ND 3.0 Italia](https://creativecommons.org/licenses/by-nc-nd/3.0/it/): citare la
fonte, nessun uso commerciale, nessuna opera derivata. Questi dati **non** sono sotto la
CC BY 4.0 del resto del repository.

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`, `prices/<anno>.csv`,
`revisions.csv` (dalla prima rettifica), `meta.json`, `datapackage.json`. I listini non hanno codici prodotto: il `code`
è assegnato qui alla prima comparsa e resta quello.

## Copertura

| Listino | Giorno | Dal | Voci |
|---|---|---|---|
| Bovini | lunedì | gennaio 2018 | vitelloni, vitelli e vacche da macello; vitelli da ristallo e baliotti |
| Uve e vini | venerdì | dicembre 2017 (uve: agosto 2018, solo in vendemmia) | Colli Euganei, Friularo, Glera, Pinot grigio, Raboso, IGT Veneto, vini generici, mosto |
| Cereali | venerdì | 20 marzo 2026 | frumento, mais, orzo, sorgo, crusca, soia, girasole, colza |

## Unità

| Unità | Voci |
|---|---|
| `EUR/t` | cereali, sfarinati, semi e farine proteiche |
| `EUR/kg` | bovini, a peso vivo |
| `EUR/100kg` | uve |
| `EUR/L` | vini DOC e DOCG, Glera, Moscato, Pinot nero, Pinot grigio |
| `EUR/grado-hL` | gli altri vini IGT e i generici («ettogrado»): il prezzo si moltiplica per il grado alcolico |
| `EUR/grado-100kg` | mosto concentrato rettificato («gr. Brix x 0,6») |

## Cose da sapere

- **Medie di un campione.** Minimo e massimo sono la media delle risposte di alcuni operatori, che
  la Camera arrotonda: all'euro i cereali e le uve, a 5 centesimi i vini.
- **Due annate di vino.** Fra settembre e novembre il listino quota insieme l'annata in corso e
  quella nuova. La prima sta in `Vini`, la seconda in `Vini > Nuova annata`. Quando la vecchia esce
  dal listino la nuova passa in `Vini`: in quel punto la serie cambia annata e può saltare.
- **Pinot nero.** Ha avuto più nomi. Le diciture «atto al taglio con Prosecco DOC» sono unite; quella
  «atto a Prosecco Rosé» è a parte. Fino al 15 gennaio 2021 il primo era a ettogrado: sta in una
  voce sua, perché il prezzo non è confrontabile con quello a litro.
- **Vitelli.** Dal 12 luglio 2021 la Camera ha cambiato voci e pesi dei vitelli a carne bianca e dei
  baliotti: le serie vecchie finiscono il 5 luglio 2021 e le nuove cominciano lì.
- **Condizioni di vendita.** Cereali e mais nazionali: franco partenza magazzino venditore. Semi e
  farine proteiche: franco partenza Venezia. Bovini: franco azienda. Vini: merce nuda in cantina.
  Sempre senza IVA.

## Buchi

- **Solo in Excel.** Sette rilevazioni non hanno il PDF e qui mancano: vini del 13 e 27 luglio 2018,
  21 giugno 2019, 3 luglio 2020, 11 e 18 giugno 2021; bovini del 25 giugno 2018. Altre 16 sono
  recuperate dal listino successivo, che ripete i prezzi della settimana prima.
- **23 agosto 2024, vini.** Il PDF ha i caratteri illeggibili: i prezzi vengono dal listino del 30.
- **Rilevazioni non fatte.** Lo dicono gli avvisi della Camera: fra le altre, bovini in alcune
  settimane dell'estate 2019, vini nel giugno 2019 e il 9 agosto 2024, cereali il 19 giugno 2026. Dal
  marzo al luglio 2020 non ci sono vini.

## Come si controlla la lettura

Tutti gli 848 listini sono stati letti in due modi, per posizione sulla pagina e come testo semplice:
26.457 righe, prezzi uguali in tutte tranne una, che non ha prezzi. Nei vini i prezzi che ogni
listino ripete dalla settimana prima coincidono con quelli già letti, tranne nel passaggio fra
due annate e in cinque voci dell'8 novembre 2024, che la Camera ha ritoccato: qui resta il primo valore.
