"""Borsa Merci di Roma (Agro Camera, Camera di Commercio di Roma) — listini PDF.

    from exchanges.roma import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "RM"
NAME = "Borsa Merci di Roma"
SLUG = "roma"
SOURCE_URL = "https://www.borsamerciroma.com/archivio-listini"
LICENSE = "Listini pubblici della Borsa Merci di Roma, copyright Agro Camera: citare la fonte"
