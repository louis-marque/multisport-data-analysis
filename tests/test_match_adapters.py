"""Tests des adaptateurs de matchs."""

import pandas as pd
import pytest

from loader.match_adapters.badminton_match_adapter import BadmintonMatchAdapter
from loader.match_adapters.base_match_adapter import BaseMatchAdapter
from loader.match_adapters.basketball_match_adapter import BasketballMatchAdapter
from loader.match_adapters.factory import get_match_adapter
from loader.match_adapters.league_of_legends_match_adapter import LeagueOfLegendsMatchAdapter
from loader.match_adapters.tennis_match_adapter import TennisMatchAdapter


@pytest.mark.parametrize(
    "config, expected_type",
    [
        ({"match_type": "basketball", "columns": {}}, BasketballMatchAdapter),
        ({"match_type": "league_of_legends", "columns": {}}, LeagueOfLegendsMatchAdapter),
        ({"score_mode": "tennis_score", "columns": {}}, TennisMatchAdapter),
        ({"score_mode": "game_scores", "columns": {}}, BadmintonMatchAdapter),
    ],
)
def test_match_adapter_factory(config, expected_type):
    assert isinstance(get_match_adapter(config), expected_type)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("42", 42),
        ("42.0", 42),
        ("bad", 0),
        (None, 0),
    ],
)
def test_base_match_adapter_parse_int(value, expected):
    assert BaseMatchAdapter.parse_int(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("42", 42),
        ("42.0", 42),
        ("0.5", 0.5),
        ("bad", 0),
        (None, 0),
    ],
)
def test_base_match_adapter_parse_number(value, expected):
    assert BaseMatchAdapter.parse_number(value) == expected


@pytest.mark.parametrize(
    "score, expected",
    [
        ("6-4 7-6(2)", (2, 0)),
        ("4-6 6-4 7-5", (2, 1)),
        (None, (0, 0)),
    ],
)
def test_base_match_adapter_parse_match_score(score, expected):
    assert BaseMatchAdapter.parse_match_score(score) == expected


def test_badminton_adapter_build_score():
    adapter = BadmintonMatchAdapter({"columns": {"score_columns": ["g1", "g2", "g3"]}})
    row = pd.Series({"g1": "21-10", "g2": "18-21", "g3": "21-19"})

    assert adapter.build_score(row) == (2, 1)


def test_basketball_adapter_infers_stage_and_round():
    adapter = BasketballMatchAdapter(
        {
            "columns": {},
            "infer_stage_from_game_id": True,
        }
    )

    stage, metadata = adapter.post_process("42200301", None, {})

    assert stage == "playoffs"
    assert metadata["phase"] == "playoffs"
    assert metadata["round"] == "CF"
