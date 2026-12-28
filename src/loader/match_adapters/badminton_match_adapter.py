"""Adaptateur des matchs de badminton."""

from __future__ import annotations

from typing import Any

import pandas as pd

from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class BadmintonMatchAdapter(BaseMatchAdapter):
    """Interprete les scores de games d'un match de badminton."""

    def build_score(self, row: pd.Series[Any]) -> tuple[int, int]:
        """Retourne le nombre de games gagnes par chaque joueur."""
        return self.parse_game_scores(row, self.columns["score_columns"])
