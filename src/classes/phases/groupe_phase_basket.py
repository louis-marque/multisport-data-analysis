"""Specialisation des phases de groupe pour le basketball NBA."""

from classes.matches.match import Match
from classes.people.team import Team
from classes.phases.groupe_phase import Phase_groupe
from classes.statistics.statistique_generale import Number, StandingRow, StatistiqueGenerale


class Phase_groupe_basket(Phase_groupe):
    """Represente une saison NBA avec classements par conference."""

    NBA_CONFERENCES = {
        "Atlanta Hawks": "East",
        "Boston Celtics": "East",
        "Brooklyn Nets": "East",
        "Charlotte Hornets": "East",
        "Chicago Bulls": "East",
        "Cleveland Cavaliers": "East",
        "Detroit Pistons": "East",
        "Indiana Pacers": "East",
        "Miami Heat": "East",
        "Milwaukee Bucks": "East",
        "New York Knicks": "East",
        "Orlando Magic": "East",
        "Philadelphia 76ers": "East",
        "Toronto Raptors": "East",
        "Washington Wizards": "East",
        "Dallas Mavericks": "West",
        "Denver Nuggets": "West",
        "Golden State Warriors": "West",
        "Houston Rockets": "West",
        "Los Angeles Clippers": "West",
        "Los Angeles Lakers": "West",
        "Memphis Grizzlies": "West",
        "Minnesota Timberwolves": "West",
        "New Orleans Pelicans": "West",
        "Oklahoma City Thunder": "West",
        "Phoenix Suns": "West",
        "Portland Trail Blazers": "West",
        "Sacramento Kings": "West",
        "San Antonio Spurs": "West",
        "Utah Jazz": "West",
    }

    def _all_matchs(self) -> list[Match]:
        """Retourne tous les matchs de la phase sous forme de liste triee."""
        return [
            match for groupe_matchs in self._groupes_matchs().values() for match in groupe_matchs
        ]

    def classement_global(self) -> list[tuple[Team, Number]]:
        """Calcule le classement global de la phase.

        Returns
        -------
        list[tuple]
            Paires ``(equipe, points)`` triees par nombre de points.
        """
        return [(row["team"], row["points"]) for row in self.classement_global_detaille()]

    def classement_global_detaille(self) -> list[StandingRow]:
        """Calcule le classement global detaille de la phase.

        Returns
        -------
        list[StandingRow]
            Lignes de classement avec matchs joues, victoires, defaites et
            difference de score.
        """
        return StatistiqueGenerale.classement_depuis_matchs(
            self._all_matchs(),
            self.points_system,
        )

    def classement_par_conference(self) -> dict[str, list[tuple[Team, Number]]]:
        """Calcule les classements Est/Ouest.

        Returns
        -------
        dict[str, list[tuple]]
            Classements par conference NBA.
        """
        conferences: dict[str, list[tuple[Team, Number]]] = {"East": [], "West": []}

        for row in self.classement_global_detaille():
            team = row["team"]
            conference = self.NBA_CONFERENCES.get(team.name, "Sans conférence")
            conferences.setdefault(conference, []).append((team, row["points"]))

        return {k: v for k, v in conferences.items() if v}

    def classement_par_conference_detaille(self) -> dict[str, list[StandingRow]]:
        """Calcule les classements Est/Ouest avec toutes les colonnes."""
        conferences: dict[str, list[StandingRow]] = {"East": [], "West": []}

        for row in self.classement_global_detaille():
            conference = self.NBA_CONFERENCES.get(row["team"].name, "Sans conférence")
            conferences.setdefault(conference, []).append(row)

        return {k: v for k, v in conferences.items() if v}

    def _get_conference(self, equipe: Team) -> str | None:
        """Retourne la conference NBA de l'equipe."""
        return self.NBA_CONFERENCES.get(equipe.name)

    def _calculate_default_classement(
        self,
        groupes_matchs: dict[str, list[Match]],
    ) -> dict[str, list[tuple[Team, Number]]]:
        """Calcule le classement par conference par defaut."""
        return self.classement_par_conference()
