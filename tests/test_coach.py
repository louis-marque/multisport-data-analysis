"""Tests pour la classe Coach."""

from datetime import date

from classes.people.coach import Coach


def test_coach_to_dict_adds_role():
    coach = Coach(
        first_name="Gregg",
        last_name="Popovich",
        birthdate=date(1949, 1, 28),
        role="Head coach",
    )

    data = coach.to_dict()

    assert data["role"] == "Head coach"
    assert data["birthdate"] == "1949-01-28"


def test_coach_repr_contains_role():
    coach = Coach(first_name="Gregg", last_name="Popovich", role="Head coach")

    representation = repr(coach)

    assert "Coach" in representation
    assert "Gregg Popovich" in representation
    assert "role=Head coach" in representation
