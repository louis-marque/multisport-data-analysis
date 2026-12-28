"""Definition de la classe Match."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from classes.people.team import Team


class Match:
    """Represente un match entre deux equipes ou participants.

    Parameters
    ----------
    game_id : str, optional
        Identifiant externe du match. S'il est absent, il est genere a la
        creation de l'objet.
    team_1 : Team
        Premier participant.
    team_2 : Team
        Second participant.
    score_team_1 : int or float
        Score du premier participant.
    score_team_2 : int or float
        Score du second participant.
    date_match : date, optional
        Date du match.
    stage : str, optional
        Phase, tour ou journee du match.
    metadata : dict, optional
        Informations supplementaires conservees depuis le CSV.

    Attributes
    ----------
    game_id : str
        Identifiant externe fourni ou identifiant genere.
    team_1 : Team or None
        Premier participant.
    team_2 : Team or None
        Second participant.

    Examples
    --------
    >>> from classes.people.team import Team
    >>> a = Team("A", "Football", sexe="H")
    >>> b = Team("B", "Football", sexe="H")
    >>> Match(team_1=a, team_2=b, score_team_1=2, score_team_2=1).equipe_gagnante().name
    'A'
    """

    _counter = 0

    def __init__(
        self,
        game_id: str | None = None,
        team_1: Team | None = None,
        team_2: Team | None = None,
        score_team_1: int | float | None = None,
        score_team_2: int | float | None = None,
        date_match: date | None = None,
        stage: str | None = None,
        metadata: dict[str, object] | None = None,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        if game_id is not None and not isinstance(game_id, str):
            raise TypeError("game_id doit etre une chaine de caracteres")
        if date_match is not None and not isinstance(date_match, date):
            raise TypeError("date_match doit etre une date")
        if not isinstance(score_team_1, int | float):
            raise TypeError("score_team_1 doit etre un nombre")
        if not isinstance(score_team_2, int | float):
            raise TypeError("score_team_2 doit etre un nombre")

        next_id = Match._counter + 1
        generated_id = f"{self.__class__.__name__}_{next_id}"

        Match._counter = next_id
        self._id = generated_id
        self.game_id = game_id or generated_id
        self.team_1 = team_1
        self.team_2 = team_2
        self.score_team_1 = score_team_1
        self.score_team_2 = score_team_2
        self.date_match = date_match
        self.stage = stage
        self.metadata = metadata or {}

    @property
    def id(self) -> str:
        """str: Identifiant interne unique du match."""
        return self._id

    def est_match_nul(self) -> bool:
        """Indique si le match est nul.

        Returns
        -------
        bool
            ``True`` si les deux scores sont egaux.
        """
        return self.score_team_1 == self.score_team_2

    def equipe_gagnante(self) -> Team | None:
        """Retourne le participant gagnant.

        Returns
        -------
        Team or None
            Participant gagnant, ou ``None`` en cas de match nul.
        """
        if self.est_match_nul():
            return None
        return self.team_1 if self.score_team_1 > self.score_team_2 else self.team_2

    def equipe_perdante(self) -> Team | None:
        """Retourne le participant perdant.

        Returns
        -------
        Team or None
            Participant perdant, ou ``None`` en cas de match nul.
        """
        if self.est_match_nul():
            return None
        return self.team_2 if self.score_team_1 > self.score_team_2 else self.team_1

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        t1 = self.team_1.name if self.team_1 else "?"
        t2 = self.team_2.name if self.team_2 else "?"
        return (
            f"Match(id={self.game_id}, {t1} {self.score_team_1}"
            f"-{self.score_team_2} {t2}, date={self.date_match}, stage={self.stage})"
        )

    def __str__(self) -> str:
        """Retourne une representation textuelle lisible."""
        t1 = self.team_1.name if self.team_1 else "?"
        t2 = self.team_2.name if self.team_2 else "?"
        score = f"{self.score_team_1}-{self.score_team_2}"
        stage = self.stage
        if stage is not None and str(stage).isdigit():
            stage = f"Journee {stage}"
        stage_text = f" [{stage}]" if stage else ""
        date_text = f" ({self.date_match})" if self.date_match else ""
        return f"Match(id={self.game_id}, {t1} {score} {t2}{stage_text}{date_text})"

    def to_dict(self) -> dict[str, Any]:
        """Convertit le match en dictionnaire.

        Returns
        -------
        dict
            Representation serialisable du match.
        """
        return {
            "id": self.id,
            "game_id": self.game_id,
            "team_1": self.team_1.name if self.team_1 else None,
            "team_2": self.team_2.name if self.team_2 else None,
            "score_team_1": self.score_team_1,
            "score_team_2": self.score_team_2,
            "date_match": self.date_match.isoformat() if self.date_match else None,
            "stage": self.stage,
            "metadata": self.metadata,
        }
