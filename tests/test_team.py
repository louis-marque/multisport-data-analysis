"""Tests pour la classe Team."""

import re

import pytest

from classes.people.coach import Coach
from classes.people.player import Player
from classes.people.team import Team


def test_team_adds_and_removes_people():
    player = Player(first_name="A", last_name="Player")
    coach = Coach(first_name="A", last_name="Coach")
    team = Team(name="Test Team", sport="Basketball")

    team.add_player(player)
    team.add_coach(coach)

    assert team.player_count() == 1
    assert team.coach_count() == 1
    assert coach in team.coachs

    team.remove_player(player)
    team.remove_coach(coach)

    assert team.player_count() == 0
    assert coach not in team.coachs


def test_team_counts_coachs_and_returns_short_label():
    coach = Coach(first_name="A", last_name="Coach")
    team = Team(
        name="Boston Celtics",
        sport="Basketball",
        coachs={coach},
        metadata={"abbreviation": "BOS"},
    )

    assert team.coach_count() == 1
    assert team.short_label() == "BOS"
    assert team.to_dict()["name"] == "Boston Celtics"


@pytest.mark.parametrize("sexe", ["X", "", None])
def test_team_rejects_invalid_sexe(sexe):
    with pytest.raises(ValueError, match=re.escape("Le sexe doit être 'H', 'F' ou 'M'")):
        Team(name="Invalid", sport="Sport", sexe=sexe)
