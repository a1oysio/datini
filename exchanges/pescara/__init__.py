"""Borsa Merci di Pescara -- listini PDF settimanali della Camera di Commercio Chieti Pescara.

    from exchanges.pescara import fetcher, parser
    meta, entries = parser.parse_file(path)
"""

CODE = "PE"
NAME = "Borsa Merci di Pescara"
SLUG = "pescara"
SOURCE_URL = "https://www.chpe.camcom.it/pagina182556_listini-prezzi.html"
LICENSE = "Listini della Camera di Commercio Chieti Pescara, che ne riserva l'uso a chi e' autorizzato"
