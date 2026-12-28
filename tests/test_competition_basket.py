"""Tests pour la classe CompetitionBasket."""

from datetime import date

from classes.competitions.competition_basket import CompetitionBasket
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
    "turnovers": "tov",
}


def _game(game_id, home, away, home_score, away_score, metadata):
    return GameBasket(
        game_id=game_id,
        team_1=home,
        team_2=away,
        score_team_1=home_score,
        score_team_2=away_score,
        date_match=date(2024, 1, int(game_id[-1])),
        metadata=metadata,
        stat_keys=STAT_KEYS,
    )


def test_competition_basket_builds_home_and_away_standings():
    celtics = TeamBasket(name="Boston Celtics", sport="Basketball", sexe="H")
    lakers = TeamBasket(name="Los Angeles Lakers", sport="Basketball", sexe="H")
    heat = TeamBasket(name="Miami Heat", sport="Basketball", sexe="H")
    matchs = {
        _game(
            "m1",
            celtics,
            lakers,
            120,
            100,
            {
                "fga_home": 80,
                "fta_home": 20,
                "oreb_home": 5,
                "tov_home": 10,
                "fg3m_home": 12,
                "fg3a_home": 30,
                "fga_away": 82,
                "fta_away": 18,
                "oreb_away": 4,
                "tov_away": 12,
                "fg3m_away": 8,
                "fg3a_away": 25,
            },
        ),
        _game(
            "m2",
            heat,
            celtics,
            90,
            110,
            {
                "fga_home": 78,
                "fta_home": 15,
                "oreb_home": 6,
                "tov_home": 14,
                "fg3m_home": 7,
                "fg3a_home": 20,
                "fga_away": 75,
                "fta_away": 25,
                "oreb_away": 7,
                "tov_away": 9,
                "fg3m_away": 10,
                "fg3a_away": 25,
            },
        ),
        _game(
            "m3",
            lakers,
            heat,
            105,
            95,
            {
                "fga_home": 85,
                "fta_home": 16,
                "oreb_home": 9,
                "tov_home": 11,
                "fg3m_home": 9,
                "fg3a_home": 30,
                "fga_away": 79,
                "fta_away": 14,
                "oreb_away": 8,
                "tov_away": 15,
                "fg3m_away": 6,
                "fg3a_away": 20,
            },
        ),
    }
    competition = CompetitionBasket(
        name="NBA Test",
        sport="Basketball",
        equipes={celtics, lakers, heat},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 3),
        matchs=matchs,
        sexe="H",
    )

    home_standings = competition.classement_domicile()
    away_standings = competition.classement_exterieur()
    general = competition.classement_basket()
    conferences = competition.classement_par_conference()

    assert home_standings[0]["team"] in {celtics, lakers}
    assert home_standings[0]["wins"] == 1
    assert away_standings[0]["team"] == celtics
    assert away_standings[0]["wins"] == 1
    assert general[0]["team"] == celtics
    assert general[0]["played"] == 2
    assert general[0]["wins"] == 2
    assert general[0]["three_point_percentage"] == 0.4
    assert general[0]["points_per_possession"] == 1.265
    assert general[0]["points_allowed_per_possession"] == 0.997
    assert general[0]["net_points_per_possession"] == 0.268
    assert general[0]["offensive_rating"] == 126.51
    assert general[0]["defensive_rating"] == 99.73
    assert general[0]["net_rating"] == 26.78
    assert set(conferences) == {"East", "West"}
    assert conferences["East"][0]["team"] == celtics
    assert conferences["West"][0]["team"] == lakers


def test_competition_basket_returns_competition_summary():
    celtics = TeamBasket(name="Boston Celtics", sport="Basketball", sexe="H")
    lakers = TeamBasket(name="Los Angeles Lakers", sport="Basketball", sexe="H")
    match = _game(
        "m1",
        celtics,
        lakers,
        120,
        100,
        {
            "fga_home": 80,
            "fta_home": 20,
            "oreb_home": 5,
            "tov_home": 10,
            "fg3m_home": 12,
            "fg3a_home": 30,
            "fga_away": 82,
            "fta_away": 18,
            "oreb_away": 4,
            "tov_away": 12,
            "fg3m_away": 8,
            "fg3a_away": 25,
        },
    )
    competition = CompetitionBasket(
        name="NBA Test",
        sport="Basketball",
        equipes={celtics, lakers},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 1),
        matchs={match},
        sexe="H",
    )

    summary = competition.statistiques_competition()

    assert summary["matchs"] == 1
    assert summary["points_par_match"] == 220
    assert summary["meilleure_attaque"]["team"] == celtics
    assert summary["meilleure_defense"]["team"] == celtics
    assert summary["meilleur_net_rating"]["team"] == celtics
    assert summary["meilleur_differentiel_points_par_possession"]["team"] == celtics
    assert summary["meilleur_pourcentage_3_points"]["team"] == celtics
