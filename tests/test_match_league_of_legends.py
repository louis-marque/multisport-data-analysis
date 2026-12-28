"""Tests pour la classe MatchLeagueOfLegends."""

import pytest

from classes.matches.match_league_of_legends import MatchLeagueOfLegends


@pytest.mark.parametrize(
    "winner, score_1, score_2, expected_index",
    [
        ("GX", 3, 20, 0),
        ("MKOI", 20, 3, 1),
        (None, 20, 3, 0),
        ("UNKNOWN", 20, 3, 0),
    ],
)
def test_lol_match_winner_fallbacks(teams, winner, score_1, score_2, expected_index):
    team_1, team_2 = teams
    team_1.metadata["abbreviation"] = "GX"
    team_2.metadata["abbreviation"] = "MKOI"
    metadata = {} if winner is None else {"winner": winner}

    match = MatchLeagueOfLegends(
        game_id="lol-fallback",
        team_1=team_1,
        team_2=team_2,
        score_team_1=score_1,
        score_team_2=score_2,
        metadata=metadata,
    )

    assert match.equipe_gagnante() == teams[expected_index]


def test_lol_match_uses_winner_metadata_even_with_lower_kills(teams):
    team_1, team_2 = teams
    team_1.metadata["abbreviation"] = "GX"
    team_2.metadata["abbreviation"] = "MKOI"

    match = MatchLeagueOfLegends(
        game_id="lol-1",
        team_1=team_1,
        team_2=team_2,
        score_team_1=16,
        score_team_2=15,
        metadata={"winner": "MKOI"},
    )

    assert not match.est_match_nul()
    assert match.equipe_gagnante() == team_2
    assert match.equipe_perdante() == team_1
    assert match.metadata["winner"] == "MKOI"


def test_lol_match_uses_winner_metadata_even_with_equal_kills(teams):
    team_1, team_2 = teams
    team_1.metadata["abbreviation"] = "RGE"
    team_2.metadata["abbreviation"] = "GX"

    match = MatchLeagueOfLegends(
        game_id="lol-2",
        team_1=team_1,
        team_2=team_2,
        score_team_1=27,
        score_team_2=27,
        metadata={"winner": "GX"},
    )

    assert not match.est_match_nul()
    assert match.equipe_gagnante() == team_2
    assert "vainqueur: Equipe B" in str(match)


def test_lol_match_str_displays_kills_from_metadata(teams):
    team_1, team_2 = teams
    team_1.metadata["abbreviation"] = "RGE"
    team_2.metadata["abbreviation"] = "GX"

    match = MatchLeagueOfLegends(
        game_id="lol-3",
        team_1=team_1,
        team_2=team_2,
        score_team_1=0,
        score_team_2=1,
        metadata={"winner": "GX", "kills_team_1": 27, "kills_team_2": 30},
    )

    assert "kills: 27-30" in str(match)
