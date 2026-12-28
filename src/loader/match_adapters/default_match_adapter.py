"""Adaptateur par defaut des matchs."""

from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class DefaultMatchAdapter(BaseMatchAdapter):
    """Adaptateur des matchs dont le score determine le vainqueur."""
