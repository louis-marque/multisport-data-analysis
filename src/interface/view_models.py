"""Preparation des donnees affichees par les interfaces."""

from __future__ import annotations

import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

SRC_DIR = Path(__file__).resolve().parents[1]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from classes.phases.group_display import group_label_from_match  # noqa: E402
from classes.statistics.statistique_generale import StatistiqueGenerale  # noqa: E402


@dataclass
class SearchResult:
    """Resultat de recherche pret a etre affiche par une interface."""

    kind: str
    name: str
    subtitle: str
    obj: object


@dataclass
class StandingSection:
    """Section de classement calculee hors de l'interface."""

    title: str | None = None
    rows: list[dict[str, Any]] | None = None
    message: str | None = None


@dataclass
class TeamSeasonStats:
    """Statistiques basket d'une equipe pour une saison."""

    season: str | None
    stats: dict[str, object]


def object_name(obj: object) -> str:
    """Retourne le nom affichable d'un objet metier."""
    if hasattr(obj, "full_name"):
        return str(obj.full_name())
    return str(getattr(obj, "name", obj))


def coach_names(team: object) -> str:
    """Retourne les noms des coachs d'une equipe ou une chaine vide."""
    names = sorted(object_name(coach) for coach in getattr(team, "coachs", []))
    return ", ".join(names)


def player_names(team: object) -> str:
    """Retourne les noms des joueurs d'une equipe ou une chaine vide."""
    names = sorted(object_name(player) for player in getattr(team, "players", []))
    return ", ".join(names)


def match_sort_key(match: object) -> tuple[bool, object, str, str]:
    """Retourne la cle de tri chronologique d'un match."""
    return (
        getattr(match, "date_match", None) is None,
        getattr(match, "date_match", None),
        str(getattr(match, "stage", "")),
        str(getattr(match, "game_id", "")),
    )


def group_sort_key(label: object) -> tuple[int, int, str]:
    """Retourne la cle de tri d'un libelle de groupe."""
    text = str(label)
    if text.startswith("Journee "):
        try:
            return (0, int(text.split()[1]), text.lower())
        except ValueError:
            return (3, 0, text.lower())
    if text.startswith("RO"):
        try:
            return (1, -int(text[2:].split()[0]), text.lower())
        except ValueError:
            return (3, 0, text.lower())
    if text.startswith("Section "):
        try:
            return (2, int(text.split()[1]), text.lower())
        except ValueError:
            return (3, 0, text.lower())
    return (3, 0, text.lower())


def group_matches_for_navigation(phase: object) -> dict[str, list[Any]]:
    """Regroupe les matchs d'une phase pour la navigation."""
    groups: dict[str, list[Any]] = {}
    phase_metadata = getattr(phase, "metadata", {}) or {}
    group_display = phase_metadata.get("group_display")

    for match in sorted(getattr(phase, "matchs", []), key=match_sort_key):
        round_value = getattr(match, "metadata", {}).get("round") or getattr(match, "stage", None)
        label = group_label_from_match(match, group_display)

        if label is None and getattr(match, "stage", None) not in (None, "", "nan"):
            stage = str(getattr(match, "stage")).strip()
            label = f"Journee {stage}" if stage.isdigit() else stage
        if label is None and round_value not in (None, "", "nan"):
            label = str(round_value).strip()
        groups.setdefault(label or "Matchs", []).append(match)

    return dict(sorted(groups.items(), key=lambda item: group_sort_key(item[0])))


def teams_from_matches(matches: Iterable[Any]) -> set[Any]:
    """Retourne les equipes presentes dans une collection de matchs."""
    return set(StatistiqueGenerale.equipes_depuis_matchs(matches))


def build_standings(matches: Iterable[Any], phase: object | None = None) -> list[dict[str, Any]]:
    """Construit les lignes de classement a partir de matchs."""
    matches_list = list(matches)
    if not matches_list:
        return []

    points_system = getattr(phase, "points_system", {"win": 3, "draw": 1, "loss": 0})
    return [
        dict(row)
        for row in StatistiqueGenerale.classement_depuis_matchs(matches_list, points_system)
    ]


def is_elimination_phase(phase: object) -> bool:
    """Indique si une phase doit etre traitee comme eliminatoire."""
    cls_name = phase.__class__.__name__.lower()
    if "elim" in cls_name:
        return True
    return str(getattr(phase, "sport", "")).lower() == "chess"


def should_split_standings_by_group(phase: object, groups: dict[str, list[Any]]) -> bool:
    """Indique si le classement doit etre separe par groupe."""
    if len(groups) <= 1:
        return False
    metadata = getattr(phase, "metadata", {}) or {}
    if metadata.get("display_by_stage"):
        return False
    if metadata.get("display_section"):
        return False
    return bool(metadata.get("groups") or metadata.get("display_round_group"))


