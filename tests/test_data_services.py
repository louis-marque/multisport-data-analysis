"""Tests pour les services de donnees des interfaces."""

from datetime import date

from classes.matches.match import Match
from classes.people.coach import Coach
from classes.people.player import Player
from classes.people.team import Team
from interface.data_services import (
    basketball_team_season_stats,
    build_standings,
    coach_names,
    group_matches_for_navigation,
    phase_standing_sections,
    player_names,
    search_loaded_objects,
    teams_from_matches,
)


class DummyCompetition:
    """Competition minimale pour tester les services d'interface."""

    name = "Championnat test"
    sport = "Football"
    phases = []

    def __init__(self, equipes=None, matchs=None) -> None:
        """Initialise une competition factice."""
        self.equipes = equipes or set()
        self.matchs = matchs or []


class DummyPhase:
    """Phase minimale pour tester les regroupements et classements."""

    name = "Groupes"
    sport = "Football"
    metadata = {"display_round_group": True}
    points_system = {"win": 3, "draw": 1, "loss": 0}

    def __init__(self, matchs) -> None:
        """Initialise une phase factice."""
        self.matchs = matchs


class FakeBasketTeam:
    """Equipe factice exposant les statistiques saison."""

    def statistiques_saison(self, matchs, saison=None):
        """Retourne une statistique minimale selon la saison."""
        return {"games": 1, "season": saison, "matchs": len(matchs)}


class FakeBasketMatch:
    """Match factice avec metadata de saison."""

    metadata = {"season": "2024"}


def test_build_standings_uses_shared_statistics():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    match = Match("m1", alpha, beta, 2, 1, date(2024, 1, 1))

    rows = build_standings([match])

    assert rows[0]["team"] == alpha
    assert rows[0]["points"] == 3
    assert rows[1]["team"] == beta


def test_group_matches_for_navigation_uses_stage_and_round():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    first = Match("m1", alpha, beta, 1, 0, date(2024, 1, 1), stage="1")
    second = Match("m2", beta, alpha, 0, 1, date(2024, 1, 2), metadata={"round": "Finale"})
    phase = DummyPhase([second, first])

    groups = group_matches_for_navigation(phase)

    assert list(groups) == ["Journee 1", "Finale"]
    assert teams_from_matches(groups["Journee 1"]) == {alpha, beta}


def test_phase_standing_sections_split_grouped_phase():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    gamma = Team("Gamma", "Football", sexe="H")
    first = Match("m1", alpha, beta, 1, 0, date(2024, 1, 1), stage="A")
    second = Match("m2", beta, gamma, 0, 1, date(2024, 1, 2), stage="B")
    phase = DummyPhase([first, second])

    sections = phase_standing_sections(phase)

    assert [section.title for section in sections] == ["A", "B"]
    assert sections[0].rows[0]["team"] == alpha
    assert sections[1].rows[0]["team"] == gamma


def test_search_loaded_objects_returns_business_objects():
    player = Player(first_name="Ada", last_name="Lovelace")
    team = Team("Analysts", "Football", players={player}, sexe="F")
    competition = DummyCompetition(equipes={team})

    results = search_loaded_objects("ada", [competition])

    assert len(results) == 1
    assert results[0].kind == "Joueur"
    assert results[0].obj == player


def test_coach_names_returns_names_or_empty_string():
    first = Coach(first_name="Pat", last_name="Coach")
    second = Coach(first_name="Alex", last_name="Staff")
    team = Team("Analysts", "Football", coachs={first, second}, sexe="F")
    empty_team = Team("No Staff", "Tennis", sexe="M")

    assert coach_names(team) == "Alex Staff, Pat Coach"
    assert coach_names(empty_team) == ""


def test_player_names_returns_names_or_empty_string():
    first = Player(first_name="Ada", last_name="Lovelace")
    second = Player(first_name="Grace", last_name="Hopper")
    team = Team("Analysts", "Football", players={first, second}, sexe="F")
    empty_team = Team("No Players", "Tennis", sexe="M")

    assert player_names(team) == "Ada Lovelace, Grace Hopper"
    assert player_names(empty_team) == ""


def test_basketball_team_season_stats_delegates_to_team():
    team = FakeBasketTeam()
    competition = DummyCompetition(matchs=[FakeBasketMatch()])

    rows = basketball_team_season_stats(team, [competition])

    assert rows[0].season == "2024"
    assert rows[0].stats["games"] == 1
