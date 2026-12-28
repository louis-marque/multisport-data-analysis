"""Tests pour les statistiques generales multi-sports."""

from datetime import date

from classes.matches.match import Match
from classes.matches.match_league_of_legends import MatchLeagueOfLegends
from classes.people.team import Team
from classes.statistics.statistique_generale import StatistiqueGenerale


def test_statistique_generale_builds_generic_standings():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    gamma = Team("Gamma", "Football", sexe="H")
    matchs = [
        Match("m1", alpha, beta, 2, 0, date(2024, 1, 1)),
        Match("m2", alpha, gamma, 1, 1, date(2024, 1, 2)),
        Match("m3", beta, gamma, 0, 3, date(2024, 1, 3)),
    ]

    standings = StatistiqueGenerale.classement_depuis_matchs(matchs)

    assert [row["team"] for row in standings] == [gamma, alpha, beta]
    assert standings[0]["points"] == 4
    assert standings[0]["played"] == 2
    assert standings[0]["wins"] == 1
    assert standings[0]["draws"] == 1
    assert standings[0]["diff"] == 3


def test_statistique_generale_uses_custom_points_system():
    alpha = Team("Alpha", "Basketball", sexe="H")
    beta = Team("Beta", "Basketball", sexe="H")
    match = Match("m1", alpha, beta, 80, 75, date(2024, 1, 1))

    standings = StatistiqueGenerale.classement_depuis_matchs(
        [match],
        {"win": 1, "draw": 0, "loss": 0},
    )

    assert standings[0]["team"] == alpha
    assert standings[0]["points"] == 1
    assert standings[1]["points"] == 0


def test_statistique_generale_uses_match_specific_winner_logic():
    blue = Team("GX", "League of Legends", sexe="M", metadata={"abbreviation": "GX"})
    red = Team("MKOI", "League of Legends", sexe="M", metadata={"abbreviation": "MKOI"})
    match = MatchLeagueOfLegends(
        game_id="lol1",
        team_1=blue,
        team_2=red,
        score_team_1=16,
        score_team_2=15,
        date_match=date(2025, 1, 25),
        metadata={"winner": "MKOI"},
    )

    standings = StatistiqueGenerale.classement_depuis_matchs(
        [match], {"win": 1, "draw": 0, "loss": 0}
    )

    assert standings[0]["team"] == red
    assert standings[0]["wins"] == 1
    assert standings[1]["team"] == blue
    assert standings[1]["losses"] == 1


def test_statistique_generale_extracts_teams_from_matches():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    match = Match("m1", alpha, beta, 1, 0, date(2024, 1, 1))

    assert StatistiqueGenerale.equipes_depuis_matchs([match]) == {alpha, beta}


def test_statistique_generale_returns_points_only_ranking():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    match = Match("m1", alpha, beta, 1, 0, date(2024, 1, 1))

    assert StatistiqueGenerale.classement_points_depuis_matchs([match]) == [(alpha, 3), (beta, 0)]


def test_statistique_generale_basic_ratios():
    assert StatistiqueGenerale.moyenne(10, 4) == 2.5
    assert StatistiqueGenerale.pourcentage(2, 5) == 0.4
    assert StatistiqueGenerale.moyenne(10, 0) is None
    assert StatistiqueGenerale.pourcentage(2, 0) is None
