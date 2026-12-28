"""Tests des adaptateurs de competitions."""

from datetime import date

import pytest

from classes.matches.match import Match
from classes.people.team import Team
from loader.competition_adapters.chess_competition_adapter import ChessCompetitionAdapter
from loader.competition_adapters.counter_strike_competition_adapter import (
    CounterStrikeCompetitionAdapter,
)
from loader.competition_adapters.factory import get_competition_adapter
from loader.competition_adapters.starcraft_competition_adapter import StarCraftCompetitionAdapter
from loader.competition_adapters.volleyball_competition_adapter import VolleyballCompetitionAdapter


def _config(sport="Football", **extra):
    config = {
        "name": "Competition test",
        "sport": sport,
        "sexe": "H",
        "match_config": {"columns": {}},
    }
    config.update(extra)
    return config


def _match(stage=None, metadata=None):
    team_1 = Team("Equipe A", "Sport", sexe="H")
    team_2 = Team("Equipe B", "Sport", sexe="H")
    return Match(
        game_id="m1",
        team_1=team_1,
        team_2=team_2,
        score_team_1=1,
        score_team_2=0,
        date_match=date(2024, 1, 1),
        stage=stage,
        metadata=metadata or {},
    )


@pytest.mark.parametrize(
    "config, expected_type",
    [
        (_config("Volleyball"), VolleyballCompetitionAdapter),
        (_config("Chess"), ChessCompetitionAdapter),
        (_config("StarCraft 2"), StarCraftCompetitionAdapter),
        (_config("Counter-Strike 2"), CounterStrikeCompetitionAdapter),
    ],
)
def test_competition_adapter_factory(config, expected_type):
    assert isinstance(get_competition_adapter(config), expected_type)


@pytest.mark.parametrize(
    "stage, expected",
    [
        ("Preliminary Round - Pool A", "A"),
        ("Quarterfinals", None),
        (None, None),
    ],
)
def test_volleyball_pool_from_stage(stage, expected):
    assert VolleyballCompetitionAdapter.pool_from_stage(stage) == expected


def test_volleyball_adapter_builds_group_from_pool():
    adapter = VolleyballCompetitionAdapter(_config("Volleyball"))
    match = _match(stage="Preliminary Round - Pool B")

    groupes = adapter.build_groupes_dict([match])

    assert adapter.is_group_match(match)
    assert list(groupes) == ["Groupe B"]
    assert match.metadata["pool"] == "B"


@pytest.mark.parametrize(
    "round_value, section, is_group, is_elim",
    [
        (1, 1.0, True, False),
        (4, 16.0, True, False),
        (5, None, False, True),
        (8, None, False, True),
    ],
)
def test_chess_adapter_detects_sections_and_final(round_value, section, is_group, is_elim):
    adapter = ChessCompetitionAdapter(_config("Chess"))
    match = _match(metadata={"round": round_value, "section": section})

    assert adapter.is_group_match(match) is is_group
    assert adapter.is_elimination_match(match) is is_elim


def test_starcraft_adapter_builds_round_groups():
    adapter = StarCraftCompetitionAdapter(_config("StarCraft 2"))
    match = _match(stage="RO32", metadata={"round": "RO32", "group": "A"})

    groupes = adapter.build_groupes_dict([match])

    assert adapter.is_group_match(match)
    assert list(groupes) == ["RO32 - Groupe A"]


def test_counter_strike_adapter_names_swiss_phase():
    adapter = CounterStrikeCompetitionAdapter(_config("Counter-Strike 2"))
    match = _match(stage="1")

    phase = adapter.build_group_phase([match])

    assert adapter.is_group_match(match)
    assert phase.name == "Phase suisse"
