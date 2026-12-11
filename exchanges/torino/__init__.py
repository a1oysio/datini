"""Borsa Merci di Torino (Camera di Commercio di Torino) — listini PDF.

    from exchanges.torino import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "TO"
NAME = "Borsa Merci di Torino"
SLUG = "torino"
SOURCE_URL = "https://www.to.camcom.it/borsa-merci-di-torino"
# La licenza che la Camera dichiara per il sito (/note-legali).
LICENSE = "CC BY-NC-ND 3.0 IT, Camera di commercio di Torino"
