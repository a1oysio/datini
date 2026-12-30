"""Prezzi indicativi delle materie prime agricole delle Marche -- listini PDF settimanali
rilevati dai soci AGER della regione.

    from exchanges.marche import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "MAR"
NAME = "Prezzi agricoli delle Marche"
SLUG = "marche"
SOURCE_URL = "https://www.agerborsamerci.it/listino-borsa/rilevazione-prezzi-regione-marche/"
LICENSE = "Listini pubblici di AGER Borsa Merci Bologna, citare la fonte"
