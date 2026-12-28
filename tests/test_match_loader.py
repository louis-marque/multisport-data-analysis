"""Tests unitaires du module de chargement des matchs."""

import pandas as pd
import pytest

from classes.matches.game_basket import GameBasket
from classes.matches.match_league_of_legends import MatchLeagueOfLegends
from loader.loaders_propres.match_loader import MatchLoader
from loader.match_adapters.base_match_adapter import BaseMatchAdapter


@pytest.mark.parametrize(
    "value, expected",
    [(None, None), ("", None), ("  A  ", "A"), (float("nan"), None)],
)
def test_normalize(value, expected):
    assert MatchLoader._normalize(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [("2024-07-27", "2024-07-27"), ("20240101", "2024-01-01"), ("bad", None)],
)
def test_parse_date(value, expected):
    parsed = BaseMatchAdapter.parse_date(value)
    assert (parsed.isoformat() if parsed else None) == expected


@pytest.mark.parametrize(
    "score, expected",
    [("7-6(5) 6-4", (2, 0)), ("4-6 7-6(0) 6-2", (2, 1)), ("", (0, 0))],
)
def test_parse_match_score(score, expected):
    assert BaseMatchAdapter.parse_match_score(score) == expected


def test_parse_game_scores():
    row = pd.Series(
        {
            "game_1_score": "21-10",
            "game_2_score": "18-21",
            "game_3_score": "21-19",
        }
    )
    score_columns = ["game_1_score", "game_2_score", "game_3_score"]

    assert BaseMatchAdapter.parse_game_scores(row, score_columns) == (2, 1)


def test_load_basketball_match_uses_game_basket(tmp_path):
    csv_path = tmp_path / "game.csv"
    csv_path.write_text(
        "game_id,team_id_home,team_id_away,pts_home,pts_away,game_date,"
        "fgm_home,fga_home,fg_pct_home,ast_home,reb_home,"
        "fgm_away,fga_away,fg_pct_away,ast_away,reb_away\n"
        "22200001,BOS,PHI,126,117,2022-10-18,"
        "46,82,0.561,24,36,40,80,0.5,16,31\n",
        encoding="utf-8",
    )
    config = {
        "csv_path": str(csv_path),
        "match_type": "basketball",
        "sport": "Basketball",
        "sexe": "H",
        "generate_missing_teams": True,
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
            "fgm_home": "fgm_home",
            "fga_home": "fga_home",
            "fg_pct_home": "fg_pct_home",
            "ast_home": "ast_home",
            "reb_home": "reb_home",
            "fgm_away": "fgm_away",
            "fga_away": "fga_away",
            "fg_pct_away": "fg_pct_away",
            "ast_away": "ast_away",
            "reb_away": "reb_away",
        },
        "stat_keys": {
            "field_goals_made": "fgm",
            "field_goals_attempted": "fga",
            "field_goal_percentage": "fg_pct",
            "assists": "ast",
            "rebounds": "reb",
        },
        "infer_stage_from_game_id": True,
    }

    loader = MatchLoader(config)
    matchs = loader.load()

    assert len(matchs) == 1
    assert isinstance(matchs[0], GameBasket)
    assert matchs[0].stage == "regular_season"
    assert matchs[0].stats_domicile()["field_goals_made"] == 46


def test_load_league_of_legends_match_uses_winner_metadata(tmp_path):
    csv_path = tmp_path / "lol.csv"
    csv_path.write_text(
        "date,week,day,game_of_day,team_blue,team_red,winner,kills_team_blue,kills_team_red\n"
        "2025-01-25,2,1,3,GX,MKOI,MKOI,16,15\n",
        encoding="utf-8",
    )
    config = {
        "csv_path": str(csv_path),
        "match_type": "league_of_legends",
        "sport": "League of Legends",
        "sexe": "M",
        "generate_missing_teams": True,
        "columns": {
            "team_1": "team_blue",
            "team_2": "team_red",
            "score_team_1": "kills_team_blue",
            "score_team_2": "kills_team_red",
            "link_key_team": "abbreviation",
        },
        "metadata": {
            "winner": "winner",
        },
    }

    matchs = MatchLoader(config).load()

    assert len(matchs) == 1
    assert isinstance(matchs[0], MatchLeagueOfLegends)
    assert matchs[0].game_id.startswith("MatchLeagueOfLegends_")
    assert matchs[0].score_team_1 == 0
    assert matchs[0].score_team_2 == 1
    assert matchs[0].metadata["kills_team_1"] == 16
    assert matchs[0].metadata["kills_team_2"] == 15
    assert matchs[0].equipe_gagnante().name == "MKOI"
