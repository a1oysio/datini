"""Prezzi all'ingrosso di Padova -- tre listini PDF settimanali della Camera di Commercio.

    from exchanges.padova import fetcher, parser
    meta, entries = parser.parse_file(path)      # data/padova/<listino>/<data>_n<settimana>.pdf
"""

CODE = "PD"
NAME = "Prezzi all'ingrosso di Padova"
SLUG = "padova"
SOURCE_URL = "https://www.pd.camcom.it/it/tutela-impresa-e-consumatore/prezzi"
# La licenza che la Camera dichiara nelle note legali del sito.
LICENSE = "CC BY-NC-ND 3.0 IT, Camera di Commercio di Padova"

# Il listino e la sua pagina sotto SOURCE_URL.
LISTS = {
    "cereali": "prezzi-comparto-cerealicolo",
    "vini": "prezzi-comparto-vinicolo",
    "bovini": "prezzi-bestiame-bovino-ed-equino-1",
}
