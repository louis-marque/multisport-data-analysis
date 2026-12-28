"""Adaptateur des competitions de volleyball."""

import re

from classes.matches.match import Match
from classes.people.team import Team
from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter


class VolleyballCompetitionAdapter(BaseCompetitionAdapter):
    """Interprete les poules et phases finales du volleyball."""

    @staticmethod
    def pool_from_stage(stage: object) -> str | None:
        """Extrait la lettre de poule depuis un libelle de stage."""
        if stage is None:
            return None
        match = re.search(r"\bpool\s+([A-Z])\b", str(stage), flags=re.IGNORECASE)
        if match is None:
            return None
        return match.group(1).upper()

    def is_group_match(self, match: Match) -> bool:
        """Indique si un match appartient aux poules preliminaires."""
        stage = self.normalize(match.stage)
        return stage is not None and self.pool_from_stage(stage) is not None

    def is_elimination_match(self, match: Match) -> bool:
        """Indique si un match appartient a la phase finale."""
        if self.is_group_match(match):
            return False
        stage = self.normalize(match.stage)
        if stage is None:
            return False
        stage_lower = stage.lower()
        return any(
            keyword in stage_lower
            for keyword in ("quarterfinal", "semifinal", "bronze", "gold medal", "final")
        )

    def build_groupes_dict(self, matchs: list[Match]) -> dict[str, set[Team]]:
        """Construit les groupes depuis les libelles ``Pool A/B/C``."""
        groupes: dict[str, set[Team]] = {}

        for match in matchs:
            pool = self.pool_from_stage(match.stage)
            if pool is None:
                continue

            match.metadata["pool"] = pool
            label = f"Groupe {pool}"
            groupes.setdefault(label, set())
            if match.team_1 is not None:
                groupes[label].add(match.team_1)
            if match.team_2 is not None:
                groupes[label].add(match.team_2)

        return dict(sorted(groupes.items()))
