"""Specialisation de Tournoi pour les competitions de basket."""

from __future__ import annotations

from typing import Any, Protocol, cast

from classes.matches.match import Match
from classes.people.team import Team
from classes.phases.groupe_phase_basket import Phase_groupe_basket
from classes.competitions.tournoi import Tournoi

BasketRow = dict[str, Any]


class _BasketballMatch(Protocol):
    """Interface minimale des matchs de basket agreges par la competition."""

    team_1: Team | None
    team_2: Team | None
    score_team_1: int | float
    score_team_2: int | float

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


class CompetitionBasket(Tournoi):
    """Competition de basket avec statistiques domicile/exterieur."""

    NBA_CONFERENCES = Phase_groupe_basket.NBA_CONFERENCES

    def matchs_domicile(self, equipe: Team) -> list[Match]:
        """Retourne les matchs joues a domicile par une equipe."""
        return sorted(
            [match for match in self.matchs if self._meme_equipe(match.team_1, equipe)],
            key=lambda match: (match.date_match is None, match.date_match, match.game_id),
        )

    def matchs_exterieur(self, equipe: Team) -> list[Match]:
        """Retourne les matchs joues a l'exterieur par une equipe."""
        return sorted(
            [match for match in self.matchs if self._meme_equipe(match.team_2, equipe)],
            key=lambda match: (match.date_match is None, match.date_match, match.game_id),
        )

    def classement_domicile(self) -> list[BasketRow]:
        """Classe les equipes selon leurs resultats a domicile."""
        return self._classement_basket("home")

    def classement_exterieur(self) -> list[BasketRow]:
        """Classe les equipes selon leurs resultats a l'exterieur."""
        return self._classement_basket("away")

    def classement_basket(self) -> list[BasketRow]:
        """Classe les equipes selon l'ensemble des matchs."""
        return self._classement_basket("all")

    def classement_general(self) -> list[BasketRow]:
        """Classe les equipes selon l'ensemble des matchs."""
        return self.classement_basket()

    def classement_par_conference(self) -> dict[str, list[BasketRow]]:
        """Classe les equipes par conference sur tous les matchs."""
        return self._classement_par_conference("all")

    def classement_domicile_par_conference(self) -> dict[str, list[BasketRow]]:
        """Classe les equipes par conference sur les matchs a domicile."""
        return self._classement_par_conference("home")

    def classement_exterieur_par_conference(self) -> dict[str, list[BasketRow]]:
        """Classe les equipes par conference sur les matchs a l'exterieur."""
        return self._classement_par_conference("away")

    def statistiques_competition(self) -> dict[str, object]:
        """Retourne les statistiques principales de la competition."""
        rows = self.classement_basket()
        if not rows:
            return {
                "matchs": 0,
                "points_par_match": None,
                "meilleure_attaque": None,
                "meilleure_defense": None,
                "meilleur_net_rating": None,
                "meilleur_differentiel_points_par_possession": None,
                "meilleur_pourcentage_3_points": None,
            }

        total_points = sum(match.score_team_1 + match.score_team_2 for match in self.matchs)
        return {
            "matchs": len(self.matchs),
            "points_par_match": self._average(total_points, len(self.matchs)),
            "meilleure_attaque": max(
                [row for row in rows if row["points_per_possession"] is not None],
                key=lambda row: row["points_per_possession"],
                default=None,
            ),
            "meilleure_defense": min(
                [row for row in rows if row["points_allowed_per_possession"] is not None],
                key=lambda row: row["points_allowed_per_possession"],
                default=None,
            ),
            "meilleur_net_rating": max(
                [row for row in rows if row["net_points_per_possession"] is not None],
                key=lambda row: row["net_points_per_possession"],
                default=None,
            ),
            "meilleur_differentiel_points_par_possession": max(
                [row for row in rows if row["net_points_per_possession"] is not None],
                key=lambda row: row["net_points_per_possession"],
                default=None,
            ),
            "meilleur_pourcentage_3_points": max(
                [row for row in rows if row["three_point_percentage"] is not None],
                key=lambda row: row["three_point_percentage"],
                default=None,
            ),
        }

    def _classement_basket(self, location: str) -> list[BasketRow]:
        """Construit le classement basket pour un type de localisation."""
        rows: list[BasketRow] = []
        for equipe in self.equipes:
            row = self._stats_equipe(equipe, location)
            if row["played"] > 0:
                row["conference"] = self._conference_for_team(equipe)
                rows.append(row)
        return sorted(
            rows,
            key=lambda row: (
                -cast(float, row["win_percentage"]),
                -cast(int, row["wins"]),
                -cast(float, row["point_difference"]),
                cast(Team, row["team"]).name.lower(),
            ),
        )

    def _classement_par_conference(self, location: str) -> dict[str, list[BasketRow]]:
        """Regroupe le classement basket par conference NBA."""
        conferences: dict[str, list[BasketRow]] = {}
        for row in self._classement_basket(location):
            conference = row.get("conference") or "Sans conference"
            conferences.setdefault(conference, []).append(row)

        order = {"East": 0, "West": 1, "Sans conference": 2}
        return dict(sorted(conferences.items(), key=lambda item: (order.get(item[0], 99), item[0])))

    def _stats_equipe(self, equipe: Team, location: str) -> BasketRow:
        """Agrege les statistiques d'une equipe selon la localisation."""
        totals: dict[str, float] = {
            "field_goals_made": 0,
            "field_goals_attempted": 0,
            "three_points_made": 0,
            "three_points_attempted": 0,
            "free_throws_made": 0,
            "free_throws_attempted": 0,
            "rebounds": 0,
            "assists": 0,
            "turnovers": 0,
            "estimated_possessions": 0,
            "opponent_estimated_possessions": 0,
        }
        played = wins = losses = 0
        points_for: float = 0
        points_against: float = 0

        for match in self.matchs:
            side = self._side_for_team(match, equipe)
            if side is None:
                continue
            if location != "all" and side != location:
                continue

            basket_match = cast(_BasketballMatch, match)
            stats = (
                basket_match.stats_domicile() if side == "home" else basket_match.stats_exterieur()
            )
            opponent_stats = (
                basket_match.stats_exterieur() if side == "home" else basket_match.stats_domicile()
            )
            own_score = basket_match.score_team_1 if side == "home" else basket_match.score_team_2
            opponent_score = (
                basket_match.score_team_2 if side == "home" else basket_match.score_team_1
            )

            played += 1
            points_for += own_score
            points_against += opponent_score
            wins += 1 if self._meme_equipe(basket_match.equipe_gagnante(), equipe) else 0
            losses += 1 if self._meme_equipe(basket_match.equipe_perdante(), equipe) else 0

            totals["estimated_possessions"] += self._number(stats.get("estimated_possessions"))
            totals["opponent_estimated_possessions"] += self._number(
                opponent_stats.get("estimated_possessions")
            )
            for key in totals:
                if key in {"estimated_possessions", "opponent_estimated_possessions"}:
                    continue
                totals[key] += self._number(stats.get(key))

        offensive_rating = self._rating(points_for, totals["estimated_possessions"])
        defensive_rating = self._rating(points_against, totals["opponent_estimated_possessions"])
        points_per_possession = self._points_per_possession(
            points_for,
            totals["estimated_possessions"],
        )
        points_allowed_per_possession = self._points_per_possession(
            points_against,
            totals["opponent_estimated_possessions"],
        )
        return {
            "team": equipe,
            "played": played,
            "wins": wins,
            "losses": losses,
            "win_percentage": self._average(wins, played) or 0,
            "points_for": points_for,
            "points_against": points_against,
            "point_difference": points_for - points_against,
            "points_per_game": self._average(points_for, played),
            "points_allowed_per_game": self._average(points_against, played),
            "point_difference_per_game": self._average(points_for - points_against, played),
            "possessions_per_game": self._average(totals["estimated_possessions"], played),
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
            "rebounds_per_game": self._average(totals["rebounds"], played),
            "assists_per_game": self._average(totals["assists"], played),
            "turnovers_per_game": self._average(totals["turnovers"], played),
        }

    def _side_for_team(self, match: Match, equipe: Team) -> str | None:
        """Retourne le cote domicile/exterieur de l'equipe dans le match."""
        if self._meme_equipe(match.team_1, equipe):
            return "home"
        if self._meme_equipe(match.team_2, equipe):
            return "away"
        return None

    def _conference_for_team(self, equipe: Team) -> str | None:
        """Retourne la conference NBA associee a l'equipe."""
        return self.NBA_CONFERENCES.get(getattr(equipe, "name", ""))

    @staticmethod
    def _meme_equipe(left: object, right: object) -> bool:
        """Compare deux equipes par leurs cles d'identite."""
        if left is None or right is None:
            return False
        if left is right:
            return True
        return bool(
            CompetitionBasket._identity_keys(left).intersection(
                CompetitionBasket._identity_keys(right)
            )
        )

    @staticmethod
    def _identity_keys(team: object) -> set[str]:
        """Retourne les cles d'identite disponibles pour une equipe."""
        keys: set[str] = set()
        metadata = getattr(team, "metadata", {}) or {}
        for metadata_key in ("team_id", "id", "abbreviation", "short_name"):
            value = metadata.get(metadata_key)
            if value is not None:
                keys.add(str(value).strip().lower())
        name = getattr(team, "name", None)
        if name is not None:
            keys.add(str(name).strip().lower())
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
    def _average(total: int | float, count: int | float) -> float | None:
        """Retourne une moyenne arrondie ou ``None``."""
        if count == 0:
            return None
        return round(float(total) / count, 3)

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

    def to_dict(self) -> dict[str, Any]:
        """Convertit la competition en dictionnaire enrichi."""
        data = super().to_dict()
        data["basketball_stats"] = self.statistiques_competition()
        return data
