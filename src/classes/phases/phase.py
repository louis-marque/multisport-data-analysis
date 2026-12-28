"""Definition de la classe Phase."""

from datetime import date
from classes.matches.match import Match
from classes.competitions.competition import Competition
from classes.people.team import Team


class Phase(Competition):
    """Represente une phase d'une competition.

    Une phase est une competition partielle : elle possede ses propres matchs
    et equipes, mais elle est destinee a etre rattachee a un tournoi.

    Parameters
    ----------
    name : str
        Nom de la phase.
    sport : str
        Sport concerne.
    equipes : set[Team]
        Equipes ou participants de la phase.
    date_debut : date
        Date de debut de la phase.
    date_fin : date
        Date de fin de la phase.
    matchs : set[Match]
        Matchs de la phase.
    sexe : str
        Sexe des participants.
    best_of : int, default=1
        Format des confrontations.
    metadata : dict, optional
        Informations supplementaires propres a la phase.
    """

    def __init__(
        self,
        name: str,
        sport: str,
        equipes: set[Team],
        date_debut: date,
        date_fin: date,
        matchs: set[Match],
        sexe: str,
        best_of: int = 1,
        metadata: dict[str, object] | None = None,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        super().__init__(
            name=name,
            sport=sport,
            equipes=equipes,
            date_debut=date_debut,
            date_fin=date_fin,
            matchs=matchs,
            sexe=sexe,
            best_of=best_of,
            metadata=metadata,
        )

    def renvoyer_classement(self) -> object:
        """Retourne le classement de la phase.

        Returns
        -------
        object
            Classement de la phase si la classe fille en calcule un.
        """
        return self.__dict__.get("classement", {})

    def renvoyer_resultats_str(self) -> str:
        """Retourne les resultats de la phase sous forme de texte.

        Returns
        -------
        str
            Representation textuelle de la phase.
        """
        return str(self)

    def contient_equipe(self, equipe: Team) -> bool:
        """Indique si une equipe participe a la phase.

        Parameters
        ----------
        equipe : Team
            Equipe recherchee.

        Returns
        -------
        bool
            ``True`` si l'equipe est dans la phase.
        """
        return equipe in self.equipes
