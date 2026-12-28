"""Base commune des adaptateurs de matchs."""

from __future__ import annotations

from datetime import date
from typing import Any, cast

import pandas as pd

from classes.matches.match import Match
from classes.people.team import Team


class BaseMatchAdapter:
    """Convertit une ligne CSV en arguments de construction de match.

    Les classes filles ne redefinissent que les differences sportives. Par
    exemple, le tennis lit un score texte ``"6-4 7-6(2)"`` alors que le
    badminton lit plusieurs colonnes de games comme ``"21-10"``, ``"18-21"``
    et ``"21-19"``.

    Parameters
    ----------
    config : dict
        Configuration du loader de match.

    Attributes
    ----------
    columns : dict
        Colonnes CSV utilisees par l'adaptateur.
    metadata_mapping : dict
        Colonnes CSV conservees dans ``Match.metadata``.

    Notes
    -----
    L'identifiant du match n'est pas lu depuis le CSV : il est cree par la
    classe :class:`Match`. Si une colonne source est necessaire pour une regle
    temporaire de chargement, elle doit etre lue puis jetee.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise l'adaptateur avec sa configuration."""
        self.config = config
        self.columns = config["columns"]
        self.metadata_mapping = config.get("metadata", {})
        self.metadata_lookup_configs: dict[str, dict[str, str]] = config.get("metadata_lookups", {})
        self.metadata_lookup_maps = self.build_metadata_lookup_maps()

    @staticmethod
    def normalize(value: object) -> str | None:
        """Nettoie une valeur brute issue des donnees.

        Examples
        --------
        >>> BaseMatchAdapter.normalize("  BOS  ")
        'BOS'
        """
        if pd.isna(cast(Any, value)):
            return None
        value = str(value).strip()
        return value if value != "" else None

    @staticmethod
    def parse_int(value: object) -> int:
        """Convertit une valeur en entier.

        Les CSV stockent parfois les entiers sous forme de flottants textes.
        ``"42"``, ``"42.0"`` et ``42.0`` deviennent donc tous ``42``. Une
        valeur absente ou illisible retourne ``0``.

        Examples
        --------
        >>> BaseMatchAdapter.parse_int("42.0")
        42
        """
        if pd.isna(cast(Any, value)):
            return 0
        try:
            return int(float(cast(Any, value)))
        except (ValueError, TypeError):
            return 0

    @staticmethod
    def parse_number(value: object) -> int | float:
        """Convertit une valeur en nombre en conservant les decimales utiles.

        Examples
        --------
        >>> BaseMatchAdapter.parse_number("0.5")
        0.5
        """
        if pd.isna(cast(Any, value)):
            return 0
        try:
            number = float(cast(Any, value))
        except (ValueError, TypeError):
            return 0
        return int(number) if number.is_integer() else number

    @staticmethod
    def parse_date(value: object) -> date | None:
        """Convertit une valeur en date si possible.

        Examples
        --------
        >>> BaseMatchAdapter.parse_date("20240101").isoformat()
        '2024-01-01'
        """
        if pd.isna(cast(Any, value)):
            return None
        text = str(value).strip()
        if text.endswith(".0"):
            text = text[:-2]
        if len(text) == 8 and text.isdigit():
            try:
                return pd.to_datetime(text, format="%Y%m%d").date()
            except (ValueError, TypeError):
                return None
        try:
            return cast(date, pd.to_datetime(cast(Any, value)).date())
        except (ValueError, TypeError):
            return None

    @staticmethod
    def parse_match_score(score_text: str | None) -> tuple[int, int]:
        """Transforme un score de tennis en nombre de sets gagnes.

        Parameters
        ----------
        score_text : str or None
            Score texte du match.

        Returns
        -------
        tuple[int, int]
            Nombre de sets gagnes par chaque participant.

        Notes
        -----
        Les points de tie-break entre parentheses sont ignores, car seul le
        vainqueur de chaque set est necessaire pour construire le score final.

        Examples
        --------
        >>> BaseMatchAdapter.parse_match_score("6-4 7-6(2)")
        (2, 0)
        """
        if score_text is None:
            return 0, 0

        score_team_1 = 0
        score_team_2 = 0

        for raw_set in str(score_text).split():
            set_score = raw_set.split("(")[0]
            if "-" not in set_score:
                continue

            left, right = set_score.split("-", 1)
            try:
                left_score = int(left)
                right_score = int(right)
            except ValueError:
                continue

            if left_score > right_score:
                score_team_1 += 1
            elif right_score > left_score:
                score_team_2 += 1

        return score_team_1, score_team_2

    @staticmethod
    def parse_game_scores(row: pd.Series[Any], score_columns: list[str]) -> tuple[int, int]:
        """Transforme des scores de games en nombre de games gagnes.

        Parameters
        ----------
        row : pandas.Series
            Ligne CSV du match.
        score_columns : list[str]
            Colonnes contenant les scores de games.

        Returns
        -------
        tuple[int, int]
            Nombre de games gagnes par chaque participant.

        Examples
        --------
        >>> row = pd.Series({"g1": "21-10", "g2": "18-21", "g3": "21-19"})
        >>> BaseMatchAdapter.parse_game_scores(row, ["g1", "g2", "g3"])
        (2, 1)
        """
        score_team_1 = 0
        score_team_2 = 0

        for column in score_columns:
            if column not in row.index or pd.isna(row[column]):
                continue

            value = str(row[column]).strip()
            if "-" not in value:
                continue

            left, right = value.split("-", 1)
            try:
                left_score = int(left)
                right_score = int(right)
            except ValueError:
                continue

            if left_score > right_score:
                score_team_1 += 1
            elif right_score > left_score:
                score_team_2 += 1

        return score_team_1, score_team_2

    def needs_source_reference(self) -> bool:
        """Indique si une valeur source est necessaire pendant le chargement.

        Par defaut, les identifiants CSV sont ignores. Une classe fille peut
        retourner ``True`` pour lire une colonne temporairement, sans la stocker
        dans le match ni dans ses metadata.
        """
        return False

    def build_source_reference(self, row: pd.Series[Any]) -> str | None:
        """Retourne une valeur source temporaire quand l'adaptateur en a besoin.

        Notes
        -----
        L'adaptateur basket peut lire temporairement la colonne NBA ``game_id``
        pour deduire la phase de saison, puis jeter cette valeur.
        """
        source_reference_columns = self.columns.get("source_reference_columns")
        if source_reference_columns:
            parts: list[str] = []
            for column in source_reference_columns:
                if column in row.index:
                    value = row[column]
                    if not pd.isna(value):
                        parts.append(str(value).strip())
            if parts:
                return "_".join(parts)

        source_reference = self.columns.get("source_reference")
        if source_reference in row.index:
            value = row[source_reference]
            if not pd.isna(value):
                return str(value).strip()

        return None

    def build_score(self, row: pd.Series[Any]) -> tuple[int | float, int | float]:
        """Retourne le score interprete de la ligne.

        C'est le comportement standard pour les CSV avec deux colonnes directes,
        par exemple ``score_team_1 = 3`` et ``score_team_2 = 1``. Les classes
        filles le remplacent quand le score est encode autrement.
        """
        return (
            self.parse_number(row[self.columns["score_team_1"]]),
            self.parse_number(row[self.columns["score_team_2"]]),
        )

    def build_metadata_lookup_maps(self) -> dict[str, dict[str, object]]:
        """Charge les tables de correspondance de metadata."""
        lookup_maps: dict[str, dict[str, object]] = {}

        for metadata_key, lookup_config in self.metadata_lookup_configs.items():
            df = pd.read_csv(lookup_config["csv_path"])
            values: dict[str, object] = {}

            for _, lookup_row in df.iterrows():
                key = self.normalize(lookup_row[lookup_config["lookup_key"]])
                if key is None:
                    continue

                value = lookup_row[lookup_config["lookup_value"]]
                values[key] = None if pd.isna(cast(Any, value)) else value

            lookup_maps[metadata_key] = values

        return lookup_maps

    def build_date(self, row: pd.Series[Any]) -> date | None:
        """Retourne la date du match."""
        if "date_match" not in self.columns:
            return None
        return self.parse_date(row[self.columns["date_match"]])

    def build_stage(self, row: pd.Series[Any]) -> str | None:
        """Retourne la phase ou journee du match."""
        if "stage" in self.columns:
            return self.normalize(row[self.columns["stage"]])
        if "stage" in self.metadata_mapping:
            stage_column = self.metadata_mapping["stage"]
            if stage_column in row.index:
                return self.normalize(row[stage_column])
        return None

    def build_metadata(self, row: pd.Series[Any]) -> dict[str, object]:
        """Retourne les metadata conservees depuis la ligne.

        Seules les colonnes declarees dans ``config["metadata"]`` sont gardees.
        Les colonnes d'identifiant du CSV ne doivent pas y etre ajoutees : les
        identifiants des objets sont crees par les classes.
        """
        metadata: dict[str, object] = {}
        for key, column in self.metadata_mapping.items():
            if column in row.index:
                value = row[column]
                metadata[key] = None if pd.isna(value) else value
            else:
                metadata[key] = None

        if self.config.get("score_label") is not None:
            metadata["score_label"] = self.config["score_label"]

        for key, lookup_config in self.metadata_lookup_configs.items():
            source_column = lookup_config["source_column"]
            source_value = (
                self.normalize(row[source_column]) if source_column in row.index else None
            )
            metadata[key] = (
                self.metadata_lookup_maps.get(key, {}).get(source_value)
                if source_value is not None
                else None
            )

        return metadata

    def extra_match_kwargs(self) -> dict[str, object]:
        """Retourne les arguments supplementaires de la classe de match."""
        return {}

    def create_match(self, match_kwargs: dict[str, Any]) -> Match:
        """Cree l'objet match final.

        Les adaptateurs specialises remplacent cette methode quand ils doivent
        instancier une sous-classe, par exemple ``GameBasket`` ou
        ``MatchLeagueOfLegends``.
        """
        return Match(**match_kwargs)

    def post_process(
        self,
        source_reference: str | None,
        stage: str | None,
        metadata: dict[str, object],
    ) -> tuple[str | None, dict[str, object]]:
        """Ajuste stage et metadata apres lecture de la ligne.

        Les classes filles peuvent utiliser ``source_reference`` pour une regle
        temporaire. Exemple : le basket deduit ``regular_season`` ou
        ``playoffs`` depuis un identifiant NBA, mais ne conserve jamais cet
        identifiant.
        """
        return stage, metadata

    def build_match(
        self,
        _row_index: object,
        row: pd.Series[Any],
        team_1: Team,
        team_2: Team,
    ) -> Match:
        """Construit l'objet match final.

        Le dictionnaire transmis a ``create_match`` ne contient volontairement
        pas de ``game_id`` : la classe de match cree son propre identifiant.
        """
        source_reference = (
            self.build_source_reference(row) if self.needs_source_reference() else None
        )
        score_team_1, score_team_2 = self.build_score(row)
        stage = self.build_stage(row)
        metadata = self.build_metadata(row)
        stage, metadata = self.post_process(source_reference, stage, metadata)

        match_kwargs: dict[str, Any] = {
            "team_1": team_1,
            "team_2": team_2,
            "score_team_1": score_team_1,
            "score_team_2": score_team_2,
            "date_match": self.build_date(row),
            "stage": stage,
            "metadata": metadata,
        }
        match_kwargs.update(self.extra_match_kwargs())
        return self.create_match(match_kwargs)
