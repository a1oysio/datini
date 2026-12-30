"""Prezzi all'ingrosso di Cuneo, dai CSV del portale della Camera di commercio
(``exchanges/portale``)."""

CODE = "CN"
NAME = "Prezzi all'ingrosso di Cuneo"
SLUG = "cuneo"
BASE = "https://www.cuneoprezzi.it"
SOURCE_URL = BASE + "/ingrosso/"
LICENSE = "Listini pubblici della Camera di commercio di Cuneo, citare la fonte"

# Categoria del portale -> sezione del sito.  Fuori: petroliferi, legna e piante, i
# prezzi annuali di San Martino e le copie dei listini CUN (suini e conigli).
CATEGORIES = {c: "alimentari" for c in (
    "8", "9", "10", "11", "13", "16", "21", "22", "26", "27", "28", "29",
    "35", "36", "37", "38", "39")} | {c: "zootecnia" for c in ("12", "14", "15")}

# Il percorso intero lo scrive aliases.py.
ROOTS: dict[str, str] = {}

# Le razze da macello: il nome sta sopra le testate, che sono uguali per tutte.
SECTIONS = {"14"}

# Unita' delle righe con la cella vuota.
UNITS = {"8": "EUR/t", "10": "EUR/kg"}
