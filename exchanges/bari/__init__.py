"""Borsa Merci di Bari -- listini PDF, uno per commissione.

    from exchanges.bari import fetcher, parser
    meta, entries = parser.parse_file(path)      # data/bari/<listino>/<data>_n<settimana>.pdf
"""

CODE = "BA"
NAME = "Borsa Merci di Bari"
SLUG = "bari"
SOURCE_URL = "https://www.ba.camcom.it/bari/borsa-merci"
LICENSE = "Copyright Camera di Commercio di Bari, riproduzione riservata"

# Il nome del listino nell'indirizzo delle pagine; online dal 2020.  C'e' anche "fiori", quasi
# 1200 voci fra fiori recisi e piante in vaso: per ora non si legge.
LISTS = ("cereali", "olio", "vino", "ortofrutta-e-mandorle")
FIRST_YEAR = 2020
