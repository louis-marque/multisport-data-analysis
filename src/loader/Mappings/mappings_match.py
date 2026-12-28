"""Configurations de chargement des matchs.

Chaque dictionnaire de ce module decrit les colonnes utiles a :class:`MatchLoader`
et le lien vers les configurations d'equipes ou de participants.
"""

from loader.Mappings.mappings_equipes import (
    BASKETBALL_EQUIPE_CONFIG,
    FOOTBALL_EUROPEAN_LEAGUES_EQUIPE_CONFIG,
    LEAGUE_OF_LEGENDS_EQUIPE_CONFIG,
    VOLLEYBALL_MEN_EQUIPE_CONFIG,
    VOLLEYBALL_WOMEN_EQUIPE_CONFIG,
    FOOTBALL_CHAMPIONS_LEAGUE_EQUIPE_CONFIG,
    COUNTER_STRIKE_2_EQUIPE_CONFIG,
)
from loader.Mappings.mappings_players import (
    BADMINTON_PLAYER_CONFIG,
    CHESS_PLAYER_CONFIG,
    STARCRAFT_2_PLAYER_CONFIG,
    TENNIS_ATP_PLAYER_CONFIG,
    TENNIS_WTA_PLAYER_CONFIG,
)


BASKETBALL_MATCH_CONFIG = {
    "csv_path": "../data/basketball/game.csv",
    "match_type": "basketball",
    "columns": {
        "source_reference": "game_id",
        "team_1": "team_id_home",
        "team_2": "team_id_away",
        "score_team_1": "pts_home",
        "score_team_2": "pts_away",
        "date_match": "game_date",
        "link_key_team": "team_id",
    },
    "metadata": {
        "season": "season",
        "season_type": "season_type",
        "minutes": "min",
        "fgm_home": "fgm_home",
        "fga_home": "fga_home",
        "fg_pct_home": "fg_pct_home",
        "fg3m_home": "fg3m_home",
        "fg3a_home": "fg3a_home",
        "fg3_pct_home": "fg3_pct_home",
        "ftm_home": "ftm_home",
        "fta_home": "fta_home",
        "ft_pct_home": "ft_pct_home",
        "oreb_home": "oreb_home",
        "dreb_home": "dreb_home",
        "reb_home": "reb_home",
        "ast_home": "ast_home",
        "stl_home": "stl_home",
        "blk_home": "blk_home",
        "tov_home": "tov_home",
        "pf_home": "pf_home",
        "fgm_away": "fgm_away",
        "fga_away": "fga_away",
        "fg_pct_away": "fg_pct_away",
        "fg3m_away": "fg3m_away",
        "fg3a_away": "fg3a_away",
        "fg3_pct_away": "fg3_pct_away",
        "ftm_away": "ftm_away",
        "fta_away": "fta_away",
        "ft_pct_away": "ft_pct_away",
        "oreb_away": "oreb_away",
        "dreb_away": "dreb_away",
        "reb_away": "reb_away",
        "ast_away": "ast_away",
        "stl_away": "stl_away",
        "blk_away": "blk_away",
        "tov_away": "tov_away",
        "pf_away": "pf_away",
    },
    "stat_keys": {
        "field_goals_made": "fgm",
        "field_goals_attempted": "fga",
        "field_goal_percentage": "fg_pct",
        "three_points_made": "fg3m",
        "three_points_attempted": "fg3a",
        "three_point_percentage": "fg3_pct",
        "free_throws_made": "ftm",
        "free_throws_attempted": "fta",
        "free_throw_percentage": "ft_pct",
        "offensive_rebounds": "oreb",
        "defensive_rebounds": "dreb",
        "rebounds": "reb",
        "assists": "ast",
        "steals": "stl",
        "blocks": "blk",
        "turnovers": "tov",
        "personal_fouls": "pf",
    },
    "equipe_config": BASKETBALL_EQUIPE_CONFIG,
    "infer_stage_from_game_id": True,
}

