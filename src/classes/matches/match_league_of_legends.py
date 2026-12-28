"""Specialisation de Match pour League of Legends."""

from __future__ import annotations

from typing import TYPE_CHECKING

from classes.matches.match import Match

if TYPE_CHECKING:
    from classes.people.team import Team


class MatchLeagueOfLegends(Match):
    """Match de League of Legends avec vainqueur explicite.

    Dans les donnees League of Legends, le vainqueur est donne par la colonne
    ``winner`` car un match se gagne en detruisant le Nexus adverse. Les scores
    charges representent donc le resultat du match, tandis que les kills restent
    disponibles dans les metadata.
    """

    @staticmethod
    def _normalize_key(value: object) -> str | None:
        """Normalise une cle d'equipe ou de vainqueur."""
        if value in (None, "", "nan"):
            return None
        text = str(value).strip()
        return text if text and text.lower() != "nan" else None

    def _team_keys(self, team: Team | None) -> set[str]:
        """Retourne les cles possibles d'une equipe LoL."""
        if team is None:
            return set()
        keys = {
            self._normalize_key(getattr(team, "name", None)),
            self._normalize_key(getattr(team, "short_label", lambda: None)()),
        }

        metadata = getattr(team, "metadata", {}) or {}
        keys.add(self._normalize_key(metadata.get("abbreviation")))
        keys.add(self._normalize_key(metadata.get("short_name")))
        keys.add(self._normalize_key(metadata.get("participant_key")))

        return {key for key in keys if key is not None}

    def _winner_key(self) -> str | None:
        """Retourne la cle du vainqueur fournie par les metadata."""
        return self._normalize_key(self.metadata.get("winner"))

    def est_match_nul(self) -> bool:
        """Indique si le match est nul.

        League of Legends ne prevoit pas de match nul dans ces donnees. Si le
        vainqueur est connu, on retourne donc toujours ``False``.
        """
        if self._winner_key() is not None:
            return False
        return super().est_match_nul()

    def equipe_gagnante(self) -> Team | None:
        """Retourne l'equipe gagnante selon la colonne ``winner``."""
        winner = self._winner_key()
        if winner is None:
            return super().equipe_gagnante()

        if winner in self._team_keys(self.team_1):
            return self.team_1
        if winner in self._team_keys(self.team_2):
            return self.team_2

        return super().equipe_gagnante()

    def equipe_perdante(self) -> Team | None:
        """Retourne l'equipe perdante selon la colonne ``winner``."""
        winner = self.equipe_gagnante()
        if winner is None:
            return None
        if winner == self.team_1:
            return self.team_2
        if winner == self.team_2:
            return self.team_1
        return None

    def __str__(self) -> str:
        """Retourne une representation textuelle lisible du match."""
        base = super().__str__()
        winner = self.equipe_gagnante()
        winner_text = winner.name if winner else "inconnu"
        kills_1 = self.metadata.get("kills_team_1")
        kills_2 = self.metadata.get("kills_team_2")
        kills_text = ""
        if kills_1 is not None and kills_2 is not None:
            kills_text = f", kills: {kills_1}-{kills_2}"
        return f"{base} - vainqueur: {winner_text}{kills_text}"
