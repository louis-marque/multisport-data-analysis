"""Definition des phases de groupes ou de championnat."""

from datetime import date
from typing import Any

from classes.matches.match import Match
from classes.people.team import Team
from classes.phases.phase import Phase
from classes.phases.group_display import group_label_from_match
from classes.statistics.statistique_generale import Number, StatistiqueGenerale

Classement = list[tuple[Team, Number]]
ClassementPhase = Classement | dict[str, Classement]


class Phase_groupe(Phase):
    """Represente une phase de groupes ou de championnat.

    Parameters
    ----------
    name : str
        Nom de la phase.
    sport : str
        Sport concerne.
    equipes : set
        Participants de la phase.
    date_debut : date
        Date de debut.
    date_fin : date
        Date de fin.
    matchs : set[Match]
        Matchs de la phase.
    sexe : str
        Sexe de la competition.
    best_of : int, default=1
        Format des confrontations.
    metadata : dict, optional
        Informations de presentation et de decoupage.
    classement : object, optional
        Classement deja calcule.
    format_phase : str, default="groupes"
        Libelle du format de phase.
    nb_matchs : int, optional
        Nombre de matchs attendu ou affiche.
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
        classement: ClassementPhase | None = None,
        format_phase: str = "groupes",
        nb_matchs: int | None = None,
        **kwargs: Any,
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
        self.classement: ClassementPhase | dict[str, Any] = (
            classement if classement is not None else {}
        )
        self.format_phase = format_phase
        self.nb_matchs = nb_matchs if nb_matchs is not None else len(matchs)
        self.points_system: dict[str, Number] = kwargs.get(
            "points_system",
            {"win": 3, "draw": 1, "loss": 0},
        )

    def _extract_group_name(self, match: Match) -> str | None:
        """Extrait le libelle de groupe associe a un match.

        Parameters
        ----------
        match : Match
            Match dont on veut lire les metadata de groupe.

        Returns
        -------
        str or None
            Libelle de groupe calcule par la configuration ``group_display``,
            ou ``None`` si le match ne doit pas etre regroupe ainsi.
        """
        group_display = self.metadata.get("group_display")
        if isinstance(group_display, dict):
            return group_label_from_match(match, group_display)
        return group_label_from_match(match, None)

    def _format_stage_label(self, stage: str | None) -> str | None:
        """Formate un stage en libelle lisible.

        Parameters
        ----------
        stage : str or None
            Valeur brute du stage ou de la journee.

        Returns
        -------
        str or None
            ``"Journee X"`` si le stage est numerique, le stage nettoye
            sinon, ou ``None`` si la valeur est vide.
        """
        if stage is None:
            return None
        value = str(stage).strip()
        if not value:
            return None
        if value.isdigit():
            return f"Journee {value}"
        return value

    def _groupes_matchs(self) -> dict[str, list[Match]]:
        """Regroupe les matchs par groupe, section ou journee.

        Returns
        -------
        dict[str, list[Match]]
            Dictionnaire dont les cles sont les libelles affichables des
            groupes et les valeurs les matchs correspondants, tries de facon
            stable.
        """
        groupes: dict[str, list[Match]] = {}

        for match in sorted(
            self.matchs, key=lambda m: ((m.date_match is None, m.date_match), m.game_id)
        ):
            nom_groupe = self._extract_group_name(match)
            if nom_groupe is None:
                nom_groupe = self._format_stage_label(match.stage)
            if nom_groupe is None:
                nom_groupe = "Phase de championnat"

            groupes.setdefault(nom_groupe, []).append(match)

        def sort_key(item: tuple[str, list[Match]]) -> tuple[int, int, str]:
            """Retourne la cle de tri d'un groupe de matchs."""
            key = item[0]
            if key.startswith("Journee "):
                try:
                    return (0, int(key.split()[1]), key.lower())
                except ValueError:
                    return (3, 0, key.lower())
            if key.isdigit():
                return (0, int(key), key.lower())
            if key.startswith("RO"):
                round_part = key.split()[0].removeprefix("RO")
                if round_part.isdigit():
                    return (1, -int(round_part), key.lower())
            return (3, 0, key.lower())

        return dict(sorted(groupes.items(), key=sort_key))

    def matchs_par_groupe(self) -> dict[str, list[Match]]:
        """Retourne les matchs regroupes par groupe, section ou journee."""
        return self._groupes_matchs()

    def _build_classement(self, matchs: list[Match]) -> Classement:
        """Construit un classement a partir d'une liste de matchs.

        Parameters
        ----------
        matchs : list[Match]
            Matchs a prendre en compte dans le classement.

        Returns
        -------
        list[tuple]
            Liste de couples ``(equipe, points)`` triee par points
            decroissants puis par nom d'equipe.
        """
        return StatistiqueGenerale.classement_points_depuis_matchs(
            matchs,
            self.points_system,
        )

    def _calculate_default_classement(
        self, groupes_matchs: dict[str, list[Match]]
    ) -> ClassementPhase:
        """Calcule le classement par defaut de la phase.

        Parameters
        ----------
        groupes_matchs : dict[str, list[Match]]
            Matchs deja repartis par groupe.

        Returns
        -------
        dict or list
            Classement par groupe si la phase possede plusieurs groupes,
            sinon classement global de tous les matchs.
        """
        if self.metadata.get("groups"):
            return {
                nom_groupe: self._build_classement(matchs)
                for nom_groupe, matchs in groupes_matchs.items()
            }

        all_matchs = [match for matchs in groupes_matchs.values() for match in matchs]
        return self._build_classement(all_matchs)

    def _format_team_name(self, equipe: object) -> str:
        """Retourne le nom affichable d'une equipe ou d'un participant.

        Parameters
        ----------
        equipe : object
            Equipe ou participant a afficher.

        Returns
        -------
        str
            Nom de l'equipe si disponible, sinon representation texte.
        """
        if hasattr(equipe, "name"):
            return str(getattr(equipe, "name"))
        return str(equipe)

    def _format_classement_groupe(self, nom_groupe: str) -> list[str]:
        """Formate le classement d'un groupe en lignes de texte.

        Parameters
        ----------
        nom_groupe : str
            Nom du groupe dont on veut afficher le classement.

        Returns
        -------
        list[str]
            Lignes de texte pretes a etre ajoutees a la representation de la
            phase.
        """
        lignes: list[str] = []

        if not self.classement:
            return lignes

        if isinstance(self.classement, dict):
            classement_groupe = self.classement.get(nom_groupe, [])
        else:
            classement_groupe = self.classement

        if not classement_groupe:
            return lignes

        lignes.append("Classement :")
        for i, item in enumerate(classement_groupe, start=1):
            if isinstance(item, tuple) and len(item) >= 2:
                equipe, pts = item[0], item[1]
                lignes.append(f"  {i}. {self._format_team_name(equipe)} - {pts} pts")
            else:
                lignes.append(f"  {i}. {self._format_team_name(item)}")

        return lignes

    def __repr__(self) -> str:
        """Retourne une representation courte de debogage."""
        return f"Phase_groupe(id={self.id}, name={self.name})"

    def __str__(self) -> str:
        """Retourne une representation detaillee de la phase.

        Returns
        -------
        str
            Texte contenant les informations principales, les matchs par
            groupe et les classements associes.
        """
        lignes = [
            f"Phase : {self.name}",
            f"Sport : {self.sport}",
            f"Dates : {self.date_debut} -> {self.date_fin}",
            f"Nombre d'equipes : {len(self.equipes)}",
            f"Nombre de matchs : {self.nb_matchs}",
            f"Format : {self.format_phase}",
        ]

        groupes_matchs = self._groupes_matchs()
        if not self.classement:
            self.classement = self._calculate_default_classement(groupes_matchs)

        for nom_groupe, matchs_groupe in groupes_matchs.items():
            lignes.append("")
            lignes.append(f"{nom_groupe}")
            lignes.append("Matchs :")
            for match in matchs_groupe:
                lignes.append(f"  - {match}")

            if self.sport.lower() == "basketball" and isinstance(self.classement, dict):
                for conf, classement_conf in self.classement.items():
                    lignes.append("")
                    lignes.append(f"{conf} :")
                    for i, item in enumerate(classement_conf, start=1):
                        if isinstance(item, tuple) and len(item) >= 2:
                            equipe, pts = item[0], item[1]
                            lignes.append(f"  {i}. {self._format_team_name(equipe)} - {pts} pts")
                        else:
                            lignes.append(f"  {i}. {self._format_team_name(item)}")
            else:
                lignes.extend(self._format_classement_groupe(nom_groupe))

        return "\n".join(lignes)

    def to_dict(self) -> dict[str, Any]:
        """Convertit la phase en dictionnaire.

        Returns
        -------
        dict
            Donnees de la phase avec classement et format.
        """
        data = super().to_dict()
        data["classement"] = self.classement
        data["format_phase"] = self.format_phase
        data["nb_matchs"] = self.nb_matchs
        return data

    def renvoyer_classement(self) -> ClassementPhase | dict[str, Any]:
        """Retourne le classement de la phase.

        Returns
        -------
        object
            Classement existant ou calcule a partir des matchs.
        """
        if not self.classement:
            self.classement = self._calculate_default_classement(self._groupes_matchs())
        return self.classement
