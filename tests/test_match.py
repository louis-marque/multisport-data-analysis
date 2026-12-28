"""Tests pour la classe Match."""

from datetime import date

import pytest

from classes.matches.match import Match


def test_match_identifies_winner_and_loser(teams):
    team_1, team_2 = teams
    match = Match(
        game_id="m1",
        team_1=team_1,
        team_2=team_2,
        score_team_1=2,
        score_team_2=1,
        date_match=date(2024, 1, 1),
        stage="F",
    )

    assert match.equipe_gagnante() == team_1
    assert match.equipe_perdante() == team_2
    assert not match.est_match_nul()
    assert match.equipe_gagnante() == team_1
    assert match.equipe_perdante() == team_2
    assert not match.est_match_nul()


def test_match_to_dict_contains_names(teams):
    team_1, team_2 = teams
    match = Match(
        game_id="m1",
        team_1=team_1,
        team_2=team_2,
        score_team_1=0,
        score_team_2=0,
    )

    data = match.to_dict()

    assert data["team_1"] == "Equipe A"
    assert data["team_2"] == "Equipe B"
    assert data["date_match"] is None
    assert match.to_dict() == data


def test_match_generates_game_id_when_missing(teams):
    team_1, team_2 = teams
    match = Match(
        team_1=team_1,
        team_2=team_2,
        score_team_1=1,
        score_team_2=0,
    )

    assert match.game_id == match.id
    assert match.game_id.startswith("Match_")


def test_match_accepts_float_scores(teams):
    team_1, team_2 = teams
    match = Match(
        team_1=team_1,
        team_2=team_2,
        score_team_1=0.5,
        score_team_2=0.5,
    )

    assert match.est_match_nul()
    assert match.score_team_1 == 0.5
    assert match.score_team_2 == 0.5


@pytest.mark.parametrize(
    "kwargs, error_type",
    [
        ({"game_id": 1}, TypeError),
        ({"score_team_1": "2"}, TypeError),
        ({"score_team_2": "1"}, TypeError),
        ({"date_match": "2024-01-01"}, TypeError),
    ],
)
def test_match_init_echec(teams, kwargs, error_type):
    team_1, team_2 = teams
    base = {
        "game_id": "m1",
        "team_1": team_1,
        "team_2": team_2,
        "score_team_1": 1,
        "score_team_2": 0,
    }
    base.update(kwargs)

    with pytest.raises(error_type):
        Match(**base)
