"""Tests pour la classe Person."""

import re

import pytest

from classes.people.person import Person


def test_person_full_name_and_to_dict():
    person = Person(first_name="Ada", last_name="Lovelace", country="GBR")

    data = person.to_dict()

    assert person.full_name() == "Ada Lovelace"
    assert person.full_name() == "Ada Lovelace"
    assert data["country"] == "GBR"
    assert data["metadata"] == {}
    assert person.to_dict() == data


def test_person_to_dict_serializes_team_name():
    class TeamStub:
        name = "Equipe"

    person = Person(first_name="Ada", last_name="Lovelace", team=TeamStub())

    assert person.to_dict()["team"] == "Equipe"


def test_person_rejects_invalid_sexe():
    with pytest.raises(ValueError, match=re.escape("Le sexe doit etre 'H', 'F' ou 'M'")):
        Person(first_name="Ada", last_name="Lovelace", sexe="X")
