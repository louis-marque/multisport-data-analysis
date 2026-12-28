"""Adaptateur des matchs de basket."""

from typing import Any

from classes.matches.game_basket import GameBasket
from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class BasketballMatchAdapter(BaseMatchAdapter):
    """Construit les matchs de basket et leurs statistiques."""

    @staticmethod
    def infer_stage_and_round(game_id: object) -> tuple[str | None, str | None]:
        """Deduit la phase NBA depuis l'identifiant de match."""
        s = str(game_id)

        if s.startswith("22"):
            return "regular_season", None

        if s.startswith("422001"):
            return "playoffs", "R1"
        if s.startswith("422002"):
            return "playoffs", "R2"
        if s.startswith("422003"):
            return "playoffs", "CF"
        if s.startswith("422004"):
            return "playoffs", "F"

        if s.startswith("42"):
            return "playoffs", None

        return None, None

    def needs_source_reference(self) -> bool:
        """Indique si l'id source NBA doit etre lu temporairement."""
        return bool(self.config.get("infer_stage_from_game_id", False))

    def post_process(
        self,
        source_reference: str | None,
        stage: str | None,
        metadata: dict[str, object],
    ) -> tuple[str | None, dict[str, object]]:
        """Ajoute phase et tour NBA quand ils sont deductibles."""
        if source_reference is None:
            return stage, metadata

        inferred_stage, inferred_round = self.infer_stage_and_round(source_reference)

        if inferred_stage is not None:
            stage = inferred_stage
            metadata["phase"] = inferred_stage

        if inferred_round is not None:
            metadata["round"] = inferred_round

        return stage, metadata

    def extra_match_kwargs(self) -> dict[str, object]:
        """Ajoute les cles de statistiques attendues par GameBasket."""
        return {"stat_keys": self.config.get("stat_keys", {})}

    def create_match(self, match_kwargs: dict[str, Any]) -> GameBasket:
        """Cree un match de basket specialise."""
        return GameBasket(**match_kwargs)
