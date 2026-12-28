"""Configuration commune des tests pytest."""

import os
from datetime import date
from pathlib import Path

import pytest

from classes.matches.match import Match
from classes.people.team import Team


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"


def pytest_configure():
    pytest.project_root = PROJECT_ROOT
    pytest.src_dir = SRC_DIR


@pytest.fixture(autouse=True, scope="session")
def working_directory():
    """Place les tests dans ``src`` pour respecter les chemins des mappings."""
    previous = Path.cwd()
    os.chdir(SRC_DIR)
    yield
    os.chdir(previous)


@pytest.fixture
def teams():
    """Deux equipes simples utilisees par les tests unitaires."""
    return (
        Team(name="Equipe A", sport="Football", sexe="H"),
        Team(name="Equipe B", sport="Football", sexe="H"),
    )


@pytest.fixture
def sample_matches(teams):
    """Deux matchs simples utilises par les tests de competition."""
    team_1, team_2 = teams
    return [
        Match(
            game_id="m1",
            team_1=team_1,
            team_2=team_2,
            score_team_1=2,
            score_team_2=1,
            date_match=date(2024, 1, 1),
            stage="group",
            metadata={"group": "A"},
        ),
        Match(
            game_id="m2",
            team_1=team_2,
            team_2=team_1,
            score_team_1=0,
            score_team_2=0,
            date_match=date(2024, 1, 2),
            stage="group",
            metadata={"group": "A"},
        ),
    ]
