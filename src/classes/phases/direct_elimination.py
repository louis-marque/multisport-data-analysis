"""Definition des phases a elimination directe."""

from datetime import date
from typing import Any

from classes.people.team import Team
from classes.matches.match import Match
from classes.phases.phase import Phase


class Elim_directe(Phase):
    """Represente une phase finale a elimination directe.

    Parameters
    ----------
    name : str
        Nom de la phase.
    sport : str
        Sport concerne.
    equipes : set[Team]
        Participants de la phase finale.
    date_debut : date
        Date de debut.
    date_fin : date
        Date de fin.
    matchs : set[Match]
        Matchs de la phase finale.
    sexe : str
        Sexe de la competition.
    nb_tours : int
        Nombre de tours detectes.
    best_of : int, default=1
        Format des confrontations.
    classement : bool, default=False
        Indique si un classement complet doit etre calcule.
    petite_finale : bool, default=False
        Indique si une petite finale existe.
    metadata : dict, optional
        Informations supplementaires, notamment les tours detectes.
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
        nb_tours: int,
        best_of: int = 1,
        classement: bool = False,
        petite_finale: bool = False,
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

        if not isinstance(nb_tours, int):
            raise TypeError("nb_tours doit être un entier")
        if not isinstance(classement, bool):
            raise TypeError("classement doit être un booléen")
        if not isinstance(petite_finale, bool):
            raise TypeError("petite_finale doit être un booléen")

        self.nb_tours = nb_tours
        self.classement = classement
        self.petite_finale = petite_finale

    @staticmethod
    def ordre_tour_static(tour: str) -> tuple[int, str]:
        """Donne la cle de tri d'un tour d'elimination.

        Parameters
        ----------
        tour : str
            Nom du tour, par exemple ``RO16``, ``QF`` ou ``F``.

        Returns
        -------
        tuple[int, str]
            Cle de tri stable.
        """
        ordre_connu = {
            "RO128": 1,
            "RO64": 2,
            "RO32": 3,
            "RO16": 4,
            "R1": 4,
            "RO8": 5,
            "QF": 5,
            "R2": 5,
            "RO4": 6,
            "SF": 6,
            "CF": 6,
            "3P": 7,
            "RO2": 8,
            "F": 8,
        }

        if tour in ordre_connu:
            return (ordre_connu[tour], tour)

        tour_lower = str(tour).lower()

        if "round of 16" in tour_lower:
            return (4, tour)
        if "quarter" in tour_lower:
            return (5, tour)
        if "semi" in tour_lower:
            return (6, tour)
        if "conference final" in tour_lower:
            return (6, tour)
        if "third" in tour_lower or "bronze" in tour_lower:
            return (7, tour)
        if "final" in tour_lower:
            return (8, tour)

        return (999, str(tour))

    def _ordre_tour(self, tour: str) -> tuple[int, str]:
        """Retourne la cle de tri d'un tour d'elimination."""
        return self.ordre_tour_static(tour)

    def nom_tour_match(self, match: Match) -> str | None:
        """Retourne le nom du tour associe a un match.

        Parameters
        ----------
        match : Match
            Match a analyser.

        Returns
        -------
        str or None
            Tour trouve dans les metadata ou dans ``stage``.
        """
        value = match.metadata.get("round") or match.stage
        return str(value) if value is not None else None

    def matchs_du_tour(self, tour: str) -> list[Match]:
        """Retourne les matchs d'un tour.

        Parameters
        ----------
        tour : str
            Tour recherche.

        Returns
        -------
        list[Match]
            Matchs du tour, tries par date puis identifiant.
        """
        return sorted(
            [m for m in self.matchs if self.nom_tour_match(m) == tour],
            key=lambda m: (m.date_match is None, m.date_match, m.game_id),
        )

    def matchs_par_tour(self) -> dict[str, list[Match]]:
        """Regroupe les matchs par tour.

        Returns
        -------
        dict[str, list[Match]]
            Matchs indexes par nom de tour.
        """
        tours: set[str] = set()
        for match in self.matchs:
            tour = self.nom_tour_match(match)
            if tour is not None:
                tours.add(tour)

        tours_tries = sorted(tours, key=self._ordre_tour)

        return {tour: self.matchs_du_tour(tour) for tour in tours_tries}

    def matchs_par_round(self) -> dict[str, list[Match]]:
        """Retourne les matchs regroupes par tour."""
        return self.matchs_par_tour()

    def matchs_par_equipe(self) -> dict[Team, list[Match]]:
        """Regroupe les matchs par equipe.

        Returns
        -------
        dict[Team, list[Match]]
            Matchs joues par chaque equipe.
        """
        dico: dict[Team, list[Match]] = {eq: [] for eq in self.equipes}
        matchs_tries = sorted(
            self.matchs,
            key=lambda m: (
                self._ordre_tour(self.nom_tour_match(m) or "")[0],
                m.date_match is None,
                m.date_match,
                m.game_id,
            ),
        )

        for m in matchs_tries:
            if m.team_1 is not None:
                dico[m.team_1].append(m)
            if m.team_2 is not None:
                dico[m.team_2].append(m)

        return dico

    def parcours_des_equipes(self) -> dict[Team, list[Match]]:
        """Retourne les matchs joues par chaque equipe."""
        return self.matchs_par_equipe()

    def tour_equipe_eliminee(self, eq: Team) -> int:
        """Retourne le rang du tour ou une equipe est eliminee.

        Parameters
        ----------
        eq : Team
            Equipe a analyser.

        Returns
        -------
        int
            Tour d'elimination, ``nb_tours + 1`` pour le vainqueur, ou ``0``
            si l'equipe n'a pas de match.
        """
        li = self.matchs_par_equipe().get(eq, [])

        for i, match in enumerate(li, start=1):
            if match.equipe_perdante() == eq:
                return i

        if li:
            return self.nb_tours + 1

        return 0

    def equipes_eliminees_par_tour(self, i: int) -> list[Team]:
        """Retourne les equipes eliminees a un tour donne.

        Parameters
        ----------
        i : int
            Rang du tour.

        Returns
        -------
        list[Team]
            Equipes eliminees a ce tour.
        """
        return [eq for eq in self.equipes if self.tour_equipe_eliminee(eq) == i]

    def podium_competition(self) -> dict[str, Team | list[Team] | None]:
        """Calcule le podium de la phase finale.

        Returns
        -------
        dict[str, Team or list[Team] or None]
            Gagnant, finaliste et bronze si ces informations sont deduites.
        """
        finale = self.matchs_du_tour("F")
        conf_finals = self.matchs_du_tour("CF")
        demies = self.matchs_du_tour("SF")

        vainqueur = None
        finaliste = None
        bronze: Team | list[Team] | None = None

        if finale:
            dernier = finale[-1]
            vainqueur = dernier.equipe_gagnante()
            finaliste = dernier.equipe_perdante()

        if self.petite_finale:
            petite_finale = self.matchs_du_tour("3P")
            if petite_finale:
                bronze = petite_finale[-1].equipe_gagnante()
        else:
            source = conf_finals if conf_finals else demies
            if source:
                series: dict[tuple[Team, Team], list[Match]] = {}
                for m in source:
                    if m.team_1 is None or m.team_2 is None:
                        continue
                    equipes_list = sorted([m.team_1, m.team_2], key=lambda e: e.name)
                    equipes = (equipes_list[0], equipes_list[1])
                    if equipes not in series:
                        series[equipes] = []
                    series[equipes].append(m)

                bronze_list: list[Team] = []
                for serie_matchs in series.values():
                    serie_matchs = sorted(
                        serie_matchs, key=lambda m: (m.date_match is None, m.date_match, m.game_id)
                    )
                    dernier_match = serie_matchs[-1]
                    perdant_serie = dernier_match.equipe_perdante()
                    if perdant_serie is not None:
                        bronze_list.append(perdant_serie)

                bronze = sorted(bronze_list, key=lambda e: e.name)

        return {
            "or": vainqueur,
            "argent": finaliste,
            "bronze": bronze,
        }

    def podium(self) -> dict[str, Team | list[Team] | None]:
        """Retourne le podium de la phase finale."""
        return self.podium_competition()

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        return f"Elim_directe(id={self.id}, name={self.name})"

    def __str__(self) -> str:
        """Retourne une representation textuelle lisible."""
        lignes = [
            f"Phase finale : {self.name}",
            f"Sport : {self.sport}",
            f"Dates : {self.date_debut} -> {self.date_fin}",
            f"Nombre d'équipes : {len(self.equipes)}",
            f"Nombre de matchs : {len(self.matchs)}",
            f"Nombre de tours : {self.nb_tours}",
            f"Petite finale : {self.petite_finale}",
            "",
        ]

        tours = self.matchs_par_tour()
        for tour, matchs in tours.items():
            lignes.append(f"Tour {tour} ({len(matchs)} match(s))")
            for m in matchs:
                lignes.append(f"  - {m}")
            lignes.append("")

        podium = self.podium_competition()
        if podium["or"] is not None or podium["argent"] is not None or podium["bronze"] is not None:
            lignes.append("Podium :")
            or_team = podium["or"]
            argent_team = podium["argent"]
            lignes.append(f"  Or : {or_team.name if isinstance(or_team, Team) else or_team}")
            lignes.append(
                f"  Argent : {argent_team.name if isinstance(argent_team, Team) else argent_team}"
            )

            bronze = podium["bronze"]
            bronze_str: list[str] | str | None
            if isinstance(bronze, list):
                bronze_str = [eq.name for eq in bronze]
            elif isinstance(bronze, Team):
                bronze_str = bronze.name
            else:
                bronze_str = bronze

            lignes.append(f"  Bronze : {bronze_str}")

        return "\n".join(lignes)

    def to_dict(self) -> dict[str, Any]:
        """Convertit la phase finale en dictionnaire.

        Returns
        -------
        dict
            Donnees de la phase finale avec tours et podium.
        """
        data = super().to_dict()
        data.update(
            {
                "nb_tours": self.nb_tours,
                "classement_complet": self.classement,
                "petite_finale": self.petite_finale,
                "tours": {
                    tour: [m.game_id for m in matchs]
                    for tour, matchs in self.matchs_par_tour().items()
                },
                "podium": {
                    k: (
                        [eq.name for eq in v]
                        if isinstance(v, list)
                        else v.name
                        if isinstance(v, Team)
                        else v
                    )
                    for k, v in self.podium_competition().items()
                },
            }
        )
        return data

    def renvoyer_classement(self) -> dict[str, Team | list[Team] | None]:
        """Retourne le podium comme classement minimal.

        Returns
        -------
        dict[str, Team or list[Team] or None]
            Podium de la phase finale.
        """
        return self.podium_competition()
