"""Adaptateur des competitions d'echecs."""

from typing import Any, cast

from classes.matches.match import Match
from classes.people.team import Team
from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter


class ChessCompetitionAdapter(BaseCompetitionAdapter):
    """Interprete les sections qualificatives puis la phase finale."""

    @staticmethod
    def round_number(match: Match) -> int | None:
        """Retourne le round sous forme entiere."""
        value = match.metadata.get("round") or match.stage
        try:
            return int(float(cast(Any, value)))
        except (TypeError, ValueError):
            return None

    @staticmethod
    def section_label(value: object) -> str | None:
        """Retourne le libelle normalise d'une section."""
        if value is None:
            return None
        try:
            return str(int(float(cast(Any, value))))
        except (TypeError, ValueError):
            text = str(value).strip()
            return text or None

    def is_group_match(self, match: Match) -> bool:
        """Les rounds 1 a 4 appartiennent aux sections qualificatives."""
        round_value = self.round_number(match)
        return (
            round_value in {1, 2, 3, 4}
            and self.section_label(match.metadata.get("section")) is not None
        )

    def is_elimination_match(self, match: Match) -> bool:
        """Les rounds 5 a 8 appartiennent a la phase finale."""
        round_value = self.round_number(match)
        return round_value in {5, 6, 7, 8}

    def build_groupes_dict(self, matchs: list[Match]) -> dict[str, set[Team]]:
        """Construit les groupes depuis les sections."""
        groupes: dict[str, set[Team]] = {}

        for match in matchs:
            section = self.section_label(match.metadata.get("section"))
            if section is None:
                continue

            match.metadata["section"] = section
            label = f"Section {section}"
            groupes.setdefault(label, set())
            if match.team_1 is not None:
                groupes[label].add(match.team_1)
            if match.team_2 is not None:
                groupes[label].add(match.team_2)

        return dict(sorted(groupes.items(), key=lambda item: int(item[0].split()[-1])))
