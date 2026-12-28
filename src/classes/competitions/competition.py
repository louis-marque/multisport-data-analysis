"""Definition de la classe Competition.

La classe :class:`Competition` regroupe les informations communes a toutes les
competitions sportives du projet : equipes, dates, matchs, sexe, sport et
metadata.
"""

from abc import ABC, abstractmethod
from datetime import date
from typing import Any

from classes.matches.match import Match
from classes.people.team import Team


class Competition(ABC):
    """Represente une competition sportive.

    Parameters
    ----------
    name : str
        Nom de la competition.
    sport : str
        Sport concerne.
    equipes : set[Team]
        Equipes ou participants inscrits.
    date_debut : date
        Date de debut.
    date_fin : date
        Date de fin.
    matchs : set[Match]
        Matchs rattaches a la competition.
    sexe : str
        Sexe des participants : ``"H"``, ``"F"`` ou ``"M"``.
    best_of : int, default=1
        Nombre de manches ou matchs necessaires dans une confrontation.
    metadata : dict, optional
        Informations supplementaires propres au jeu de donnees.
    """

    _counter = 0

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
        if not isinstance(name, str) or not name.strip():
            raise TypeError("name doit etre une chaine non vide")
        if not isinstance(sport, str):
            raise TypeError("sport doit etre un str")
        if not isinstance(equipes, set) or not all(isinstance(e, Team) for e in equipes):
            raise TypeError("equipes doit etre un ensemble de Team")
        if not isinstance(matchs, set) or not all(isinstance(m, Match) for m in matchs):
            raise TypeError("matchs doit etre un ensemble de Match")
        if not isinstance(date_debut, date):
            raise TypeError("date_debut doit etre une date")
        if not isinstance(date_fin, date):
            raise TypeError("date_fin doit etre une date")
        if not isinstance(sexe, str):
            raise TypeError("sexe doit etre une chaine de caracteres")
        if sexe not in {"H", "F", "M"}:
            raise ValueError("sexe doit valoir 'H', 'F' ou 'M'")
        if not isinstance(best_of, int):
            raise TypeError("best_of doit etre un entier")

        self.name = name
        self.sport = sport
        self.equipes = equipes
        self.date_debut = date_debut
        self.date_fin = date_fin
        self.matchs = matchs
        self.sexe = sexe
        self.best_of = best_of
        self.metadata = metadata or {}

        Competition._counter += 1
        self._id = f"{self.__class__.__name__}_{Competition._counter}"

    @property
    def id(self) -> str:
        """str: Identifiant interne unique de la competition."""
        return self._id

    def sexe_compet(self) -> str:
        """Retourne le libelle du type de competition selon le sexe.

        Returns
        -------
        str
            Description textuelle du champ ``sexe``.
        """
        return {
            "H": "Competition reservee aux hommes",
            "F": "Competition reservee aux femmes",
            "M": "Competition mixte",
        }[self.sexe]

    def est_inscrit(self, eq: Team) -> bool:
        """Indique si une equipe participe a la competition.

        Parameters
        ----------
        eq : Team
            Equipe a rechercher.

        Returns
        -------
        bool
            ``True`` si l'equipe est inscrite.
        """
        return eq in self.equipes

    def ajouter_equipe(self, eq: Team) -> None:
        """Ajoute une equipe a la competition.

        Parameters
        ----------
        eq : Team
            Equipe a ajouter.

        Notes
        -----
        L'equipe doit ne pas etre deja inscrite et son sexe doit etre
        compatible avec celui de la competition.
        """
        if eq in self.equipes:
            raise ValueError(f"{eq} est deja inscrit dans la competition")
        if eq.sexe != self.sexe and self.sexe != "M":
            raise ValueError(
                f"Le sexe de l'equipe ({eq.sexe}) ne correspond pas a la competition ({self.sexe})"
            )
        self.equipes.add(eq)

    def retirer_equipe(self, eq: Team) -> None:
        """Retire une equipe de la competition.

        Parameters
        ----------
        eq : Team
            Equipe a retirer.

        Notes
        -----
        L'equipe doit etre presente dans la competition.
        """
        if eq not in self.equipes:
            raise ValueError(f"{eq} n'est pas inscrit dans la competition")
        self.equipes.remove(eq)

    def matchs_phase(self, nom_phase: str) -> list[Match]:
        """Retourne les matchs rattaches a une phase.

        Parameters
        ----------
        nom_phase : str
            Nom de stage, phase, tour ou groupe recherche.

        Returns
        -------
        list[Match]
            Matchs correspondant a cette phase.
        """
        return [
            match
            for match in self.matchs
            if match.stage == nom_phase
            or match.metadata.get("phase") == nom_phase
            or match.metadata.get("round") == nom_phase
            or match.metadata.get("group") == nom_phase
        ]

    def matchs_de_phase(self, nom_phase: str) -> list[Match]:
        """Retourne les matchs rattaches a une phase."""
        return self.matchs_phase(nom_phase)

    def matchs_equipe(self, equipe: Team) -> list[Match]:
        """Retourne les matchs joues par une equipe.

        Parameters
        ----------
        equipe : Team
            Equipe recherchee.

        Returns
        -------
        list[Match]
            Matchs de l'equipe, tries par date puis identifiant.
        """
        return sorted(
            [match for match in self.matchs if match.team_1 == equipe or match.team_2 == equipe],
            key=lambda match: (match.date_match is None, match.date_match, match.game_id),
        )

    def matchs_de_equipe(self, equipe: Team) -> list[Match]:
        """Retourne les matchs joues par une equipe."""
        return self.matchs_equipe(equipe)

    def bilan_equipe(self, equipe: Team) -> dict[str, int]:
        """Calcule le bilan d'une equipe dans la competition.

        Parameters
        ----------
        equipe : Team
            Equipe a analyser.

        Returns
        -------
        dict[str, int]
            Nombre de matchs, victoires, defaites et nuls.
        """
        bilan = {"matchs": 0, "victoires": 0, "defaites": 0, "nuls": 0}

        for match in self.matchs_equipe(equipe):
            bilan["matchs"] += 1
            winner = match.equipe_gagnante()
            loser = match.equipe_perdante()
            if winner is None and loser is None:
                bilan["nuls"] += 1
            elif winner == equipe:
                bilan["victoires"] += 1
            elif loser == equipe:
                bilan["defaites"] += 1

        return bilan

    def taux_victoire(self, equipe: Team) -> float:
        """Calcule le taux de victoire d'une equipe.

        Parameters
        ----------
        equipe : Team
            Equipe a analyser.

        Returns
        -------
        float
            Victoires divisees par le nombre de matchs. Vaut ``0.0`` si
            l'equipe n'a joue aucun match.
        """
        bilan = self.bilan_equipe(equipe)
        if bilan["matchs"] == 0:
            return 0.0
        return bilan["victoires"] / bilan["matchs"]

    def nombre_matchs_nuls(self) -> int:
        """Compte les matchs nuls.

        Returns
        -------
        int
            Nombre de matchs avec score egal.
        """
        return sum(1 for match in self.matchs if match.est_match_nul())

    @abstractmethod
    def renvoyer_classement(self) -> object:
        """Retourne le classement de la competition.

        Returns
        -------
        dict
            Classement vide par defaut.
        """
        raise NotImplementedError

    @abstractmethod
    def renvoyer_resultats_str(self) -> str:
        """Retourne les resultats de la competition sous forme de texte.

        Returns
        -------
        str
            Representation textuelle de la competition.
        """
        raise NotImplementedError

    def afficher_resultats(self) -> None:
        """Affiche les resultats de la competition."""
        print(self.renvoyer_resultats_str())

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        return f"Competition(id={self.id}, name={self.name})"

    def __str__(self) -> str:
        """Retourne une representation textuelle lisible."""
        noms_equipes = sorted(e.name for e in self.equipes)

        lignes = [
            f"Competition : {self.name}",
            f"Sport : {self.sport}",
            f"Sexe : {self.sexe}",
            f"Dates : {self.date_debut} -> {self.date_fin}",
            f"Best of : {self.best_of}",
            f"Nombre d'equipes : {len(self.equipes)}",
            f"Nombre de matchs : {len(self.matchs)}",
            f"Equipes : {noms_equipes}",
            f"Metadata : {self.metadata}",
        ]

        return "\n".join(lignes)

    def to_dict(self) -> dict[str, Any]:
        """Convertit la competition en dictionnaire.

        Returns
        -------
        dict
            Representation serialisable de la competition.
        """
        return {
            "id": self.id,
            "name": self.name,
            "sport": self.sport,
            "equipes": [e.name for e in self.equipes],
            "date_debut": self.date_debut.isoformat(),
            "date_fin": self.date_fin.isoformat(),
            "matchs": [m.game_id for m in self.matchs],
            "sexe": self.sexe,
            "best_of": self.best_of,
            "metadata": self.metadata,
        }
