"""Adaptateur des competitions de basket."""

from typing import Any

from classes.competitions.competition_basket import CompetitionBasket
from classes.phases.groupe_phase_basket import Phase_groupe_basket
from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter


class BasketballCompetitionAdapter(BaseCompetitionAdapter):
    """Construit les competitions NBA avec leurs specialisations basket."""

    def get_competition_class(self, config: dict[str, Any]) -> type[CompetitionBasket]:
        """Retourne la classe de competition basket."""
        return CompetitionBasket

    def group_phase_class(self) -> type[Phase_groupe_basket]:
        """Retourne la phase de groupes specialisee basket."""
        return Phase_groupe_basket
