# Borsa Merci di Mantova — dataset

Prezzi all'ingrosso della [Borsa Merci di Mantova](http://www.borsamerci.mn.it/), della
Camera di Commercio di Cremona - Mantova - Pavia, letti dalle pagine HTML del listino.
Dal 22 novembre 2001: è la serie più lunga di SPAI.

**Condizioni d'uso.** I listini sono pubblici e di libera consultazione; sul sito non
abbiamo trovato una licenza dichiarata. Si usano citando la fonte, la Borsa Merci di
Mantova. Non sono sotto la CC BY 4.0 del resto del repository. Leggi anche il
[DISCLAIMER](../../DISCLAIMER.md).

## File

Lo schema è quello di [Bologna](../bologna/README.md): `products.csv`,
`prices/<anno>.csv`, `revisions.csv`, `meta.json`, `datapackage.json`. I codici sono quelli
della fonte.

## Che cosa c'è

| Comparto | Periodo |
|---|---|
| Cereali e derivati, semi oleosi, farina di soia | dal 2001 |
| Foraggi e paglia | dal 2001 |
| Lattiero-caseari: Grana Padano, Parmigiano Reggiano, burro, siero | dal 2001 |
| Risone, riso e sottoprodotti | dal 2001 |
| Pioppi: in piedi, tronchi, pioppelle | dal 2001 |
| Bovini, da allevamento, da ristallo e da macello | dal 2001, listino rifatto nel 2007 |
| Uve da vino, durante la vendemmia | dal 2002 |
| Suini | 2001 – 2018 |
| Carni suine | 2001 – 2014 |
| Vini | 2001 – 2009 |
| Ortofrutta (Viadana e Mantova), sementi, mangimi | 2001 – 2006 |
| Prodotti della lavorazione del pioppo | 2001 – 2005 |
| Pollame e conigli | 2001 – 2002 |

Mancano per scelta i prodotti petroliferi e i "prodotti vari" (legna e carbone).

## Cose da sapere

- **Voci e codici.** Il nome di una voce è l'ultimo usato dalla fonte; le riscritture
  restano nella stessa serie. In otto casi la fonte ha tenuto il codice cambiando prodotto:
  la parte vecchia sta sotto `<codice>-1`, con il suo nome (loietto fino al 2006, vacche da
  latte per età fino al 2011, alcune scottone fino al 2016, vitelli incroci fino al 2020).
- **Pesi specifici dell'orzo.** Nel giugno 2023 la borsa ha abbassato le fasce (da "60-63"
  a "56-58" e così via) tenendo i codici: la serie è una sola.
- **Foraggi.** Ogni raccolto ha la sua voce, con anno e taglio nel nome. Fino al 2006 lo
  stesso codice passava da un anno all'altro, e a maggio il prezzo cade con il fieno nuovo.
- **Prezzi ripetuti.** Pioppi, vini, sementi e altri comparti cambiano di rado: la borsa
  ripubblica ogni settimana l'ultimo prezzo, e qui ha la data del listino che lo riporta.
- **Prezzo unico.** Dove la fonte pubblica un prezzo solo, minimo e massimo coincidono.
- **Euro anche nel 2001.** La borsa pubblicava già i prezzi in euro accanto alle lire.
- **Settimane mancanti.** Alcuni numeri di listino non sono mai usciti, e i primi del 2001
  sono senza prezzi.

## Errori della fonte

Restano come sono pubblicati. I più evidenti:

- Sauvignon dei vini Alto Mincio, 2005 – 2009: minimo 5,15 e massimo 4,35, ripetuti per
  cinque anni; panico, 2002: 1190 e 1124;
- carcasse di vitelloni E2, 5 agosto 2004: 150,684 invece di circa 3,3; U2, dicembre 2001:
  0,132; P1 e P2, 2002 – 2004: valori isolati fra 0,7 e 9,98;
- sementi di erba medica e trifoglio: al quintale fino al 2002, poi alla tonnellata.
