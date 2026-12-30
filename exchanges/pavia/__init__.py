"""Prezzi all'ingrosso di Pavia: le sale di Mortara, Pavia, Voghera e Broni, dai CSV del
portale della Camera di Commercio di Cremona - Mantova - Pavia (``exchanges/portale``)."""

CODE = "PV"
NAME = "Borse Merci di Pavia"
SLUG = "pavia"
BASE = "https://www.paviaprezzi.it"
SOURCE_URL = BASE + "/ingrosso/"
LICENSE = "Listini pubblici della Camera di Commercio di Cremona - Mantova - Pavia, citare la fonte"

# Categoria del portale -> sezione del sito.
CATEGORIES = {
    "27": "broni",          # vini
    "28": "mortara",        # risoni e cereali
    "29": "pavia",          # cereali, fino all'ottobre 2025
    "32": "pavia",          # bestiame, fino al 2010
    "33": "pavia",          # pioppelle, piante in piedi e tronchi
    "37": "voghera",        # cereali, fino all'ottobre 2025
    "38": "voghera",        # bestiame
    "40": "pavia-voghera",  # cereali, dall'ottobre 2025
    "36": "sede-centrale",  # uve, fino al 2019
    "39": "sede-centrale",  # uve
}

# Categoria -> inizio del percorso: la piazza, e il listino quando i titoli dei gruppi
# ("Limousine", "Tronchi") da soli non dicono di che cosa si parla.
ROOTS = {
    "27": "Broni",
    "28": "Mortara",
    "29": "Pavia",
    "32": "Pavia > Bestiame",
    "33": "Pavia > Pioppi",
    "36": "Uve",
    "37": "Voghera",
    "38": "Voghera > Bestiame",
    "39": "Uve",
    "40": "Pavia-Voghera",
}

# Unita' delle categorie che non la scrivono ne' nel titolo ne' nei gruppi.
UNITS = {"40": "EUR/t"}
