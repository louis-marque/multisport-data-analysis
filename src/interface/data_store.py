"""Chargement et cache des donnees utilisees par les interfaces."""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from loader.Mappings.mappings_competition import (  # noqa: E402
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
from loader.loaders_propres.competitions_loader import CompetitionLoader  # noqa: E402


SPORT_CONFIGS = [
    ("Basketball", BASKETBALL_COMPETITION_CONFIG),
    ("Football European", FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG),
    ("Champions League", FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG),
    ("League of Legends", LEAGUE_OF_LEGENDS_COMPETITION_CONFIG),
    ("Volleyball Men", VOLLEYBALL_MEN_COMPETITION_CONFIG),
    ("Counter-Strike 2", COUNTER_STRIKE_2_COMPETITION_CONFIG),
    ("Chess", CHESS_COMPETITION_CONFIG),
    ("Badminton", BADMINTON_COMPETITION_CONFIG),
    ("StarCraft 2", STARCRAFT_2_COMPETITION_CONFIG),
    ("Tennis ATP", TENNIS_ATP_COMPETITION_CONFIG),
    ("Tennis WTA", TENNIS_WTA_COMPETITION_CONFIG),
]


@contextmanager
def loader_working_directory() -> Iterator[None]:
    """Execute les loaders depuis ``src`` pour respecter leurs chemins CSV."""
    previous = Path.cwd()
    os.chdir(SRC_DIR)
    try:
        yield
    finally:
        os.chdir(previous)


class DataStore:
    """Stocke les competitions chargees et evite les rechargements inutiles.

    Attributes
    ----------
    cache : dict[str, list]
        Competitions deja chargees par libelle de sport.
    configs : dict
        Configurations de competition disponibles dans les interfaces.
    """

    def __init__(self) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        self.cache: dict[str, list[Any]] = {}
        self.configs = dict(SPORT_CONFIGS)

    def competitions_for(self, sport_label: str) -> list[Any]:
        """Retourne les competitions d'un sport en utilisant le cache."""
        if sport_label not in self.cache:
            with loader_working_directory():
                self.cache[sport_label] = CompetitionLoader(
                    self.configs[sport_label],
                ).load_competitions()
        return self.cache[sport_label]

    def all_loaded_competitions(self) -> list[Any]:
        """Retourne toutes les competitions deja presentes dans le cache."""
        competitions = []
        for sport_label in self.cache:
            competitions.extend(self.cache[sport_label])
        return competitions

    def load_all(self) -> list[Any]:
        """Charge tous les sports configures."""
        competitions = []
        for sport_label, _ in SPORT_CONFIGS:
            competitions.extend(self.competitions_for(sport_label))
        return competitions
