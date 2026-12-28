"""Calculs statistiques generiques pour les competitions sportives."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import TypedDict

from classes.matches.match import Match
from classes.people.team import Team

Number = int | float


StandingRow = TypedDict(
    "StandingRow",
    {
        "team": Team,
        "points": Number,
        "played": int,
        "wins": int,
        "draws": int,
        "losses": int,
        "for": Number,
        "against": Number,
        "diff": Number,
    },
)


class StatistiqueGenerale:
    """Regroupe les calculs statistiques communs a plusieurs sports.

    Cette classe sert de socle reutilisable pour les calculs qui ne dependent
    pas d'un sport particulier : moyennes, pourcentages, extraction d'equipes
    et classements generiques depuis une liste de matchs.
    """

    DEFAULT_POINTS_SYSTEM: Mapping[str, Number] = {"win": 3, "draw": 1, "loss": 0}

    @staticmethod
    def moyenne(total: Number, count: Number) -> float | None:
        """Retourne une moyenne arrondie ou ``None`` si le diviseur est nul."""
        if count == 0:
            return None
        return round(float(total) / float(count), 3)

    @staticmethod
    def pourcentage(partie: Number, total: Number) -> float | None:
        """Retourne un ratio arrondi ou ``None`` si le total est nul."""
        if total == 0:
            return None
        return round(float(partie) / float(total), 3)

    @staticmethod
    def equipes_depuis_matchs(matchs: Iterable[Match]) -> set[Team]:
        """Retourne les equipes presentes dans une collection de matchs."""
        equipes: set[Team] = set()
        for match in matchs:
            if match.team_1 is not None:
                equipes.add(match.team_1)
            if match.team_2 is not None:
                equipes.add(match.team_2)
        return equipes

    @classmethod
    def classement_depuis_matchs(
        cls,
        matchs: Iterable[Match],
        points_system: Mapping[str, Number] | None = None,
        use_score_tiebreakers: bool = True,
    ) -> list[StandingRow]:
        """Construit un classement detaille a partir d'une liste de matchs.

        Parameters
        ----------
        matchs : Iterable[Match]
            Matchs a prendre en compte.
        points_system : Mapping[str, Number], optional
            Points attribues aux victoires, nuls et defaites.
        use_score_tiebreakers : bool, default=True
            Si ``True``, departage par difference de score puis score marque.

        Returns
        -------
        list[StandingRow]
            Lignes triees par points, difference de score, score marque puis
            nom d'equipe.
        """
        points = points_system or cls.DEFAULT_POINTS_SYSTEM
        table: dict[Team, StandingRow] = {}

        def ensure(team: Team) -> StandingRow:
            """Recupere ou initialise la ligne d'une equipe."""
            if team not in table:
                table[team] = {
                    "team": team,
                    "points": 0,
                    "played": 0,
                    "wins": 0,
                    "draws": 0,
                    "losses": 0,
                    "for": 0,
                    "against": 0,
                    "diff": 0,
                }
            return table[team]

        for match in matchs:
            if match.team_1 is None or match.team_2 is None:
                continue

            row_1 = ensure(match.team_1)
            row_2 = ensure(match.team_2)

            row_1["played"] += 1
            row_2["played"] += 1
            row_1["for"] += match.score_team_1
            row_1["against"] += match.score_team_2
            row_2["for"] += match.score_team_2
            row_2["against"] += match.score_team_1

            winner = match.equipe_gagnante()
            if winner == match.team_1:
                row_1["wins"] += 1
                row_2["losses"] += 1
                row_1["points"] += points.get("win", 3)
                row_2["points"] += points.get("loss", 0)
            elif winner == match.team_2:
                row_2["wins"] += 1
                row_1["losses"] += 1
                row_2["points"] += points.get("win", 3)
                row_1["points"] += points.get("loss", 0)
            else:
                row_1["draws"] += 1
                row_2["draws"] += 1
                row_1["points"] += points.get("draw", 1)
                row_2["points"] += points.get("draw", 1)

        rows = list(table.values())
        for row in rows:
            row["diff"] = row["for"] - row["against"]

        if use_score_tiebreakers:
            return sorted(
                rows,
                key=lambda row: (
                    -row["points"],
                    -row["diff"],
                    -row["for"],
                    row["team"].name.lower(),
                ),
            )

        return sorted(rows, key=lambda row: (-row["points"], row["team"].name.lower()))

    @classmethod
    def classement_points_depuis_matchs(
        cls,
        matchs: Iterable[Match],
        points_system: Mapping[str, Number] | None = None,
    ) -> list[tuple[Team, Number]]:
        """Retourne un classement simple sous forme ``(equipe, points)``."""
        return [
            (row["team"], row["points"])
            for row in cls.classement_depuis_matchs(
                matchs,
                points_system,
                use_score_tiebreakers=False,
            )
        ]
