"""Specialisation de Team pour les statistiques de basket."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol, cast

from classes.people.team import Team

if TYPE_CHECKING:
    from classes.matches.match import Match


class _BasketballMatch(Protocol):
    """Interface minimale des matchs de basket utilises pour les stats."""

    team_1: Team | None
    team_2: Team | None
    score_team_1: int | float
    score_team_2: int | float
    metadata: dict[str, object]

    def stats_domicile(self) -> dict[str, int | float | None]:
        """Retourne les statistiques de l'equipe a domicile."""
        ...

    def stats_exterieur(self) -> dict[str, int | float | None]:
        """Retourne les statistiques de l'equipe a l'exterieur."""
        ...

    def equipe_gagnante(self) -> Team | None:
        """Retourne l'equipe gagnante."""
        ...

    def equipe_perdante(self) -> Team | None:
        """Retourne l'equipe perdante."""
        ...


class TeamBasket(Team):
    """Equipe de basket avec des statistiques agregees sur des matchs.

    Notes
    -----
    Les comparaisons d'equipes utilisent les metadata usuelles des datasets
    NBA, comme ``team_id`` et ``abbreviation``, en plus du nom.
    """

    def matchs_saison(
        self, matchs: list[Match] | set[Match], saison: str | None = None
    ) -> list[Match]:
        """Retourne les matchs de l'equipe, filtres par saison si besoin."""
        selected = []
        for match in matchs:
            if not self._participe_au_match(match):
                continue
            if saison is not None and match.metadata.get("season") != saison:
                continue
            selected.append(match)
        return selected

    def statistiques_saison(
        self,
        matchs: list[Match] | set[Match],
        saison: str | None = None,
    ) -> dict[str, object]:
        """Calcule les statistiques principales de l'equipe sur une saison."""
        selected_matches = self.matchs_saison(matchs, saison)
        totals: dict[str, float] = {
            "games": 0,
            "wins": 0,
            "losses": 0,
            "points": 0,
            "points_allowed": 0,
            "home_wins": 0,
            "home_losses": 0,
            "away_wins": 0,
            "away_losses": 0,
            "estimated_possessions": 0,
            "opponent_estimated_possessions": 0,
            "field_goals_made": 0,
            "field_goals_attempted": 0,
            "three_points_made": 0,
            "three_points_attempted": 0,
            "free_throws_made": 0,
            "free_throws_attempted": 0,
            "rebounds": 0,
            "assists": 0,
            "steals": 0,
            "blocks": 0,
            "turnovers": 0,
            "personal_fouls": 0,
        }

        for match in selected_matches:
            if not hasattr(match, "stats_equipe"):
                continue
            basket_match = cast(_BasketballMatch, match)

            if self._meme_equipe(basket_match.team_1):
                stats = basket_match.stats_domicile()
                opponent_stats = basket_match.stats_exterieur()
                points_for = basket_match.score_team_1
                opponent_points = basket_match.score_team_2
                location = "home"
            elif self._meme_equipe(basket_match.team_2):
                stats = basket_match.stats_exterieur()
                opponent_stats = basket_match.stats_domicile()
                points_for = basket_match.score_team_2
                opponent_points = basket_match.score_team_1
                location = "away"
            else:
                continue

            won = self._meme_equipe(basket_match.equipe_gagnante())
            lost = self._meme_equipe(basket_match.equipe_perdante())
            totals["games"] += 1
            totals["wins"] += 1 if won else 0
            totals["losses"] += 1 if lost else 0
            totals[f"{location}_wins"] += 1 if won else 0
            totals[f"{location}_losses"] += 1 if lost else 0
            totals["points"] += points_for
            totals["points_allowed"] += opponent_points
            totals["estimated_possessions"] += self._number(stats.get("estimated_possessions"))
            totals["opponent_estimated_possessions"] += self._number(
                opponent_stats.get("estimated_possessions")
            )

            for key in totals:
                if key in {
                    "games",
                    "wins",
                    "losses",
                    "home_wins",
                    "home_losses",
                    "away_wins",
                    "away_losses",
                    "points",
                    "points_allowed",
                    "estimated_possessions",
                    "opponent_estimated_possessions",
                }:
                    continue
                totals[key] += self._number(stats.get(key))

        games = int(totals["games"])
        offensive_rating = self._rating(totals["points"], totals["estimated_possessions"])
        defensive_rating = self._rating(
            totals["points_allowed"],
            totals["opponent_estimated_possessions"],
        )
        points_per_possession = self._points_per_possession(
            totals["points"],
            totals["estimated_possessions"],
        )
        points_allowed_per_possession = self._points_per_possession(
            totals["points_allowed"],
            totals["opponent_estimated_possessions"],
        )
        return {
            **totals,
            "home_record": f"{totals['home_wins']}-{totals['home_losses']}",
            "away_record": f"{totals['away_wins']}-{totals['away_losses']}",
            "win_percentage": self._percentage(totals["wins"], games),
            "points_per_game": self._average(totals["points"], games),
            "points_allowed_per_game": self._average(totals["points_allowed"], games),
            "point_difference_per_game": self._average(
                totals["points"] - totals["points_allowed"],
                games,
            ),
            "possessions_per_game": self._average(totals["estimated_possessions"], games),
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
            "field_goal_percentage": self._percentage(
                totals["field_goals_made"],
                totals["field_goals_attempted"],
            ),
            "three_point_percentage": self._percentage(
                totals["three_points_made"],
                totals["three_points_attempted"],
            ),
            "free_throw_percentage": self._percentage(
                totals["free_throws_made"],
                totals["free_throws_attempted"],
            ),
            "rebounds_per_game": self._average(totals["rebounds"], games),
            "assists_per_game": self._average(totals["assists"], games),
            "turnovers_per_game": self._average(totals["turnovers"], games),
        }

    def pourcentage_3_points(
        self, matchs: list[Match] | set[Match], saison: str | None = None
    ) -> float | None:
        """Retourne le pourcentage a 3 points de l'equipe."""
        return cast(
            float | None, self.statistiques_saison(matchs, saison)["three_point_percentage"]
        )

    def bilan_saison(self, matchs: list[Match] | set[Match], saison: str | None = None) -> str:
        """Retourne le bilan victoires-defaites de l'equipe."""
        stats = self.statistiques_saison(matchs, saison)
        return f"{stats['wins']}-{stats['losses']}"

    def bilan_domicile_exterieur(
        self, matchs: list[Match] | set[Match], saison: str | None = None
    ) -> dict[str, str]:
        """Retourne les bilans domicile et exterieur."""
        stats = self.statistiques_saison(matchs, saison)
        return {
            "domicile": str(stats["home_record"]),
            "exterieur": str(stats["away_record"]),
        }

    def _participe_au_match(self, match: Match) -> bool:
        """Indique si l'equipe apparait dans le match."""
        return self._meme_equipe(match.team_1) or self._meme_equipe(match.team_2)

    def _meme_equipe(self, other: object) -> bool:
        """Compare deux equipes par identifiants metier normalises."""
        if other is None:
            return False
        if other is self:
            return True

        own_keys = self._identity_keys(self)
        other_keys = self._identity_keys(other)
        return bool(own_keys.intersection(other_keys))

    @staticmethod
    def _identity_keys(team: object) -> set[str]:
        """Retourne les cles d'identite disponibles pour une equipe."""
        keys: set[str] = set()
        metadata = getattr(team, "metadata", {}) or {}
        for metadata_key in ("team_id", "id", "abbreviation", "short_name"):
            value = metadata.get(metadata_key)
            if value is not None:
                keys.add(str(value).strip().lower())

        for attribute in ("name", "city"):
            value = getattr(team, attribute, None)
            if value is not None:
                keys.add(str(value).strip().lower())

        return {key for key in keys if key}

    @staticmethod
    def _number(value: object) -> int | float:
        """Convertit une valeur numerique ou retourne zero."""
        if value is None:
            return 0
        try:
            return float(cast(Any, value))
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _average(total: int | float, count: int) -> float | None:
        """Retourne une moyenne arrondie ou ``None`` sans observations."""
        if count == 0:
            return None
        return round(float(total) / count, 2)

    @staticmethod
    def _percentage(made: int | float, attempted: int | float) -> float | None:
        """Retourne un ratio reussi/tente ou ``None``."""
        if attempted == 0:
            return None
        return round(float(made) / float(attempted), 3)

    @staticmethod
    def _rating(points: int | float, possessions: int | float) -> float | None:
        """Retourne un rating pour 100 possessions ou ``None``."""
        if possessions == 0:
            return None
        return round(100 * float(points) / float(possessions), 2)

    @staticmethod
    def _points_per_possession(points: int | float, possessions: int | float) -> float | None:
        """Retourne les points par possession ou ``None``."""
        if possessions == 0:
            return None
        return round(float(points) / float(possessions), 3)
