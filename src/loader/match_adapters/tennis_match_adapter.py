"""Adaptateur des matchs de tennis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class TennisMatchAdapter(BaseMatchAdapter):
    """Interprete le score texte d'un match de tennis."""

    def build_score(self, row: pd.Series[Any]) -> tuple[int, int]:
        """Retourne le nombre de sets gagnes par chaque joueur."""
        return self.parse_match_score(row[self.columns["score"]])
