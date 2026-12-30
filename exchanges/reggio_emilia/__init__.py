"""Borsa Merci di Reggio Emilia, dai CSV del portale della Camera di commercio dell'Emilia
(``exchanges/portale``)."""

CODE = "RE"
NAME = "Borsa Merci di Reggio Emilia"
SLUG = "reggio-emilia"
BASE = "https://prezzi.emilia.camcom.it"
SOURCE_URL = BASE + "/ingrosso/reggio-emilia/"
LICENSE = "Listini pubblici della Camera di commercio dell'Emilia, citare la fonte"

# Categoria del portale -> sezione del sito.
CATEGORIES = dict.fromkeys(('27', '28', '29', '30', '39'), "reggio-emilia/alimentari-e-varie")

# Categoria -> inizio del percorso.
ROOTS = {
    "27": "Bovini e foraggi",
    "28": "Zangolato e Parmigiano Reggiano",
    "29": "Cereali, farine e proteici",
    "30": "Vini e mosti",
    "39": "Latte",
}

UNITS: dict[str, str] = {}
