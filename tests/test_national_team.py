"""Tests pour la classe NationalTeam."""

import pytest

from classes.people.national_team import NationalTeam


def test_national_team_behaves_like_team():
    national_team = NationalTeam(
        code="fra",
        name="France",
        name_long="France",
        sport="Volleyball",
        metadata={"rank": 1},
    )

    data = national_team.to_dict()

    assert national_team.code == "FRA"
    assert national_team.country == "France"
    assert data["name_long"] == "France"
    assert data["metadata"] == {"rank": 1}
    assert national_team.to_dict() == data
    assert "NationalTeam" in repr(national_team)


def test_national_team_equality_and_hash():
    france_1 = NationalTeam(code="fra", name="France", name_long="France")
    france_2 = NationalTeam(code="FRA", name="France", name_long="France")
    italy = NationalTeam(code="ITA", name="Italy", name_long="Italy")

    assert france_1 == france_2
    assert france_1 != italy
    assert france_1 != object()
    assert len({france_1, france_2, italy}) == 2


@pytest.mark.parametrize("code", ["", None])
def test_national_team_rejects_missing_code(code):
    with pytest.raises(ValueError):
        NationalTeam(code=code, name="France", name_long="France")
