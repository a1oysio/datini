"""Associazione Granaria di Milano — listini PDF.

    from exchanges.milano import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "MI"
NAME = "Associazione Granaria di Milano"
SLUG = "milano"
SOURCE_URL = "https://www.granariamilano.it/"
LICENSE = ("Dati di proprieta' dell'Associazione Granaria di Milano: "
           "citare la fonte, vietata la rivendita")
