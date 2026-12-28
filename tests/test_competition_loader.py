"""Tests d'integration des chargeurs de competitions."""

import pytest

from loader.Mappings.mappings_competition import (
    BADMINTON_COMPETITION_CONFIG,
    BASKETBALL_COMPETITION_CONFIG,
    CHESS_COMPETITION_CONFIG,
    COUNTER_STRIKE_2_COMPETITION_CONFIG,
    FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG,
    FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG,
    LEAGUE_OF_LEGENDS_COMPETITION_CONFIG,
    STARCRAFT_2_COMPETITION_CONFIG,
    TENNIS_ATP_COMPETITION_CONFIG,
    TENNIS_WTA_COMPETITION_CONFIG,
    VOLLEYBALL_MEN_COMPETITION_CONFIG,
)
from loader.loaders_propres.competitions_loader import CompetitionLoader
from classes.competitions.competition_basket import CompetitionBasket
from classes.phases.phase import Phase
from classes.competitions.tournoi import Tournoi


@pytest.mark.parametrize(
    "config, expected_min_competitions",
    [
        (BASKETBALL_COMPETITION_CONFIG, 1),
        (FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG, 80),
        (FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG, 1),
        (LEAGUE_OF_LEGENDS_COMPETITION_CONFIG, 1),
        (VOLLEYBALL_MEN_COMPETITION_CONFIG, 1),
        (COUNTER_STRIKE_2_COMPETITION_CONFIG, 1),
        (CHESS_COMPETITION_CONFIG, 1),
        (BADMINTON_COMPETITION_CONFIG, 1),
        (STARCRAFT_2_COMPETITION_CONFIG, 1),
        (TENNIS_ATP_COMPETITION_CONFIG, 1),
        (TENNIS_WTA_COMPETITION_CONFIG, 1),
    ],
)
def test_load_competitions(config, expected_min_competitions):
    competitions = CompetitionLoader(config).load_competitions()

    assert len(competitions) >= expected_min_competitions
    assert all(isinstance(competition, Tournoi) for competition in competitions)
    assert all(competition.matchs for competition in competitions)
    assert all(competition.equipes for competition in competitions)
    assert all(competition.phases for competition in competitions)
    assert all(
        isinstance(phase, Phase) for competition in competitions for phase in competition.phases
    )


def test_chess_competition_sections_and_final_phase():
    competition = CompetitionLoader(CHESS_COMPETITION_CONFIG).load()

    phase_names = [phase.name for phase in competition.phases]

    assert phase_names == ["Sections qualificatives", "Phase finale"]
    assert competition.phases[0].metadata["display_section"] is True
    assert len(competition.phases[0].metadata["groups"]) == 16
    assert competition.phases[0].metadata["groups"][0] == "Section 1"


def test_basketball_loader_uses_competition_basket():
    competitions = CompetitionLoader(BASKETBALL_COMPETITION_CONFIG).load_competitions()

    assert competitions
    assert all(isinstance(competition, CompetitionBasket) for competition in competitions)
    assert competitions[0].classement_domicile()
    assert competitions[0].classement_exterieur()


def test_starcraft_competition_has_group_rounds_and_final_phase():
    competition = CompetitionLoader(STARCRAFT_2_COMPETITION_CONFIG).load()

    group_phase, final_phase = competition.phases

    assert group_phase.name == "Phase de groupes"
    assert final_phase.name == "Phase finale"
    assert group_phase.metadata["display_round_group"] is True
    assert group_phase.metadata["groups"][0] == "RO32 - Groupe A"
    assert "RO16 - Groupe A" in group_phase.metadata["groups"]
    assert final_phase.metadata["rounds"] == ["RO8", "RO4", "RO2"]


def test_volleyball_competition_extracts_pools_from_stage():
    competition = CompetitionLoader(VOLLEYBALL_MEN_COMPETITION_CONFIG).load()

    group_phase, final_phase = competition.phases

    assert group_phase.name == "Phase de groupes"
    assert group_phase.metadata["groups"] == ["Groupe A", "Groupe B", "Groupe C"]
    assert final_phase.name == "Phase finale"


def test_counter_strike_competition_uses_swiss_phase():
    competition = CompetitionLoader(COUNTER_STRIKE_2_COMPETITION_CONFIG).load()

    group_phase, final_phase = competition.phases

    assert group_phase.name == "Phase suisse"
    assert group_phase.metadata["group_display"] == {"mode": "none"}
    assert final_phase.name == "Phase finale"


def test_football_european_leagues_are_split_by_league_and_season():
    competitions = CompetitionLoader(
        FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG
    ).load_competitions()

    competitions_by_name = {competition.name: competition for competition in competitions}

    assert len(competitions) == 88
    assert all("league_id" in competition.metadata for competition in competitions)
    assert all("season" in competition.metadata for competition in competitions)
    assert "European Football League - Belgium Jupiler League / 2008/2009" in competitions_by_name
    assert (
        competitions_by_name[
            "European Football League - Belgium Jupiler League / 2008/2009"
        ].metadata["league_name"]
        == "Belgium Jupiler League"
    )


def test_tennis_atp_competitions_use_tournament_names():
    competitions = CompetitionLoader(TENNIS_ATP_COMPETITION_CONFIG).load_competitions()

    competitions_by_name = {
        competition.metadata["tourney_name"]: competition for competition in competitions
    }

    assert "Brisbane" in competitions_by_name
    assert competitions_by_name["Brisbane"].name == "ATP 2024 - Brisbane"
    assert competitions_by_name["Brisbane"].metadata["tourney_id"] == "2024-0339"


def test_tennis_wta_competitions_use_tournament_names():
    competitions = CompetitionLoader(TENNIS_WTA_COMPETITION_CONFIG).load_competitions()

    competitions_by_name = {
        competition.metadata["tourney_name"]: competition for competition in competitions
    }

    assert "Doha" in competitions_by_name
    assert competitions_by_name["Doha"].name == "WTA 2024 - Doha"
    assert competitions_by_name["Doha"].metadata["tourney_id"] == "2024-1003"
