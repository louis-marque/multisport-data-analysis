"""Configurations de chargement des joueurs.

Chaque dictionnaire de ce module decrit le fichier CSV source, les colonnes
utilisees et les metadata conservees par :class:`PlayerLoader`.

Notes
-----
value_maps : dict
    Tables de conversion de valeurs propres au dataset, par exemple
    ``{"sexe": {"Female": "F"}}``.
units : dict
    Unites a convertir avant de construire les objets, par exemple
    ``{"height": "feet_inches"}``.
"""

# =========================
# PLAYERS
# =========================

BASKETBALL_PLAYER_CONFIG = {
    "csv_path": "../data/basketball/player.csv",
    "columns": {
        "first_name": "first_name",
        "last_name": "last_name",
        "birthdate": "birthdate",
        "team": "team_id",
        "number": "jersey",
        "position": "position",
        "height": "height",
    },
    "metadata": {
        "weight": "weight",
    },
    "units": {
        "height": "feet_inches",
    },
}

FOOTBALL_EUROPEAN_LEAGUES_PLAYER_CONFIG = {
    "csv_path": "../data/football_european_leagues/player.csv",
    "columns": {
        "name": "player_name",
        "birthdate": "birthday",
        "height": "height",
    },
    "metadata": {
        "weight": "weight",
    },
}
TENNIS_ATP_PLAYER_CONFIG = {
    "csv_path": "../data/tennis/atp_players_2024.csv",
    "columns": {
        "first_name": "name_first",
        "last_name": "name_last",
        "birthdate": "dob",
        "country": "ioc",
        "height": "height",
    },
    "metadata": {
        "player_id": "player_id",
        "hand": "hand",
    },
}

TENNIS_WTA_PLAYER_CONFIG = {
    "csv_path": "../data/tennis/wta_players_2024.csv",
    "columns": {
        "first_name": "name_first",
        "last_name": "name_last",
        "birthdate": "dob",
        "country": "ioc",
        "height": "height",
    },
    "metadata": {
        "player_id": "player_id",
        "hand": "hand",
    },
}

LEAGUE_OF_LEGENDS_PLAYER_CONFIG = {
    "csv_path": "../data/league_of_legends/player.csv",
    "sport": "League of Legends",
    "entity_type": "player",
    "columns": {
        "first_name": "pseudo",
        "last_name": "name",
        "birth_date": "birthdate",
        "team": "team",
    },
    "metadata": {
        "country_of_birth": "country_of_birth",
        "role": "role",
    },
}

VOLLEYBALL_MEN_PLAYER_CONFIG = {
    "csv_path": "../data/volleyball/player_men.csv",
    "columns": {
        "name": "name",
        "country": "country_code",
        "birthdate": "birth_date",
        "height": "height",
    },
    "metadata": {
        "birth_place": "birth_place",
        "nickname": "nickname",
    },
}

VOLLEYBALL_WOMEN_PLAYER_CONFIG = {
    "csv_path": "../data/volleyball/player_women.csv",
    "columns": {
        "name": "name",
        "country": "country_code",
        "birthdate": "birth_date",
        "height": "height",
    },
    "metadata": {
        "birth_place": "birth_place",
        "nickname": "nickname",
    },
}

STARCRAFT_2_PLAYER_CONFIG = {
    "csv_path": "../data/starcraft_2/player.csv",
    "columns": {
        "name": "name",
        "country": "nationality",
        "birthdate": "birthdate",
        "team": "team",
    },
    "metadata": {
        "pseudo": "pseudo",
        "race": "race",
    },
}

FOOTBALL_CHAMPIONS_LEAGUE_PLAYER_CONFIG = {
    "csv_path": "../data/football_champions_league/player.csv",
    "columns": {
        "name": "player_name",
        "team": "club",
        "position": "position",
    },
    "metadata": {
        "assists": "assists",
        "corner_taken": "corner_taken",
        "offsides": "offsides",
        "dribbles": "dribbles",
        "total_attempts": "total_attempts",
        "on_target": "on_target",
        "off_target": "off_target",
        "blocked": "blocked",
        "balls_recoverd": "balls_recoverd",
        "tackles_won": "tackles_won",
        "tackles_lost": "tackles_lost",
        "clearance_attempted": "clearance_attempted",
        "fouls_committed": "fouls_committed",
        "fouls_suffered": "fouls_suffered",
        "red": "red",
        "yellow": "yellow",
        "pass_attempted": "pass_attempted",
        "pass_completed": "pass_completed",
        "cross_attempted": "cross_attempted",
        "cross_complted": "cross_complted",
        "freekicks_taken": "freekicks_taken",
        "match_played": "match_played",
        "saved": "saved",
        "conceded": "conceded",
        "saved_penalties": "saved_penalties",
        "cleansheets": "cleansheets",
        "punches_made": "punches made",
        "goals": "goals",
        "goals_right_foot": "goals_right_foot",
        "goals_left_foot": "goals_left_foot",
        "goals_headers": "goals_headers",
        "goals_others": "goals_others",
        "goals_inside_area": "goals_inside_area",
        "goals_outside_areas": "goals_outside_areas",
        "penalties": "penalties",
        "minutes_played": "minutes_played",
        "match_played_2": "match_played.1",
        "distance_covered": "distance_covered",
    },
}

COUNTER_STRIKE_2_PLAYER_CONFIG = {
    "csv_path": "../data/counter_strike_2/player.csv",
    "columns": {
        "name": "name",
        "country": "nationality",
        "birthdate": "birthdate",
        "team": "team",
        "position": "role",
    },
    "metadata": {
        "pseudo": "pseudo",
    },
}

CHESS_PLAYER_CONFIG = {
    "csv_path": "../data/chess/player.csv",
    "columns": {
        "name": "name",
        "country": "federation",
        "sexe": "gender",
    },
    "metadata": {
        "birth_year": "birth_year",
        "fide_title": "fide_title",
        "rating_standard": "rating_standard",
        "rating_rapid": "rating_rapid",
        "rating_blitz": "rating_blitz",
    },
    "value_maps": {
        "sexe": {
            "male": "H",
            "female": "F",
            "Male": "H",
            "Female": "F",
        },
    },
}

BADMINTON_PLAYER_CONFIG = {
    "csv_path": "../data/badminton/player.csv",
    "columns": {
        "name": "name",
        "country": "country",
    },
    "metadata": {
        "continent": "continent",
    },
}
