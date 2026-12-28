"""Specialisation de Match pour les matchs de basket."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any, cast

from classes.matches.match import Match
from classes.statistics.statistique_generale import StatistiqueGenerale

if TYPE_CHECKING:
    from classes.people.team import Team


class GameBasket(Match, StatistiqueGenerale):
    """Match de basket enrichi avec les statistiques de box score.

    Les jeux de donnees NBA stockent les statistiques dans les metadata avec
    des suffixes ``_home`` et ``_away``. Cette classe garde l'interface de
    :class:`Match` et ajoute des accesseurs lisibles pour ces statistiques.
    """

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
        stat_keys: dict[str, str] | None = None,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        super().__init__(
            game_id=game_id,
            team_1=team_1,
            team_2=team_2,
            score_team_1=score_team_1,
            score_team_2=score_team_2,
            date_match=date_match,
            stage=stage,
            metadata=metadata,
        )
        self.stat_keys = stat_keys or {}

    @property
    def equipe_domicile(self) -> Team:
        """Retourne l'equipe a domicile."""
        if self.team_1 is None:
            raise ValueError("Le match n'a pas d'equipe a domicile")
        return self.team_1

    @property
    def equipe_exterieur(self) -> Team:
        """Retourne l'equipe a l'exterieur."""
        if self.team_2 is None:
            raise ValueError("Le match n'a pas d'equipe a l'exterieur")
        return self.team_2

    def ecart_score(self) -> int | float:
        """Retourne l'ecart de points absolu."""
        return abs(self.score_team_1 - self.score_team_2)

    def vainqueur_domicile(self) -> bool:
        """Indique si l'equipe a domicile a gagne le match."""
        value = self.metadata.get("home_team_wins")
        if value is not None:
            try:
                return int(float(cast(Any, value))) == 1
            except (TypeError, ValueError):
                pass
        return self.equipe_gagnante() == self.team_1

    def stats_domicile(self) -> dict[str, int | float | None]:
        """Retourne les statistiques de l'equipe a domicile."""
        stats = self._stats_for_side("home", self.score_team_1)
        stats.update(self._advanced_stats("home"))
        return stats

    def stats_exterieur(self) -> dict[str, int | float | None]:
        """Retourne les statistiques de l'equipe a l'exterieur."""
        stats = self._stats_for_side("away", self.score_team_2)
        stats.update(self._advanced_stats("away"))
        return stats

    def stats_equipe(self, equipe: Team) -> dict[str, int | float | None]:
        """Retourne les statistiques de l'equipe donnee.

        Parameters
        ----------
        equipe : Team
            Equipe presente dans le match.

        Returns
        -------
        dict[str, int | float | None]
            Statistiques calculees pour l'equipe demandee.

        Notes
        -----
        L'equipe doit participer au match.
        """
        if equipe == self.team_1:
            return self.stats_domicile()
        if equipe == self.team_2:
            return self.stats_exterieur()
        raise ValueError("L'equipe demandee ne participe pas a ce match")

    def difference_rebonds(self) -> int | float | None:
        """Retourne la difference de rebonds domicile - exterieur."""
        return self._difference("reb")

    def difference_passes(self) -> int | float | None:
        """Retourne la difference de passes domicile - exterieur."""
        return self._difference("ast")

    def ratio_assists_turnovers(self, equipe: Team) -> float | None:
        """Retourne le ratio passes / pertes de balle d'une equipe."""
        stats = self.stats_equipe(equipe)
        assists = stats.get("assists")
        turnovers = stats.get("turnovers")
        if assists is None or turnovers is None or turnovers == 0:
            return None
        return round(float(assists) / float(turnovers), 2)

    def possessions_estimees_domicile(self) -> float | None:
        """Estime les possessions de l'equipe a domicile."""
        return self._estimated_possessions("home")

    def possessions_estimees_exterieur(self) -> float | None:
        """Estime les possessions de l'equipe a l'exterieur."""
        return self._estimated_possessions("away")

    def pace_estime(self) -> float | None:
        """Estime le rythme du match sur 48 minutes."""
        return self._estimated_pace()

    def _stats_for_side(self, side: str, points: int | float) -> dict[str, int | float | None]:
        """Construit les statistiques brutes pour un cote du match."""
        stats: dict[str, int | float | None] = {"points": points}
        for public_key, raw_key in self.stat_keys.items():
            stats[public_key] = self._metadata_number(f"{raw_key}_{side}")
        return stats

    def _advanced_stats(self, side: str) -> dict[str, float | None]:
        """Calcule les statistiques avancees pour un cote du match."""
        points = self.score_team_1 if side == "home" else self.score_team_2
        opponent_side = "away" if side == "home" else "home"
        opponent_points = self.score_team_2 if side == "home" else self.score_team_1
        possessions = self._estimated_possessions(side)
        opponent_possessions = self._estimated_possessions(opponent_side)
        offensive_rating = self._rating(points, possessions)
        defensive_rating = self._rating(opponent_points, opponent_possessions)
        points_per_possession = self._points_per_possession(points, possessions)
        points_allowed_per_possession = self._points_per_possession(
            opponent_points,
            opponent_possessions,
        )

        return {
            "estimated_possessions": possessions,
            "points_per_possession": points_per_possession,
            "points_allowed_per_possession": points_allowed_per_possession,
            "net_points_per_possession": None
            if points_per_possession is None or points_allowed_per_possession is None
            else round(points_per_possession - points_allowed_per_possession, 3),
            "offensive_rating": offensive_rating,
            "defensive_rating": defensive_rating,
            "net_rating": None
            if offensive_rating is None or defensive_rating is None
            else round(offensive_rating - defensive_rating, 2),
            "estimated_pace": self._estimated_pace(),
        }

    def _estimated_possessions(self, side: str) -> float | None:
        """Estime les possessions d'une equipe a partir du box score."""
        fga = self._metadata_number(f"fga_{side}")
        fta = self._metadata_number(f"fta_{side}")
        oreb = self._metadata_number(f"oreb_{side}")
        tov = self._metadata_number(f"tov_{side}")
        if fga is None or fta is None or oreb is None or tov is None:
            return None
        return round(float(fga) + 0.44 * float(fta) - float(oreb) + float(tov), 2)

    def _estimated_pace(self) -> float | None:
        """Estime le rythme du match sur une base de 48 minutes."""
        home_possessions = self._estimated_possessions("home")
        away_possessions = self._estimated_possessions("away")
        if home_possessions is None or away_possessions is None:
            return None

        average_possessions = (home_possessions + away_possessions) / 2
        minutes = self._metadata_number("minutes") or self._metadata_number("min")
        if minutes is None or minutes == 0:
            return round(average_possessions, 2)

        regulation_minutes = float(minutes) / 5
        if regulation_minutes == 0:
            return None
        return round(48 * average_possessions / regulation_minutes, 2)

    @staticmethod
    def _rating(points: int | float, possessions: int | float | None) -> float | None:
        """Retourne un rating pour 100 possessions ou ``None``."""
        if possessions is None or possessions == 0:
            return None
        return round(100 * float(points) / float(possessions), 2)

    @staticmethod
    def _points_per_possession(
        points: int | float, possessions: int | float | None
    ) -> float | None:
        """Retourne les points par possession ou ``None``."""
        if possessions is None or possessions == 0:
            return None
        return round(float(points) / float(possessions), 3)

    def _difference(self, raw_key: str) -> int | float | None:
        """Retourne la difference domicile-exterieur pour une statistique."""
        home_value = self._metadata_number(f"{raw_key}_home")
        away_value = self._metadata_number(f"{raw_key}_away")
        if home_value is None or away_value is None:
            return None
        return home_value - away_value

    def _metadata_number(self, key: str) -> int | float | None:
        """Lit une metadata numerique et conserve les entiers."""
        value = self.metadata.get(key)
        if value is None:
            return None
        try:
            number = float(cast(Any, value))
        except (TypeError, ValueError):
            return None
        if number.is_integer():
            return int(number)
        return number

    def to_dict(self) -> dict[str, Any]:
        """Convertit le match en dictionnaire enrichi."""
        data: dict[str, Any] = super().to_dict()
        data["basketball_stats"] = {
            "home": self.stats_domicile(),
            "away": self.stats_exterieur(),
            "point_margin": self.ecart_score(),
            "home_win": self.vainqueur_domicile(),
            "rebound_difference": self.difference_rebonds(),
            "assist_difference": self.difference_passes(),
            "estimated_pace": self.pace_estime(),
        }
        return data
