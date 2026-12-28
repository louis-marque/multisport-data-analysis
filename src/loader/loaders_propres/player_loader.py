"""Chargement des joueurs depuis les fichiers CSV."""

from datetime import date
from typing import Any, cast

import pandas as pd
from classes.people.player import Player
from loader.loaders_propres.value_mapper import apply_value_map


class PlayerLoader:
    """Charge des joueurs a partir d'une configuration.

    Parameters
    ----------
    config : dict
        Configuration contenant le chemin CSV, les colonnes a lire et les
        metadata a conserver.

    Attributes
    ----------
    csv_path : str
        Chemin du fichier CSV a charger.
    columns : dict
        Correspondance entre champs metier et colonnes CSV.
    metadata_mapping : dict
        Colonnes a conserver dans ``Player.metadata``.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        self.csv_path = config["csv_path"]
        self.columns = config["columns"]
        self.metadata_mapping = config.get("metadata", {})
        self.value_maps = config.get("value_maps", {})
        self.units = config.get("units", {})

    @staticmethod
    def _normalize(value: object) -> str | None:
        """Nettoie une valeur brute issue des donnees."""
        if pd.isna(cast(Any, value)):
            return None
        value = str(value).strip()
        return value if value != "" else None

    @staticmethod
    def _split_name(name: str | None) -> tuple[str | None, str | None]:
        """Separe un nom complet en prenom et nom."""
        if name is None:
            return None, None

        parts = name.strip().split()
        if len(parts) == 0:
            return None, None
        if len(parts) == 1:
            return parts[0], ""
        return parts[0], " ".join(parts[1:])

    @staticmethod
    def _parse_birthdate(value: object) -> date | None:
        """Convertit une valeur brute dans le format attendu."""
        if pd.isna(cast(Any, value)):
            return None
        try:
            return cast(date, pd.to_datetime(cast(Any, value)).date())
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _parse_int(value: object) -> int | None:
        """Convertit une valeur brute dans le format attendu."""
        if pd.isna(cast(Any, value)):
            return None
        try:
            return int(cast(Any, value))
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _convert_height(value: object, unit: str | None = None) -> int | None:
        """Convertit une taille vers les centimetres.

        Parameters
        ----------
        value : object
            Taille lue dans le CSV.
        unit : str, optional
            Unite declaree dans le mapping. ``"feet_inches"`` permet de lire
            les valeurs de type ``"6-8"``.

        Returns
        -------
        int or None
            Taille en centimetres, ou ``None`` si elle est absente.
        """
        if pd.isna(cast(Any, value)):
            return None

        text = str(value).strip()
        if text == "":
            return None

        if unit == "feet_inches":
            parts = text.split("-")
            if len(parts) != 2:
                return None
            try:
                feet = int(parts[0])
                inches = int(parts[1])
            except ValueError:
                return None
            return round((feet * 12 + inches) * 2.54)

        try:
            return int(float(text))
        except ValueError:
            return None

    def load(self) -> list[Player]:
        """Charge les joueurs du fichier CSV.

        Returns
        -------
        list[Player]
            Joueurs construits a partir des lignes du fichier.
        """
        df = pd.read_csv(self.csv_path)
        players: list[Player] = []

        for _, row in df.iterrows():
            first_name = None
            last_name = None

            if "first_name" in self.columns:
                first_name = self._normalize(row[self.columns["first_name"]])

            if "last_name" in self.columns:
                last_name = self._normalize(row[self.columns["last_name"]])

            if "name" in self.columns:
                full_name = self._normalize(row[self.columns["name"]])
                first_name, last_name = self._split_name(full_name)

            birthdate = None
            if "birthdate" in self.columns:
                birthdate = self._parse_birthdate(row[self.columns["birthdate"]])

            country = None
            if "country" in self.columns:
                country = self._normalize(row[self.columns["country"]])

            team = None
            if "team" in self.columns:
                team = self._normalize(row[self.columns["team"]])

            position = None
            if "position" in self.columns:
                position = self._normalize(row[self.columns["position"]])

            number = None
            if "number" in self.columns:
                number = self._parse_int(row[self.columns["number"]])

            height = None
            if "height" in self.columns:
                height = self._convert_height(
                    row[self.columns["height"]],
                    unit=self.units.get("height"),
                )

            sexe = "M"
            if "sexe" in self.columns:
                mapped_sexe = apply_value_map(self.value_maps, "sexe", row[self.columns["sexe"]])
                sexe = mapped_sexe if mapped_sexe is not None else "M"

            metadata: dict[str, object] = {}
            for key, column in self.metadata_mapping.items():
                value = row[column]
                metadata[key] = None if pd.isna(value) else value

            player = Player(
                first_name=first_name,
                last_name=last_name,
                birthdate=birthdate,
                country=country,
                team=team,
                position=position,
                number=number,
                height=height,
                sexe=sexe,
                metadata=metadata,
            )

            players.append(player)

        return players
