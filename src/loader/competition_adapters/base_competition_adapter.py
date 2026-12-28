"""Base commune des adaptateurs de competitions."""

from __future__ import annotations

from datetime import date
from typing import Any

from classes.matches.match import Match
from classes.competitions.tournoi import Tournoi
from classes.competitions.competition_basket import CompetitionBasket
from classes.people.team import Team
from classes.phases.groupe_phase import Phase_groupe
from classes.phases.groupe_phase_basket import Phase_groupe_basket
from classes.phases.direct_elimination import Elim_directe
from loader.loaders_propres.match_loader import MatchLoader


class BaseCompetitionAdapter:
    """Construit les competitions et leurs phases depuis des matchs."""

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise l'adaptateur avec sa configuration."""
        self.name = config["name"]
        self.sport = config["sport"]
        self.sexe = config["sexe"]
        self.best_of = config.get("best_of", 1)
        self.metadata = config.get("metadata", {})
        self.match_config = config["match_config"]
        self.points_system = config.get("points_system", {"win": 3, "draw": 1, "loss": 0})
        self.split_keys = config.get("split_keys", [])
        self.split_label_keys = config.get("split_label_keys", [])
        self.phase_rules = config.get("phase_rules", {})
        self.default_unknown_phase = config.get("default_unknown_phase", "group")
        self.competition_class = self.get_competition_class(config)

    def get_competition_class(self, config: dict[str, Any]) -> type[Tournoi]:
        """Retourne la classe de competition a instancier."""
        return CompetitionBasket if config.get("competition_type") == "basketball" else Tournoi

    @staticmethod
    def normalize(value: object) -> str | None:
        """Nettoie une valeur brute issue des donnees."""
        if value is None:
            return None
        value = str(value).strip()
        if value == "" or value.lower() == "nan":
            return None
        return value

    @staticmethod
    def equipes_from_matchs(matchs: list[Match]) -> set[Team]:
        """Retourne toutes les equipes presentes dans une liste de matchs."""
        equipes: set[Team] = set()
        for match in matchs:
            if match.team_1 is not None:
                equipes.add(match.team_1)
            if match.team_2 is not None:
                equipes.add(match.team_2)
        return equipes

    @staticmethod
    def dates_from_matchs(matchs: list[Match]) -> tuple[date, date]:
        """Retourne les dates extremes des matchs."""
        dates = [m.date_match for m in matchs if m.date_match is not None]
        if not dates:
            default_date = date(1900, 1, 1)
            return default_date, default_date
        return min(dates), max(dates)

    def is_group_match(self, match: Match) -> bool:
        """Indique si un match appartient a une phase de groupes."""
        stage = self.normalize(match.stage)
        group_keys = self.phase_rules.get("group_metadata_keys", ["group"])
        group_value = None
        for key in group_keys:
            group_value = self.normalize(match.metadata.get(key))
            if group_value is not None:
                break

        if self.phase_rules.get("use_group_metadata", True) and group_value is not None:
            return True

        group_stage_values = {
            str(value).strip().lower() for value in self.phase_rules.get("group_stage_values", [])
        }
        if stage is not None and stage.lower() in group_stage_values:
            return True

        if stage is None:
            return False

        stage_lower = stage.lower()
        keywords = tuple(self.phase_rules.get("group_stage_contains", ()))
        if not keywords:
            keywords = ("group", "pool", "preliminary", "regular_season", "regular season")
        return any(k in stage_lower for k in keywords)

    def is_elimination_match(self, match: Match) -> bool:
        """Indique si un match appartient a une phase finale."""
        if self.is_group_match(match):
            return False

        stage = self.normalize(match.stage)
        round_value = self.normalize(match.metadata.get("round"))

        elim_stage_values = {
            str(value).strip().lower()
            for value in self.phase_rules.get("elimination_stage_values", [])
        }
        if stage is not None and stage.lower() in elim_stage_values:
            return True

        if stage is not None:
            stage_lower = stage.lower()
            elim_stage_keywords = tuple(self.phase_rules.get("elimination_stage_contains", ()))
            if not elim_stage_keywords:
                elim_stage_keywords = (
                    "knockout",
                    "playoff",
                    "quarter",
                    "semi",
                    "final",
                    "bronze",
                    "gold medal",
                )
            if any(k in stage_lower for k in elim_stage_keywords):
                return True

        elim_rounds = {
            "RO128",
            "RO64",
            "RO32",
            "RO16",
            "RO8",
            "RO4",
            "RO2",
            "QF",
            "SF",
            "F",
            "R1",
            "R2",
            "CF",
            "3P",
        }
        elim_rounds.update(self.phase_rules.get("elimination_round_values", []))
        return round_value in elim_rounds

    def build_groupes_dict(self, matchs: list[Match]) -> dict[str, set[Team]]:
        """Construit le dictionnaire des groupes."""
        groupes: dict[str, set[Team]] = {}
        group_keys = self.phase_rules.get("group_metadata_keys", ["group"])

        for match in matchs:
            groupe = None
            for key in group_keys:
                groupe = self.normalize(match.metadata.get(key))
                if groupe is not None:
                    break
            if groupe is None:
                continue

            if groupe not in groupes:
                groupes[groupe] = set()

            if match.team_1 is not None:
                groupes[groupe].add(match.team_1)
            if match.team_2 is not None:
                groupes[groupe].add(match.team_2)

        return dict(sorted(groupes.items()))

    def infer_nb_matchs_par_equipe(
        self, groupes: dict[str, set[Team]], nb_equipes_total: int
    ) -> int:
        """Deduit le nombre de matchs par equipe attendu."""
        if groupes:
            tailles = [len(equipes) for equipes in groupes.values() if equipes]
            if tailles:
                return max(tailles[0] - 1, 0)

        if nb_equipes_total > 1:
            return nb_equipes_total - 1

        return 0

    def infer_nb_qualifies(self, groupes: dict[str, set[Team]]) -> int:
        """Deduit le nombre de qualifies d'une phase de groupes."""
        if not groupes:
            return 0

        tailles = [len(equipes) for equipes in groupes.values() if equipes]
        if not tailles:
            return 0

        if tailles[0] == 4:
            return 2

        return 0

    def build_base_competition(
        self,
        name: str,
        matchs: list[Match],
        metadata: dict[str, object] | None = None,
    ) -> Tournoi:
        """Construit l'objet competition de base."""
        equipes = self.equipes_from_matchs(matchs)
        date_debut, date_fin = self.dates_from_matchs(matchs)

        return self.competition_class(
            name=name,
            sport=self.sport,
            equipes=equipes,
            date_debut=date_debut,
            date_fin=date_fin,
            matchs=set(matchs),
            sexe=self.sexe,
            best_of=self.best_of,
            phases=[],
            metadata=metadata or {},
        )

    def group_phase_class(self) -> type[Phase_groupe]:
        """Retourne la classe de phase de groupes a utiliser."""
        sport_normalized = str(self.sport).strip().lower()
        return Phase_groupe_basket if sport_normalized == "basketball" else Phase_groupe

    def build_group_phase(self, matchs: list[Match]) -> Phase_groupe:
        """Construit une phase de groupes ou de championnat."""
        equipes = self.equipes_from_matchs(matchs)
        date_debut, date_fin = self.dates_from_matchs(matchs)
        groupes = self.build_groupes_dict(matchs)
        metadata: dict[str, object] = {
            "groups": list(groupes.keys()),
            "group_display": self.phase_rules.get(
                "group_display", {"mode": "metadata", "keys": ["group"]}
            ),
        }
        for legacy_key in ("display_by_stage", "display_round_group", "display_section"):
            if self.phase_rules.get(legacy_key, False):
                metadata[legacy_key] = True

        phase_name = "Phase de championnat" if not groupes else "Phase de groupes"
        if self.phase_rules.get("display_section", False):
            phase_name = "Sections qualificatives"

        return self.group_phase_class()(
            name=phase_name,
            sport=self.sport,
            equipes=equipes,
            date_debut=date_debut,
            date_fin=date_fin,
            matchs=set(matchs),
            sexe=self.sexe,
            nb_matchs=self.infer_nb_matchs_par_equipe(groupes, len(equipes)),
            groupes=groupes,
            points={},
            best_of=self.best_of,
            nb_qualifies=self.infer_nb_qualifies(groupes),
            nb_relegues=0,
            metadata=metadata,
            points_system=self.points_system,
        )

    def build_direct_elimination(self, matchs: list[Match]) -> Elim_directe:
        """Construit une phase a elimination directe."""
        equipes = self.equipes_from_matchs(matchs)
        date_debut, date_fin = self.dates_from_matchs(matchs)

        rounds_set: set[str] = set()
        for match in matchs:
            round_value = self.normalize(match.metadata.get("round")) or self.normalize(match.stage)
            if round_value is not None:
                rounds_set.add(round_value)
        rounds = sorted(rounds_set, key=lambda r: Elim_directe.ordre_tour_static(r))

        return Elim_directe(
            name="Phase finale",
            sport=self.sport,
            equipes=equipes,
            date_debut=date_debut,
            date_fin=date_fin,
            matchs=set(matchs),
            sexe=self.sexe,
            nb_tours=len(rounds),
            best_of=self.best_of,
            classement=False,
            petite_finale=False,
            metadata={"rounds": rounds},
        )

    def attach_detected_phases(self, competition: Tournoi, matchs: list[Match]) -> Tournoi:
        """Ajoute les phases detectees a une competition."""
        group_matchs = [m for m in matchs if self.is_group_match(m)]
        elim_matchs = [m for m in matchs if self.is_elimination_match(m)]
        detected_matchs = set(group_matchs) | set(elim_matchs)
        unknown_matchs = [m for m in matchs if m not in detected_matchs]

        if unknown_matchs and self.default_unknown_phase == "group":
            group_matchs.extend(unknown_matchs)
        elif unknown_matchs and self.default_unknown_phase == "elimination":
            elim_matchs.extend(unknown_matchs)

        if group_matchs:
            competition.ajouter_phase(self.build_group_phase(group_matchs))

        if elim_matchs:
            competition.ajouter_phase(self.build_direct_elimination(elim_matchs))

        if not group_matchs and not elim_matchs:
            competition.ajouter_phase(self.build_group_phase(matchs))

        return competition

    def load_competitions(self) -> list[Tournoi]:
        """Charge toutes les competitions decrites par la configuration."""
        if self.split_keys:
            return self.load_many(self.split_keys)
        return [self.load()]

    def load(self) -> Tournoi:
        """Charge une competition unique."""
        matchs = MatchLoader(self.match_config).load()

        if not matchs:
            raise ValueError("Aucun match trouve pour construire la competition")

        competition = self.build_base_competition(
            name=self.name,
            matchs=matchs,
            metadata=self.metadata,
        )

        return self.attach_detected_phases(competition, matchs)

    def first_metadata_value(self, matchs: list[Match], key: str) -> str | None:
        """Retourne la premiere valeur exploitable pour une cle de metadata."""
        for match in matchs:
            value = self.normalize(match.metadata.get(key))
            if value is not None:
                return value
        return None

    def split_name_suffixes(
        self,
        group_key: tuple[str | None, ...],
        group_matchs: list[Match],
        meta: dict[str, object],
    ) -> list[str]:
        """Construit les suffixes lisibles d'une competition decoupee."""
        suffixes = []

        for key in self.split_label_keys:
            value = self.first_metadata_value(group_matchs, key)
            if value is not None:
                meta[key] = value
                suffixes.append(value)

        if suffixes:
            return suffixes

        return [str(value) for value in group_key]

    def load_many(self, split_keys: list[str]) -> list[Tournoi]:
        """Charge plusieurs competitions en separant les matchs."""
        matchs = MatchLoader(self.match_config).load()

        if not matchs:
            raise ValueError("Aucun match trouve pour construire les competitions")

        groupes: dict[tuple[str | None, ...], list[Match]] = {}

        for match in matchs:
            group_key = tuple(self.normalize(match.metadata.get(key)) for key in split_keys)
            groupes.setdefault(group_key, []).append(match)

        competitions = []

        for group_key, group_matchs in groupes.items():
            meta: dict[str, object] = dict(self.metadata)

            for key, value in zip(split_keys, group_key):
                meta[key] = value

            suffixes = self.split_name_suffixes(group_key, group_matchs, meta)

            competition = self.build_base_competition(
                name=f"{self.name} - {' / '.join(suffixes)}",
                matchs=group_matchs,
                metadata=meta,
            )

            competitions.append(self.attach_detected_phases(competition, group_matchs))

        competitions.sort(key=lambda c: c.name)
        return competitions
