"""Tests pour la classe PlayerLoader."""

from loader.loaders_propres.player_loader import PlayerLoader


def test_player_loader_loads_players(tmp_path):
    csv_path = tmp_path / "players.csv"
    csv_path.write_text(
        "first,last,birth,country,team,number,height,role,gender\n"
        "Ada,Lovelace,1815-12-10,GBR,team_1,7,6-8,mid,Female\n",
        encoding="utf-8",
    )

    players = PlayerLoader(
        {
            "csv_path": str(csv_path),
            "columns": {
                "first_name": "first",
                "last_name": "last",
                "birthdate": "birth",
                "country": "country",
                "team": "team",
                "number": "number",
                "height": "height",
                "sexe": "gender",
            },
            "metadata": {"role": "role"},
            "value_maps": {
                "sexe": {
                    "Female": "F",
                },
            },
            "units": {
                "height": "feet_inches",
            },
        }
    ).load()

    assert len(players) == 1
    assert players[0].full_name() == "Ada Lovelace"
    assert players[0].metadata["role"] == "mid"
    assert players[0].sexe == "F"
    assert players[0].height == 203


def test_player_loader_converts_feet_inches_height():
    assert PlayerLoader._convert_height("6-8", unit="feet_inches") == 203


def test_player_loader_converts_numeric_height():
    assert PlayerLoader._convert_height("198.0") == 198
