"""Fabrique des adaptateurs de competitions."""

from typing import Any

from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter
from loader.competition_adapters.basketball_competition_adapter import BasketballCompetitionAdapter
from loader.competition_adapters.chess_competition_adapter import ChessCompetitionAdapter
from loader.competition_adapters.counter_strike_competition_adapter import (
    CounterStrikeCompetitionAdapter,
)
from loader.competition_adapters.default_competition_adapter import DefaultCompetitionAdapter
from loader.competition_adapters.starcraft_competition_adapter import StarCraftCompetitionAdapter
from loader.competition_adapters.volleyball_competition_adapter import VolleyballCompetitionAdapter


def get_competition_adapter(config: dict[str, Any]) -> BaseCompetitionAdapter:
    """Retourne l'adaptateur adapte a la configuration.

    Parameters
    ----------
    config : dict
        Configuration de competition contenant au moins le champ ``sport``.

    Returns
    -------
    BaseCompetitionAdapter
        Adaptateur specialise ou adaptateur par defaut.

    Examples
    --------
    >>> type(get_competition_adapter({"sport": "Volleyball"})).__name__
    'VolleyballCompetitionAdapter'
    """
    sport = str(config.get("sport", "")).strip().lower()

    if config.get("competition_type") == "basketball":
        return BasketballCompetitionAdapter(config)
    if sport == "volleyball":
        return VolleyballCompetitionAdapter(config)
    if sport == "chess":
        return ChessCompetitionAdapter(config)
    if sport == "starcraft 2":
        return StarCraftCompetitionAdapter(config)
    if sport == "counter-strike 2":
        return CounterStrikeCompetitionAdapter(config)
    return DefaultCompetitionAdapter(config)
