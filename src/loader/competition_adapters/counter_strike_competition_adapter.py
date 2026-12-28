"""Adaptateur des competitions Counter-Strike 2."""

from classes.matches.match import Match
from classes.phases.groupe_phase import Phase_groupe
from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter


class CounterStrikeCompetitionAdapter(BaseCompetitionAdapter):
    """Interprete la phase suisse puis les playoffs CS2."""

    def is_group_match(self, match: Match) -> bool:
        """Les stages numeriques correspondent a la phase suisse."""
        stage = self.normalize(match.stage)
        return stage in {"1", "2", "3"}

    def is_elimination_match(self, match: Match) -> bool:
        """Le stage PlayOffs correspond a l'elimination directe."""
        if self.is_group_match(match):
            return False
        stage = self.normalize(match.stage)
        return stage is not None and stage.lower() == "playoffs"

    def build_group_phase(self, matchs: list[Match]) -> Phase_groupe:
        """Construit une phase suisse."""
        phase = super().build_group_phase(matchs)
        phase.name = "Phase suisse"
        phase.metadata["group_display"] = {"mode": "none"}
        return phase
