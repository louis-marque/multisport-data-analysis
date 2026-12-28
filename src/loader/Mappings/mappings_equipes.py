"""Configurations de chargement des equipes.

Chaque dictionnaire de ce module decrit le fichier CSV source, les colonnes
utilisees, les metadata conservees et les configurations de personnes liees.

Notes
-----
value_maps : dict
    Tables de conversion de valeurs propres au dataset avant construction des
    objets :class:`Team` ou :class:`NationalTeam`.
"""

from loader.Mappings.mappings_players import (
    BASKETBALL_PLAYER_CONFIG,
    LEAGUE_OF_LEGENDS_PLAYER_CONFIG,
    VOLLEYBALL_MEN_PLAYER_CONFIG,
    VOLLEYBALL_WOMEN_PLAYER_CONFIG,
    FOOTBALL_CHAMPIONS_LEAGUE_PLAYER_CONFIG,
    COUNTER_STRIKE_2_PLAYER_CONFIG,
)

from loader.Mappings.mappings_coach import (
    LEAGUE_OF_LEGENDS_COACH_CONFIG,
    VOLLEYBALL_MEN_COACH_CONFIG,
    VOLLEYBALL_WOMEN_COACH_CONFIG,
    COUNTER_STRIKE_2_COACH_CONFIG,
)


BASKETBALL_EQUIPE_CONFIG = {
    "csv_path": "../data/basketball/team.csv",
    "team_type": "basketball",
    "columns": {
        "name": "full_name",
        "link_key_csv": "id",
        "link_key_people": "team",
        "city": "city",
    },
    "metadata": {
        "team_id": "id",
        "abbreviation": "abbreviation",
        "nickname": "nickname",
        "state": "state",
    },
    "player_config": BASKETBALL_PLAYER_CONFIG,
    "coach_config": None,
    "sport": "Basketball",
    "entity_type": "team",
}

FOOTBALL_EUROPEAN_LEAGUES_EQUIPE_CONFIG = {
    "csv_path": "../data/football_european_leagues/team.csv",
    "columns": {
        "name": "team_long_name",
        "link_key_csv": "team_api_id",
        "link_key_people": "team",
    },
    "metadata": {
        "team_api_id": "team_api_id",
        "short_name": "team_short_name",
    },
    "player_config": None,
    "coach_config": None,
    "sport": "Football",
    "entity_type": "team",
}

LEAGUE_OF_LEGENDS_EQUIPE_CONFIG = {
    "csv_path": "../data/league_of_legends/team.csv",
    "sport": "League of Legends",
    "entity_type": "team",
    "columns": {
        "name": "team",
        "link_key_csv": "team",
        "link_key_people": "team",
    },
    "metadata": {
        "abbreviation": "team_abbreviation",
        "location": "location",
        "region": "region",
    },
    "player_config": LEAGUE_OF_LEGENDS_PLAYER_CONFIG,
    "coach_config": LEAGUE_OF_LEGENDS_COACH_CONFIG,
}

VOLLEYBALL_MEN_EQUIPE_CONFIG = {
    "csv_path": "../data/volleyball/country.csv",
    "columns": {
        "code": "code",
        "name": "country",
        "name_long": "country_long",
        "link_key_csv": "code",
        "link_key_people": "country",
    },
    "metadata": {},
    "player_config": VOLLEYBALL_MEN_PLAYER_CONFIG,
    "coach_config": VOLLEYBALL_MEN_COACH_CONFIG,
    "sport": "Volleyball",
    "entity_type": "national_team",
}

VOLLEYBALL_WOMEN_EQUIPE_CONFIG = {
    "csv_path": "../data/volleyball/country.csv",
    "columns": {
        "code": "code",
        "name": "country",
        "name_long": "country_long",
        "link_key_csv": "code",
        "link_key_people": "country",
    },
    "metadata": {},
    "player_config": VOLLEYBALL_WOMEN_PLAYER_CONFIG,
    "coach_config": VOLLEYBALL_WOMEN_COACH_CONFIG,
    "sport": "Volleyball",
    "entity_type": "national_team",
}

FOOTBALL_CHAMPIONS_LEAGUE_EQUIPE_CONFIG = {
    "csv_path": "../data/football_champions_league/team.csv",
    "columns": {
        "name": "full_name",
        "link_key_csv": "short_name",
        "link_key_people": "team",
        "country": "country",
        "city": "city",
    },
    "metadata": {
        "short_name": "short_name",
        "year_founded": "year_founded",
        "league": "league",
    },
    "player_config": FOOTBALL_CHAMPIONS_LEAGUE_PLAYER_CONFIG,
    "coach_config": None,
    "sport": "Football",
    "entity_type": "team",
}

COUNTER_STRIKE_2_EQUIPE_CONFIG = {
    "csv_path": "../data/counter_strike_2/team.csv",
    "columns": {
        "name": "team",
        "link_key_csv": "team",
        "link_key_people": "team",
        "country": "location",
    },
    "metadata": {
        "abbreviation": "team_abbreviation",
        "region": "region",
    },
    "player_config": COUNTER_STRIKE_2_PLAYER_CONFIG,
    "coach_config": COUNTER_STRIKE_2_COACH_CONFIG,
    "sport": "Counter-Strike 2",
    "entity_type": "team",
}
