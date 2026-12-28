"""Tests pour les mappings de competition utilises par les loaders."""

import pytest

from loader.Mappings.mappings_competition import (
    BADMINTON_COMPETITION_CONFIG,
    BASKETBALL_COMPETITION_CONFIG,
    CHESS_COMPETITION_CONFIG,
    COUNTER_STRIKE_2_COMPETITION_CONFIG,
    FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG,
    FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG,
    LEAGUE_OF_LEGENDS_COMPETITION_CONFIG,
    STARCRAFT_2_COMPETITION_CONFIG,
    TENNIS_ATP_COMPETITION_CONFIG,
    TENNIS_WTA_COMPETITION_CONFIG,
    VOLLEYBALL_MEN_COMPETITION_CONFIG,
)


@pytest.mark.parametrize(
    "config",
    [
        BADMINTON_COMPETITION_CONFIG,
        BASKETBALL_COMPETITION_CONFIG,
        CHESS_COMPETITION_CONFIG,
        COUNTER_STRIKE_2_COMPETITION_CONFIG,
        FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG,
        FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG,
        LEAGUE_OF_LEGENDS_COMPETITION_CONFIG,
        STARCRAFT_2_COMPETITION_CONFIG,
        TENNIS_ATP_COMPETITION_CONFIG,
        TENNIS_WTA_COMPETITION_CONFIG,
        VOLLEYBALL_MEN_COMPETITION_CONFIG,
    ],
)
def test_competition_mappings_have_required_keys(config):
    assert {"name", "sport", "sexe", "match_config"} <= set(config)
    assert "columns" in config["match_config"]
    assert "csv_path" in config["match_config"]
    assert "link_key_team" in config["match_config"]["columns"]