FOOTBALL_EUROPEAN_LEAGUES_MATCH_CONFIG = {
    "csv_path": "../data/football_european_leagues/match.csv",
    "columns": {
        "team_1": "home_team_api_id",
        "team_2": "away_team_api_id",
        "score_team_1": "home_team_goal",
        "score_team_2": "away_team_goal",
        "date_match": "date",
        "stage": "stage",
        "link_key_team": "team_api_id",
    },
    "metadata": {
        "season": "season",
        "league_id": "league_id",
        "country_id": "country_id",
    },
    "metadata_lookups": {
        "league_name": {
            "csv_path": "../data/football_european_leagues/league.csv",
            "source_column": "league_id",
            "lookup_key": "id",
            "lookup_value": "name",
        },
    },
    "equipe_config": FOOTBALL_EUROPEAN_LEAGUES_EQUIPE_CONFIG,
}

LEAGUE_OF_LEGENDS_MATCH_CONFIG = {
    "csv_path": "../data/league_of_legends/match.csv",
    "match_type": "league_of_legends",
    "columns": {
        "team_1": "team_blue",
        "team_2": "team_red",
        "score_team_1": "kills_team_blue",
        "score_team_2": "kills_team_red",
        "date_match": "date",
        "stage": "week",
        "link_key_team": "abbreviation",
    },
    "metadata": {
        "winner": "winner",
        "patch": "patch",
        "week": "week",
        "day": "day",
        "time": "time",
        "gold_team_blue": "gold_team_blue",
        "gold_team_red": "gold_team_red",
        "turrets_team_blue": "turrets_team_blue",
        "turrets_team_red": "turrets_team_red",
        "dragons_team_blue": "dragons_team_blue",
        "dragons_team_red": "dragons_team_red",
        "barons_team_blue": "barons_team_blue",
        "barons_team_red": "barons_team_red",
    },
    "equipe_config": LEAGUE_OF_LEGENDS_EQUIPE_CONFIG,
}

VOLLEYBALL_MEN_MATCH_CONFIG = {
    "csv_path": "../data/volleyball/match_men.csv",
    "columns": {
        "team_1": "country_code_1",
        "team_2": "country_code_2",
        "score_team_1": "set_country_1",
        "score_team_2": "set_country_2",
        "date_match": "date",
        "stage": "stage",
        "link_key_team": "code",
    },
    "metadata": {},
    "equipe_config": VOLLEYBALL_MEN_EQUIPE_CONFIG,
}

VOLLEYBALL_WOMEN_MATCH_CONFIG = {
    "csv_path": "../data/volleyball/match_women.csv",
    "columns": {
        "team_1": "country_1",
        "team_2": "country_2",
        "score_team_1": "set_country_1",
        "score_team_2": "set_country_2",
        "date_match": "date",
        "stage": "stage",
        "link_key_team": "name",
    },
    "metadata": {
        "points_team_1": "score_country_1",
        "points_team_2": "score_country_2",
    },
    "equipe_config": VOLLEYBALL_WOMEN_EQUIPE_CONFIG,
}

FOOTBALL_CHAMPIONS_LEAGUE_MATCH_CONFIG = {
    "csv_path": "../data/football_champions_league/match.csv",
    "columns": {
        "team_1": "team_home",
        "team_2": "team_away",
        "score_team_1": "score_team_home",
        "score_team_2": "score_team_away",
        "date_match": "date",
        "stage": "phase",
        "link_key_team": "short_name",
    },
    "metadata": {
        "round": "round",
        "matchday": "matchday",
        "group": "group",
    },
    "equipe_config": FOOTBALL_CHAMPIONS_LEAGUE_EQUIPE_CONFIG,
}

