"""Commissione Unica Nazionale del grano duro — listini PDF.

Con la sua partenza, il 30 marzo 2026, le borse merci delle Camere hanno sospeso la
propria rilevazione del grano duro convenzionale (art. 6-bis del D.L. 51/2015).

    from exchanges.cun import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "CUN-GD"
NAME = "CUN Grano duro"
SLUG = "cun-grano-duro"
SOURCE_URL = "https://www.listinicun.it/pages/Home?cod=11"
LICENSE = ("Prezzi pubblici della Commissione Unica Nazionale del grano duro "
           "(art. 6-bis del D.L. 51/2015): citare la fonte")
