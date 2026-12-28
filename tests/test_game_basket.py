"""Tests pour la classe GameBasket."""

from datetime import date

import pytest

from classes.matches.game_basket import GameBasket
from classes.people.team import Team


BASKET_STAT_KEYS = {
    "field_goals_made": "fgm",
    "field_goals_attempted": "fga",
    "field_goal_percentage": "fg_pct",
    "free_throws_attempted": "fta",
    "offensive_rebounds": "oreb",
    "rebounds": "reb",
    "assists": "ast",
    "turnovers": "tov",
}


def test_game_basket_exposes_team_statistics():
    home = Team(name="Boston Celtics", sport="Basketball", sexe="H")
    away = Team(name="Philadelphia 76ers", sport="Basketball", sexe="H")
    game = GameBasket(
        game_id="22200001",
        team_1=home,
        team_2=away,
        score_team_1=126,
        score_team_2=117,
        date_match=date(2022, 10, 18),
        stage="regular_season",
        metadata={
            "fgm_home": 46,
            "fga_home": 82,
            "fg_pct_home": 0.561,
            "fta_home": 28,
            "oreb_home": 6,
            "ast_home": 24,
            "reb_home": 36,
            "tov_home": 11,
            "fgm_away": 40,
            "fga_away": 80,
            "fg_pct_away": 0.5,
            "fta_away": 28,
            "oreb_away": 4,
            "ast_away": 16,
            "reb_away": 31,
            "tov_away": 14,
            "minutes": 240,
        },
        stat_keys=BASKET_STAT_KEYS,
    )

    home_stats = game.stats_equipe(home)
    away_stats = game.stats_equipe(away)

    assert home_stats["points"] == 126
    assert home_stats["field_goals_made"] == 46
    assert home_stats["field_goal_percentage"] == 0.561
    assert away_stats["assists"] == 16
    assert game.ecart_score() == 9
    assert game.difference_rebonds() == 5
    assert game.difference_passes() == 8
    assert game.ratio_assists_turnovers(home) == 2.18
    assert home_stats["estimated_possessions"] == 99.32
    assert home_stats["points_per_possession"] == 1.269
    assert home_stats["points_allowed_per_possession"] == 1.143
    assert home_stats["net_points_per_possession"] == 0.126
    assert home_stats["offensive_rating"] == 126.86
    assert home_stats["defensive_rating"] == 114.35
    assert home_stats["net_rating"] == 12.51
    assert game.pace_estime() == 100.82


def test_game_basket_uses_home_win_metadata_when_available():
    home = Team(name="Home", sport="Basketball", sexe="H")
    away = Team(name="Away", sport="Basketball", sexe="H")
    game = GameBasket(
        game_id="m1",
        team_1=home,
        team_2=away,
        score_team_1=100,
        score_team_2=90,
        metadata={"home_team_wins": 0},
        stat_keys=BASKET_STAT_KEYS,
    )

    assert game.vainqueur_domicile() is False


def test_game_basket_rejects_unknown_team():
    home = Team(name="Home", sport="Basketball", sexe="H")
    away = Team(name="Away", sport="Basketball", sexe="H")
    other = Team(name="Other", sport="Basketball", sexe="H")
    game = GameBasket("m1", home, away, 100, 90, stat_keys=BASKET_STAT_KEYS)

    with pytest.raises(ValueError):
        game.stats_equipe(other)


def test_game_basket_to_dict_contains_basketball_stats():
    home = Team(name="Home", sport="Basketball", sexe="H")
    away = Team(name="Away", sport="Basketball", sexe="H")
    game = GameBasket(
        game_id="m1",
        team_1=home,
        team_2=away,
        score_team_1=100,
        score_team_2=90,
        metadata={"reb_home": 40, "reb_away": 35, "ast_home": 20, "ast_away": 15},
        stat_keys=BASKET_STAT_KEYS,
    )

    data = game.to_dict()

    assert data["basketball_stats"]["point_margin"] == 10
    assert data["basketball_stats"]["home"]["rebounds"] == 40
    assert data["basketball_stats"]["rebound_difference"] == 5
