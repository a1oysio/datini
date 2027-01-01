"""Prezzi all'ingrosso di Bolzano -- listini PDF mensili dell'IRE, l'istituto di ricerca
economica della Camera di commercio di Bolzano.

    from exchanges.bolzano import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "BZ"
NAME = "Prezzi all'ingrosso di Bolzano"
SLUG = "bolzano"
SOURCE_URL = "https://www.wifo.bz.it/it/temi/rilevazioni-dei-prezzi/prezzi-all-ingrosso.html"
LICENSE = "Listini pubblici dell'IRE, Camera di commercio di Bolzano, citare la fonte"
