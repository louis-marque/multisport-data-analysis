"""Fabrique des adaptateurs de matchs."""

from typing import Any

from loader.match_adapters.badminton_match_adapter import BadmintonMatchAdapter
from loader.match_adapters.base_match_adapter import BaseMatchAdapter
from loader.match_adapters.basketball_match_adapter import BasketballMatchAdapter
from loader.match_adapters.default_match_adapter import DefaultMatchAdapter
from loader.match_adapters.league_of_legends_match_adapter import LeagueOfLegendsMatchAdapter
from loader.match_adapters.tennis_match_adapter import TennisMatchAdapter


def get_match_adapter(config: dict[str, Any]) -> BaseMatchAdapter:
    """Retourne l'adaptateur adapte a la configuration.

    Parameters
    ----------
    config : dict
        Configuration de match contenant eventuellement ``match_type`` ou
        ``score_mode``.

    Returns
    -------
    BaseMatchAdapter
        Adaptateur specialise ou adaptateur par defaut.

    Examples
    --------
    >>> type(get_match_adapter({"match_type": "basketball", "columns": {}})).__name__
    'BasketballMatchAdapter'
    """
    match_type = config.get("match_type")
    score_mode = config.get("score_mode")

    if match_type == "basketball":
        return BasketballMatchAdapter(config)
    if match_type == "league_of_legends":
        return LeagueOfLegendsMatchAdapter(config)
    if score_mode == "tennis_score":
        return TennisMatchAdapter(config)
    if score_mode == "game_scores":
        return BadmintonMatchAdapter(config)

    return DefaultMatchAdapter(config)
