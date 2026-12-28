"""Tests pour les modeles d'affichage des interfaces."""

from classes.people.player import Player
from classes.people.team import Team
from classes.people.team_basket import TeamBasket
from interface.view_models import (
    basketball_conference_standings,
    basketball_team_season_stats,
    competitions_for_team,
    group_sort_key,
    is_elimination_phase,
    object_name,
    phase_standing_sections,
    should_show_selection_standings,
    should_split_standings_by_group,
    teams_for_player,
)


class DummyCompetition:
    """Competition minimale pour tester les liens d'affichage."""

    name = "Competition test"
    sport = "Football"

    def __init__(self, equipes=None, matchs=None) -> None:
        """Initialise une competition factice."""
        self.equipes = equipes or set()
        self.matchs = matchs or []


class DummyPhase:
    """Phase minimale pour tester les options d'affichage."""

    name = "Phase test"
    sport = "Football"
    matchs = []

    def __init__(self, metadata=None) -> None:
        """Initialise une phase factice."""
        self.metadata = metadata or {}


class DummyEliminationPhase:
    """Phase factice reconnue comme elimination directe."""

    sport = "Football"


class DummyChessPhase:
    """Phase d'echecs traitee comme une phase eliminatoire."""

    sport = "chess"


class DummyBasketPhase:
    """Phase basket exposant un classement par conference."""

    sport = "basketball"

    def __init__(self, detailed=None) -> None:
        """Initialise les classements disponibles."""
        self.detailed = detailed

    def classement_par_conference_detaille(self):
        """Retourne le classement detaille si disponible."""
        return self.detailed


class DummyBasketFallbackPhase:
    """Phase basket exposant seulement un classement simple."""

    sport = "basketball"

    def __init__(self, fallback) -> None:
        """Initialise le classement simple."""
        self.fallback = fallback

    def classement_par_conference(self):
        """Retourne un classement simple par conference."""
        return self.fallback


def test_object_name_and_group_sort_key():
    player = Player(first_name="Ada", last_name="Lovelace")
    team = Team("Analysts", "Football", sexe="F")

    labels = ["Section 2", "RO16", "Journee 10", "Journee 2", "Finale"]

    assert object_name(player) == "Ada Lovelace"
    assert object_name(team) == "Analysts"
    assert sorted(labels, key=group_sort_key) == [
        "Journee 2",
        "Journee 10",
        "RO16",
        "Section 2",
        "Finale",
    ]


def test_phase_display_flags_for_groups_and_elimination():
    grouped_phase = DummyPhase(metadata={"groups": {"A": []}})
    staged_phase = DummyPhase(metadata={"display_by_stage": True})

    assert should_split_standings_by_group(grouped_phase, {"A": [], "B": []})
    assert not should_split_standings_by_group(grouped_phase, {"A": []})
    assert not should_split_standings_by_group(staged_phase, {"A": [], "B": []})
    assert not should_show_selection_standings(staged_phase)
    assert is_elimination_phase(DummyEliminationPhase())
    assert is_elimination_phase(DummyChessPhase())


def test_phase_standing_sections_returns_message_for_elimination_phase():
    sections = phase_standing_sections(DummyEliminationPhase())

    assert len(sections) == 1
    assert sections[0].rows is None
    assert "elimination directe" in sections[0].message


def test_basketball_conference_standings_uses_detailed_or_fallback_rows():
    team = Team("Bucks", "Basketball")
    detailed = {"East": [{"team": team, "points": 58}]}
    detailed_phase = DummyBasketPhase(detailed=detailed)
    fallback_phase = DummyBasketFallbackPhase(fallback={"West": [(team, 51)]})

    assert basketball_conference_standings(DummyPhase()) is None
    assert basketball_conference_standings(detailed_phase) == detailed
    assert basketball_conference_standings(fallback_phase)["West"][0]["team"] == team
    assert basketball_conference_standings(fallback_phase)["West"][0]["points"] == 51


def test_competitions_for_team_accepts_equivalent_basket_team():
    searched = TeamBasket("Boston Celtics", "Basketball", metadata={"team_id": "BOS"})
    loaded = Team("Celtics", "Basketball", metadata={"team_id": "BOS"})
    competition = DummyCompetition(equipes={loaded})

    assert competitions_for_team(searched, [competition]) == [competition]


def test_teams_for_player_returns_each_loaded_team_once():
    player = Player(first_name="Ada", last_name="Lovelace")
    team = Team("Analysts", "Football", players={player}, sexe="F")
    first_competition = DummyCompetition(equipes={team})
    second_competition = DummyCompetition(equipes={team})

    assert teams_for_player(player, [first_competition, second_competition]) == [team]


def test_basketball_team_season_stats_returns_empty_without_data():
    team = Team("No Stats", "Basketball")
    competition = DummyCompetition(matchs=[])

    assert basketball_team_season_stats(team, [competition]) == []
