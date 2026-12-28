"""Adaptateur des competitions StarCraft 2."""

from classes.matches.match import Match
from classes.people.team import Team
from loader.competition_adapters.base_competition_adapter import BaseCompetitionAdapter


class StarCraftCompetitionAdapter(BaseCompetitionAdapter):
    """Separe les groupes RO32/RO16 de la phase finale."""

    GROUP_ROUNDS = {"RO32", "RO16"}
    ELIMINATION_ROUNDS = {"RO8", "RO4", "RO2"}

    def round_value(self, match: Match) -> str | None:
        """Retourne le round normalise du match."""
        return self.normalize(match.stage)

    def is_group_match(self, match: Match) -> bool:
        """Indique si un match appartient aux groupes RO32 ou RO16."""
        return (
            self.round_value(match) in self.GROUP_ROUNDS
            and self.normalize(match.metadata.get("group")) is not None
        )

    def is_elimination_match(self, match: Match) -> bool:
        """Indique si un match appartient a la phase finale."""
        return self.round_value(match) in self.ELIMINATION_ROUNDS

    def build_groupes_dict(self, matchs: list[Match]) -> dict[str, set[Team]]:
        """Construit des groupes distincts par round et lettre de groupe."""
        groupes: dict[str, set[Team]] = {}

        for match in matchs:
            round_value = self.round_value(match)
            group = self.normalize(match.metadata.get("group"))
            if round_value is None or group is None:
                continue

            label = f"{round_value} - Groupe {group.upper()}"
            groupes.setdefault(label, set())
            if match.team_1 is not None:
                groupes[label].add(match.team_1)
            if match.team_2 is not None:
                groupes[label].add(match.team_2)

        def sort_key(item: tuple[str, set[Team]]) -> tuple[int, str]:
            """Trie les groupes dans l'ordre chronologique RO32 puis RO16."""
            label = item[0]
            round_part = label.split()[0].removeprefix("RO")
            round_order = -int(round_part) if round_part.isdigit() else 0
            return (round_order, label)

        return dict(sorted(groupes.items(), key=sort_key))