def should_show_selection_standings(phase: object) -> bool:
    """Indique si une selection de matchs peut afficher un classement."""
    metadata = getattr(phase, "metadata", {}) or {}
    if metadata.get("display_by_stage"):
        return False
    if is_elimination_phase(phase):
        return False
    return True


def basketball_conference_standings(phase: object) -> dict[str, list[dict[str, Any]]] | None:
    """Retourne les classements basket par conference si disponibles."""
    if str(getattr(phase, "sport", "")).lower() != "basketball":
        return None
    if hasattr(phase, "classement_par_conference_detaille"):
        try:
            standings = phase.classement_par_conference_detaille()
            return cast(dict[str, list[dict[str, Any]]], standings)
        except Exception:
            return None
    if not hasattr(phase, "classement_par_conference"):
        return None

    try:
        conferences = phase.classement_par_conference()
    except Exception:
        return None

    result: dict[str, list[dict[str, Any]]] = {}
    for conference, standings in conferences.items():
        rows: list[dict[str, Any]] = []
        for team, points in standings:
            rows.append(
                {
                    "team": team,
                    "points": points,
                    "played": "",
                    "wins": "",
                    "draws": "",
                    "losses": "",
                    "diff": "",
                    "for": 0,
                }
            )
        result[conference] = rows
    return result


def phase_standing_sections(phase: object) -> list[StandingSection]:
    """Retourne les sections de classement a afficher pour une phase."""
    if is_elimination_phase(phase):
        return [
            StandingSection(
                message=(
                    "Classement general non affiche pour une phase a elimination directe. "
                    "Consulte les tours et les matchs pour suivre la progression."
                ),
            ),
        ]

    basketball_conferences = basketball_conference_standings(phase)
    if basketball_conferences:
        return [
            StandingSection(title=conference, rows=rows)
            for conference, rows in basketball_conferences.items()
        ]

    groups = group_matches_for_navigation(phase)
    if should_split_standings_by_group(phase, groups):
        return [
            StandingSection(
                title=label,
                rows=build_standings(sorted(matches, key=match_sort_key), phase),
            )
            for label, matches in groups.items()
        ]

    return [
        StandingSection(
            rows=build_standings(
                sorted(getattr(phase, "matchs", []), key=match_sort_key),
                phase,
            ),
        ),
    ]


def competitions_for_team(team: object, competitions: Iterable[Any]) -> list[Any]:
    """Retourne les competitions contenant une equipe."""
    result: list[Any] = []
    for competition in competitions:
        equipes: set[Any] = getattr(competition, "equipes", set())
        if team in equipes:
            result.append(competition)
            continue
        if hasattr(team, "_meme_equipe") and any(team._meme_equipe(other) for other in equipes):
            result.append(competition)
    return result


def teams_for_player(player: object, competitions: Iterable[Any]) -> list[Any]:
    """Retourne les equipes chargees contenant un joueur."""
    teams: list[Any] = []
    for competition in competitions:
        for team in getattr(competition, "equipes", []):
            if player in getattr(team, "players", []) and team not in teams:
                teams.append(team)
    return teams


def basketball_team_season_stats(
    team: object, competitions: Iterable[Any]
) -> list[TeamSeasonStats]:
    """Retourne les statistiques basket d'une equipe par saison."""
    matches: list[Any] = []
    for competition in competitions:
        matches.extend(getattr(competition, "matchs", []))

    if not matches or not hasattr(team, "statistiques_saison"):
        return []

    season_values = {
        str(getattr(match, "metadata", {}).get("season"))
        for match in matches
        if getattr(match, "metadata", {}).get("season") not in (None, "", "nan")
    }
    seasons: list[str | None] = list(sorted(season_values))
    if not seasons:
        seasons = [None]

    rows: list[TeamSeasonStats] = []
    for season in seasons:
        stats = team.statistiques_saison(matches, season)
        if stats["games"] != 0:
            rows.append(TeamSeasonStats(season=season, stats=stats))
    return rows


def search_loaded_objects(query: str, competitions: Iterable[Any]) -> list[SearchResult]:
    """Recherche competitions, equipes et joueurs dans les objets charges."""
    normalized = query.strip().lower()
    if not normalized:
        return []

    results = []
    seen = set()
    for competition in competitions:
        if normalized in str(getattr(competition, "name", "")).lower():
            results.append(
                SearchResult(
                    "Competition",
                    object_name(competition),
                    str(getattr(competition, "sport", "")),
                    competition,
                ),
            )
        for team in getattr(competition, "equipes", []):
            if id(team) not in seen and normalized in object_name(team).lower():
                seen.add(id(team))
                results.append(
                    SearchResult("Equipe", object_name(team), str(getattr(team, "sport", "")), team)
                )
            for player in getattr(team, "players", []):
                if id(player) not in seen and normalized in object_name(player).lower():
                    seen.add(id(player))
                    results.append(
                        SearchResult("Joueur", object_name(player), object_name(team), player)
                    )
    return results
