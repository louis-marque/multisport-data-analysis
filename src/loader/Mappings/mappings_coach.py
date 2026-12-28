"""Configurations de chargement des coachs.

Chaque dictionnaire de ce module decrit le fichier CSV source, les colonnes
utilisees et les metadata conservees par :class:`CoachLoader`.

Notes
-----
value_maps : dict
    Tables de conversion de valeurs propres au dataset, par exemple
    ``{"sexe": {"Female": "F"}}``.
"""

# =========================
# COACHS
# =========================

LEAGUE_OF_LEGENDS_COACH_CONFIG = {
    "csv_path": "../data/league_of_legends/coach.csv",
    "sport": "League of Legends",
    "entity_type": "coach",
    "columns": {
        "name": "name",
        "birthdate": "birthdate",
        "country": "country_of_birth",
        "role": "role",
        "team": "team",
    },
    "metadata": {
        "pseudo": "pseudo",
        "country_of_birth": "country_of_birth",
    },
}

VOLLEYBALL_MEN_COACH_CONFIG = {
    "csv_path": "../data/volleyball/coach_men.csv",
    "columns": {
        "name": "name",
        "birthdate": "birth_date",
        "sexe": "gender",
        "country": "country_code",
        "role": "function",
    },
    "metadata": {},
    "value_maps": {
        "sexe": {
            "male": "H",
            "female": "F",
            "Male": "H",
            "Female": "F",
        },
    },
}

VOLLEYBALL_WOMEN_COACH_CONFIG = {
    "csv_path": "../data/volleyball/coach_women.csv",
    "columns": {
        "name": "name",
        "birthdate": "birth_date",
        "sexe": "gender",
        "country": "country_code",
        "role": "function",
    },
    "metadata": {},
    "value_maps": {
        "sexe": {
            "male": "H",
            "female": "F",
            "Male": "H",
            "Female": "F",
        },
    },
}

COUNTER_STRIKE_2_COACH_CONFIG = {
    "csv_path": "../data/counter_strike_2/coach.csv",
    "columns": {
        "name": "name",
        "birthdate": "birthdate",
        "country": "nationality",
        "team": "team",
    },
    "metadata": {
        "pseudo": "pseudo",
    },
}
