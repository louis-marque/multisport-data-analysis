"""Definition de la classe Tournoi."""

from datetime import date
from typing import Any

from classes.matches.match import Match
from classes.competitions.competition import Competition
from classes.phases.phase import Phase
from classes.people.team import Team


class Tournoi(Competition):
    """Represente une competition composee de phases.

    Parameters
    ----------
    name : str
        Nom du tournoi.
    sport : str
        Sport concerne.
    equipes : set[Team]
        Equipes ou participants inscrits.
    date_debut : date
        Date de debut.
    date_fin : date
        Date de fin.
    matchs : set[Match]
        Matchs du tournoi.
    sexe : str
        Sexe des participants.
    best_of : int, default=1
        Format des confrontations.
    phases : list, optional
        Phases du tournoi.
    metadata : dict, optional
        Informations supplementaires propres au dataset.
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
        phases: list[Phase] | None = None,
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
        if phases is not None and not isinstance(phases, list):
            raise TypeError("phases doit etre une liste ou None")
        self.phases = phases or []

    def ajouter_phase(self, phase: Phase) -> None:
        """Ajoute une phase au tournoi.

        Parameters
        ----------
        phase : object
            Phase a rattacher au tournoi.
        """
        if not isinstance(phase, Phase):
            raise TypeError("phase doit etre une instance de Phase")
        self.phases.append(phase)

    def phase_par_nom(self, name: str) -> Phase | None:
        """Retourne une phase par son nom.

        Parameters
        ----------
        name : str
            Nom de la phase recherchee.

        Returns
        -------
        Phase or None
            Phase trouvee, ou ``None``.
        """
        for phase in self.phases:
            if phase.name == name:
                return phase
        return None

    def trouver_phase(self, nom: str) -> Phase | None:
        """Retourne une phase a partir de son nom."""
        return self.phase_par_nom(nom)

    def equipes_phase(self, name: str) -> set[Team]:
        """Retourne les equipes d'une phase.

        Parameters
        ----------
        name : str
            Nom de la phase.

        Returns
        -------
        set[Team]
            Equipes de la phase, ou ensemble vide si elle n'existe pas.
        """
        phase = self.phase_par_nom(name)
        return set() if phase is None else phase.equipes

    def renvoyer_classement(self) -> dict[str, object]:
        """Retourne les classements des phases du tournoi.

        Returns
        -------
        dict[str, object]
            Classements indexes par nom de phase.
        """
        return {
            phase.name: phase.renvoyer_classement()
            for phase in self.phases
            if hasattr(phase, "renvoyer_classement")
        }

    def renvoyer_resultats_str(self) -> str:
        """Retourne les resultats du tournoi sous forme de texte.

        Returns
        -------
        str
            Representation textuelle du tournoi.
        """
        return str(self)

    def afficher_resultats(self) -> None:
        """Affiche les resultats du tournoi."""
        print(self.renvoyer_resultats_str())

    def __str__(self) -> str:
        """Retourne une representation textuelle lisible."""
        noms_equipes = sorted(e.name for e in self.equipes)
        noms_phases = [getattr(p, "name", str(p)) for p in self.phases]

        lignes = [
            f"Tournoi : {self.name}",
            f"Sport : {self.sport}",
            f"Sexe : {self.sexe}",
            f"Dates : {self.date_debut} -> {self.date_fin}",
            f"Best of : {self.best_of}",
            f"Nombre d'equipes : {len(self.equipes)}",
            f"Nombre de matchs : {len(self.matchs)}",
            f"Equipes : {noms_equipes}",
            f"Phases : {noms_phases if noms_phases else 'Aucune'}",
            f"Metadata : {self.metadata}",
        ]

        for phase in self.phases:
            lignes.append("-" * 50)
            lignes.append(str(phase))

        return "\n".join(lignes)

    def to_dict(self) -> dict[str, Any]:
        """Convertit le tournoi en dictionnaire.

        Returns
        -------
        dict
            Representation serialisable du tournoi.
        """
        data = super().to_dict()
        data["phases"] = [getattr(p, "name", str(p)) for p in self.phases]
        return data
