"""Chargement de competitions sportives a partir de matchs."""

from typing import Any

from classes.competitions.tournoi import Tournoi
from loader.competition_adapters import get_competition_adapter


class CompetitionLoader:
    """Charge une ou plusieurs competitions depuis une configuration.

    Parameters
    ----------
    config : dict
        Configuration de competition contenant au minimum ``match_config`` et
        les informations sportives communes.

    Attributes
    ----------
    adapter : BaseCompetitionAdapter
        Adaptateur responsable de construire les competitions et leurs phases.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise le loader et son adaptateur."""
        self.config = config
        self.adapter = get_competition_adapter(config)

    def load_competitions(self) -> list[Tournoi]:
        """Charge toutes les competitions decrites par la configuration."""
        return self.adapter.load_competitions()

    def load(self) -> Tournoi:
        """Charge une competition unique."""
        return self.adapter.load()

    def load_many(self, split_keys: list[str]) -> list[Tournoi]:
        """Charge plusieurs competitions en separant les matchs."""
        return self.adapter.load_many(split_keys)
