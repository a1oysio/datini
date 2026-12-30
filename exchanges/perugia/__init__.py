"""Borsa Merci di Perugia -- listini PDF settimanali della Camera di commercio dell'Umbria.

    from exchanges.perugia import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "PG"
NAME = "Borsa Merci di Perugia"
SLUG = "perugia"
SOURCE_URL = "https://www.umbria.camcom.it/tutelare-limpresa-e-il-consumatore/borsa-merci/listini-borsa-merci"
LICENSE = "Listini pubblici della Camera di commercio dell'Umbria, citare la fonte"
