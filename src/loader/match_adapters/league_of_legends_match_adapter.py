"""Adaptateur des matchs de League of Legends."""

from __future__ import annotations

from typing import Any

import pandas as pd

from classes.matches.match_league_of_legends import MatchLeagueOfLegends
from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class LeagueOfLegendsMatchAdapter(BaseMatchAdapter):
    """Construit des matchs LoL avec un score de resultat.

    Le CSV contient les kills, mais ils ne determinent pas forcement le
    vainqueur. Le score charge vaut donc ``1-0`` ou ``0-1`` selon la colonne
    ``winner``. Les kills restent disponibles dans les metadata du match.
    """

    def build_score(self, row: pd.Series[Any]) -> tuple[int | float, int | float]:
        """Retourne ``1-0`` ou ``0-1`` selon le vainqueur LoL."""
        winner_column = self.metadata_mapping.get("winner")
        winner = self.normalize(row[winner_column]) if winner_column in row.index else None
        team_1_key = self.normalize(row[self.columns["team_1"]])
        team_2_key = self.normalize(row[self.columns["team_2"]])

        if winner == team_1_key:
            return 1, 0
        if winner == team_2_key:
            return 0, 1

        return super().build_score(row)

    def build_metadata(self, row: pd.Series[Any]) -> dict[str, object]:
        """Conserve les kills sans les utiliser comme score du match."""
        metadata = super().build_metadata(row)
        metadata.pop("score_label", None)
        metadata["kills_team_1"] = self.parse_number(row[self.columns["score_team_1"]])
        metadata["kills_team_2"] = self.parse_number(row[self.columns["score_team_2"]])
        return metadata

    def create_match(self, match_kwargs: dict[str, Any]) -> MatchLeagueOfLegends:
        """Cree un match League of Legends specialise."""
        return MatchLeagueOfLegends(**match_kwargs)
