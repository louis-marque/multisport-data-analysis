"""Tests pour la classe TeamBasket."""

from classes.matches.game_basket import GameBasket
from classes.people.team_basket import TeamBasket


STAT_KEYS = {
    "field_goals_made": "fgm",
    "field_goals_attempted": "fga",
    "three_points_made": "fg3m",
    "three_points_attempted": "fg3a",
    "free_throws_made": "ftm",
    "free_throws_attempted": "fta",
    "rebounds": "reb",
    "assists": "ast",
    "steals": "stl",
    "blocks": "blk",
    "turnovers": "tov",
    "personal_fouls": "pf",
}


def test_team_basket_calculates_season_statistics():
    celtics = TeamBasket(name="Boston Celtics", sport="Basketball", sexe="H")
    sixers = TeamBasket(name="Philadelphia 76ers", sport="Basketball", sexe="H")
    heat = TeamBasket(name="Miami Heat", sport="Basketball", sexe="H")
    matchs = [
        GameBasket(
            game_id="m1",
            team_1=celtics,
            team_2=sixers,
            score_team_1=126,
            score_team_2=117,
            metadata={
                "season": "2022-2023",
                "fgm_home": 46,
                "fga_home": 82,
                "fg3m_home": 12,
                "fg3a_home": 35,
                "ftm_home": 22,
                "fta_home": 28,
                "oreb_home": 6,
                "reb_home": 36,
                "ast_home": 24,
                "stl_home": 8,
                "blk_home": 3,
                "tov_home": 11,
                "pf_home": 24,
                "fga_away": 80,
                "fta_away": 28,
                "oreb_away": 4,
                "tov_away": 14,
            },
            stat_keys=STAT_KEYS,
        ),
        GameBasket(
            game_id="m2",
            team_1=heat,
            team_2=celtics,
            score_team_1=100,
            score_team_2=90,
            metadata={
                "season": "2022-2023",
                "fgm_away": 35,
                "fga_away": 80,
                "fg3m_away": 10,
                "fg3a_away": 25,
                "ftm_away": 10,
                "fta_away": 12,
                "oreb_away": 5,
                "reb_away": 40,
                "ast_away": 20,
                "stl_away": 5,
                "blk_away": 4,
                "tov_away": 13,
                "pf_away": 18,
                "fga_home": 75,
                "fta_home": 20,
                "oreb_home": 8,
                "tov_home": 12,
            },
            stat_keys=STAT_KEYS,
        ),
        GameBasket(
            game_id="m3",
            team_1=celtics,
            team_2=heat,
            score_team_1=120,
            score_team_2=110,
            metadata={"season": "2021-2022", "fg3m_home": 5, "fg3a_home": 10},
            stat_keys=STAT_KEYS,
        ),
    ]

    stats = celtics.statistiques_saison(matchs, saison="2022-2023")

    assert stats["games"] == 2
    assert stats["wins"] == 1
    assert stats["losses"] == 1
    assert stats["points"] == 216
    assert stats["points_per_game"] == 108
    assert stats["three_points_made"] == 22
    assert stats["three_points_attempted"] == 60
    assert stats["three_point_percentage"] == 0.367
    assert stats["possessions_per_game"] == 96.3
    assert stats["points_per_possession"] == 1.121
    assert stats["points_allowed_per_possession"] == 1.141
    assert stats["net_points_per_possession"] == -0.02
    assert stats["offensive_rating"] == 112.15
    assert stats["defensive_rating"] == 114.14
    assert stats["net_rating"] == -1.99
    assert stats["home_record"] == "1-0"
    assert stats["away_record"] == "0-1"
    assert celtics.pourcentage_3_points(matchs, "2022-2023") == 0.367
    assert celtics.bilan_saison(matchs, "2022-2023") == "1-1"
    assert celtics.bilan_domicile_exterieur(matchs, "2022-2023") == {
        "domicile": "1-0",
        "exterieur": "0-1",
    }


def test_team_basket_returns_none_without_attempts():
    celtics = TeamBasket(name="Boston Celtics", sport="Basketball", sexe="H")

    assert celtics.pourcentage_3_points([], "2022-2023") is None
    assert celtics.statistiques_saison([], "2022-2023")["points_per_game"] is None


def test_team_basket_matches_teams_loaded_separately():
    celtics_from_team_loader = TeamBasket(
        name="Boston Celtics",
        sport="Basketball",
        sexe="H",
        metadata={"team_id": 1610612738},
    )
    celtics_from_match_loader = TeamBasket(
        name="Boston Celtics",
        sport="Basketball",
        sexe="H",
        metadata={"team_id": 1610612738},
    )
    sixers = TeamBasket(name="Philadelphia 76ers", sport="Basketball", sexe="H")
    match = GameBasket(
        game_id="m1",
        team_1=celtics_from_match_loader,
        team_2=sixers,
        score_team_1=126,
        score_team_2=117,
        metadata={"season": "2022-2023", "fg3m_home": 12, "fg3a_home": 35},
        stat_keys=STAT_KEYS,
    )

    stats = celtics_from_team_loader.statistiques_saison([match], "2022-2023")

    assert stats["games"] == 1
    assert stats["wins"] == 1
    assert stats["points"] == 126
    assert stats["three_point_percentage"] == 0.343
