"""Borsa Merci di Parma, dai CSV del portale della Camera di commercio dell'Emilia
(``exchanges/portale``)."""

CODE = "PR"
NAME = "Borsa Merci di Parma"
SLUG = "parma"
BASE = "https://prezzi.emilia.camcom.it"
SOURCE_URL = BASE + "/ingrosso/parma/"
LICENSE = "Listini pubblici della Camera di commercio dell'Emilia, citare la fonte"

# Categoria del portale -> sezione del sito.
CATEGORIES = dict.fromkeys(('1', '2', '4', '5', '6', '7', '9', '10'), "parma/alimentari")

# Categoria -> inizio del percorso.
ROOTS = {
    "1": "Foraggi",
    "2": "Granaglie, farine e sottoprodotti",
    "4": "Formaggio",
    "5": "Siero di latte",
    "6": "Salumi",
    "7": "Derivati del pomodoro",
    "9": "Uve",
    "10": "Zangolato",
}

UNITS: dict[str, str] = {}
