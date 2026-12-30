"""Borsa Merci di Piacenza, dai CSV del portale della Camera di commercio dell'Emilia
(``exchanges/portale``)."""

CODE = "PC"
NAME = "Borsa Merci di Piacenza"
SLUG = "piacenza"
BASE = "https://prezzi.emilia.camcom.it"
SOURCE_URL = BASE + "/ingrosso/piacenza/"
LICENSE = "Listini pubblici della Camera di commercio dell'Emilia, citare la fonte"

# Categoria del portale -> sezione del sito.
CATEGORIES = dict.fromkeys(('11', '12', '13', '14', '15', '18', '19', '20', '32'), "piacenza/alimentari-varie")

# Categoria -> inizio del percorso.
ROOTS = {
    "11": "Cereali e cascami",
    "12": "Latticini",
    "13": "Foraggi",
    "14": "Bestiame",
    "15": "Ortaggi",
    "18": "Farine",
    "19": "Pioppi",
    "20": "Vini",
    "32": "Uve",
}

# La valle delle uve e "da allevamento" / "da macello" stanno sopra le testate.
SECTIONS = {"14", "32"}

UNITS: dict[str, str] = {}
