"""Tests pour la classe CoachLoader."""

from loader.loaders_propres.coach_loader import CoachLoader


def test_coach_loader_loads_coaches(tmp_path):
    csv_path = tmp_path / "coaches.csv"
    csv_path.write_text(
        "name,birth,country,team,role,gender\nPat Coach,1970-01-01,USA,team_1,Head coach,Female\n",
        encoding="utf-8",
    )

    coaches = CoachLoader(
        {
            "csv_path": str(csv_path),
            "columns": {
                "name": "name",
                "birthdate": "birth",
                "country": "country",
                "team": "team",
                "role": "role",
                "sexe": "gender",
            },
            "metadata": {},
            "value_maps": {
                "sexe": {
                    "Female": "F",
                },
            },
        }
    ).load()

    assert len(coaches) == 1
    assert coaches[0].full_name() == "Pat Coach"
    assert coaches[0].role == "Head coach"
    assert coaches[0].sexe == "F"
