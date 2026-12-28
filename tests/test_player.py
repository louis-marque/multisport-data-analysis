"""Tests pour la classe Player."""

import pytest

from classes.people.player import Player


@pytest.mark.parametrize(
    "number, height, expected_number, expected_height",
    [
        ("12", 188, 12, 188),
        (7, 170, 7, 170),
        ("bad", None, None, None),
    ],
)
def test_player_normalizes_number_and_height(number, height, expected_number, expected_height):
    player = Player(first_name="Ada", last_name="Lovelace", number=number, height=height)

    assert player.number == expected_number
    assert player.height == expected_height
    assert player.full_name() == "Ada Lovelace"


def test_player_to_dict_adds_player_fields():
    player = Player(
        first_name="Ada",
        last_name="Lovelace",
        position="mid",
        number=7,
        height=170,
    )

    data = player.to_dict()

    assert data["position"] == "mid"
    assert data["number"] == 7
    assert data["height"] == 170


def test_player_repr_contains_main_information():
    player = Player(first_name="Ada", last_name="Lovelace", position="mid", height=170)

    representation = repr(player)

    assert "Player" in representation
    assert "Ada Lovelace" in representation
    assert "position=mid" in representation
