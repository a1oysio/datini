"""Prezzi dell'olio di oliva della Calabria -- listini PDF della commissione prezzi della Camera
di commercio di Catanzaro, Crotone e Vibo Valentia.

    from exchanges.catanzaro import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "CZ"
NAME = "Olio di oliva della Calabria"
SLUG = "catanzaro"
SOURCE_URL = "https://czkrvv.camcom.it/informazione-economica/prezzi/"
LICENSE = "CC BY-NC-ND 3.0 IT, Camera di commercio di Catanzaro, Crotone e Vibo Valentia"