COUNTER_STRIKE_2_MATCH_CONFIG = {
    "csv_path": "../data/counter_strike_2/match.csv",
    "sport": "Counter-Strike 2",
    "sexe": "M",
    "columns": {
        "team_1": "team_1",
        "team_2": "team_2",
        "score_team_1": "score_team_1",
        "score_team_2": "score_team_2",
        "date_match": "date",
        "stage": "stage",
        "link_key_team": "name",
    },
    "metadata": {
        "event": "event",
        "round": "round",
        "best_of": "best_of",
    },
    "equipe_config": COUNTER_STRIKE_2_EQUIPE_CONFIG,
    "generate_missing_teams": True,
}

CHESS_MATCH_CONFIG = {
    "csv_path": "../data/chess/match.csv",
    "sport": "Chess",
    "sexe": "M",
    "columns": {
        "team_1": "player_1",
        "team_2": "player_2",
        "score_team_1": "score_player_1",
        "score_team_2": "score_player_2",
        "stage": "round",
        "link_key_team": "name",
    },
    "metadata": {
        "round": "round",
        "section": "section",
        "seed_player_1": "seed_player_1",
        "seed_player_2": "seed_player_2",
    },
    "participant_config": CHESS_PLAYER_CONFIG,
}

BADMINTON_MATCH_CONFIG = {
    "csv_path": "../data/badminton/match.csv",
    "sport": "Badminton",
    "sexe": "M",
    "columns": {
        "team_1": "player_1",
        "team_2": "player_2",
        "date_match": "date",
        "stage": "round",
        "score_columns": ["game_1_score", "game_2_score", "game_3_score"],
        "link_key_team": "name",
    },
    "metadata": {
        "tournament": "tournament",
        "city": "city",
        "country": "country",
        "tournament_type": "tournament_type",
        "winner": "winner",
    },
    "participant_config": BADMINTON_PLAYER_CONFIG,
    "score_mode": "game_scores",
}

STARCRAFT_2_MATCH_CONFIG = {
    "csv_path": "../data/starcraft_2/match.csv",
    "sport": "StarCraft 2",
    "sexe": "M",
    "columns": {
        "team_1": "player_1",
        "team_2": "player_2",
        "score_team_1": "score_player_1",
        "score_team_2": "score_player_2",
        "date_match": "date",
        "stage": "round",
        "link_key_team": "pseudo",
    },
    "metadata": {
        "group": "group",
        "best_of": "best_of",
    },
    "participant_config": STARCRAFT_2_PLAYER_CONFIG,
}

TENNIS_ATP_MATCH_CONFIG = {
    "csv_path": "../data/tennis/atp_matches_2024.csv",
    "sport": "Tennis",
    "sexe": "H",
    "columns": {
        "team_1": "winner_id",
        "team_2": "loser_id",
        "date_match": "tourney_date",
        "stage": "round",
        "score": "score",
        "link_key_team": "player_id",
    },
    "metadata": {
        "tourney_id": "tourney_id",
        "tourney_name": "tourney_name",
        "surface": "surface",
        "draw_size": "draw_size",
        "tourney_level": "tourney_level",
        "round": "round",
        "best_of": "best_of",
        "minutes": "minutes",
    },
    "participant_config": TENNIS_ATP_PLAYER_CONFIG,
    "score_mode": "tennis_score",
}

TENNIS_WTA_MATCH_CONFIG = {
    "csv_path": "../data/tennis/wta_matches_2024.csv",
    "sport": "Tennis",
    "sexe": "F",
    "columns": {
        "team_1": "winner_id",
        "team_2": "loser_id",
        "date_match": "tourney_date",
        "stage": "round",
        "score": "score",
        "link_key_team": "player_id",
    },
    "metadata": {
        "tourney_id": "tourney_id",
        "tourney_name": "tourney_name",
        "surface": "surface",
        "draw_size": "draw_size",
        "tourney_level": "tourney_level",
        "round": "round",
        "best_of": "best_of",
        "minutes": "minutes",
    },
    "participant_config": TENNIS_WTA_PLAYER_CONFIG,
    "score_mode": "tennis_score",
}
