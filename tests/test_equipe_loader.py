"""Tests pour la classe EquipeLoader."""

from classes.people.team_basket import TeamBasket
from loader.Mappings.mappings_equipes import BASKETBALL_EQUIPE_CONFIG
from loader.loaders_propres.equipe_loader import EquipeLoader


def test_equipe_loader_loads_team_with_people(tmp_path):
    teams_path = tmp_path / "teams.csv"
    players_path = tmp_path / "players.csv"
    coaches_path = tmp_path / "coaches.csv"

    teams_path.write_text(
        "name,key,country,gender\nTest Team,TST,France,Female\n", encoding="utf-8"
    )
    players_path.write_text("first,last,team\nAda,Lovelace,TST\n", encoding="utf-8")
    coaches_path.write_text("first,last,team\nPat,Coach,TST\n", encoding="utf-8")

    teams = EquipeLoader(
        {
            "csv_path": str(teams_path),
            "columns": {
                "name": "name",
                "link_key_csv": "key",
                "link_key_people": "team",
                "country": "country",
                "sexe": "gender",
            },
            "metadata": {"team_key": "key"},
            "value_maps": {
                "sexe": {
                    "Female": "F",
                },
            },
            "player_config": {
                "csv_path": str(players_path),
                "columns": {
                    "first_name": "first",
                    "last_name": "last",
                    "team": "team",
                },
                "metadata": {},
            },
            "coach_config": {
                "csv_path": str(coaches_path),
                "columns": {
                    "first_name": "first",
                    "last_name": "last",
                    "team": "team",
                },
                "metadata": {},
            },
            "sport": "Test sport",
            "entity_type": "team",
        }
    ).load()

    assert len(teams) == 1
    assert teams[0].name == "Test Team"
    assert teams[0].country == "France"
    assert teams[0].sexe == "F"
    assert {p.full_name() for p in teams[0].players} == {"Ada Lovelace"}
    assert {c.full_name() for c in teams[0].coachs} == {"Pat Coach"}


def test_basketball_equipe_loader_uses_team_basket():
    equipes = EquipeLoader(BASKETBALL_EQUIPE_CONFIG).load()

    assert equipes
    assert isinstance(equipes[0], TeamBasket)
    assert equipes[0].sport == "Basketball"
    assert "team_id" in equipes[0].metadata
