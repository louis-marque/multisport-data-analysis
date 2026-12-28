"""Chargement des coachs depuis les fichiers CSV."""

from typing import Any, cast

import pandas as pd
from classes.people.coach import Coach
from loader.loaders_propres.value_mapper import apply_value_map


class CoachLoader:
    """Charge des coachs a partir d'une configuration.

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
        Colonnes a conserver dans ``Coach.metadata``.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        self.csv_path = config["csv_path"]
        self.columns = config["columns"]
        self.metadata_mapping = config["metadata"]
        self.value_maps = config.get("value_maps", {})

    def load(self) -> list[Coach]:
        """Charge les coachs du fichier CSV.

        Returns
        -------
        list[Coach]
            Coachs construits a partir des lignes du fichier.
        """
        df = pd.read_csv(self.csv_path)
        coaches: list[Coach] = []

        for r in df.itertuples():
            if "first_name" in self.columns and "last_name" in self.columns:
                first_name = getattr(r, self.columns["first_name"])
                last_name = getattr(r, self.columns["last_name"])
            elif "name" in self.columns:
                full_name = str(getattr(r, self.columns["name"])).strip()
                parts = full_name.split(maxsplit=1)
                first_name = parts[0]
                last_name = parts[1] if len(parts) > 1 else "Unknown"
            else:
                raise ValueError(
                    "Le mapping doit contenir soit 'first_name' et 'last_name', soit 'name'."
                )

            age = None
            if "age" in self.columns:
                value = getattr(r, self.columns["age"])
                if pd.notna(value):
                    age = int(cast(Any, value))

            country = None
            if "country" in self.columns:
                value = getattr(r, self.columns["country"])
                if pd.notna(value):
                    country = value

            birthdate = None
            if "birthdate" in self.columns:
                value = getattr(r, self.columns["birthdate"])
                if pd.notna(value):
                    birthdate = pd.to_datetime(value).date()

            sexe = "M"
            if "sexe" in self.columns:
                value = getattr(r, self.columns["sexe"])
                if pd.notna(value):
                    sexe = apply_value_map(self.value_maps, "sexe", value) or "M"

            team = None
            if "team" in self.columns:
                value = getattr(r, self.columns["team"])
                if pd.notna(value):
                    team = value

            role = None
            if "role" in self.columns:
                value = getattr(r, self.columns["role"])
                if pd.notna(value):
                    role = value

            metadata: dict[str, object] = {}
            for key, column in self.metadata_mapping.items():
                value = getattr(r, column)
                metadata[key] = None if pd.isna(value) else value

            coaches.append(
                Coach(
                    first_name=str(first_name).strip(),
                    last_name=str(last_name).strip(),
                    age=age,
                    country=country,
                    birthdate=birthdate,
                    sexe=sexe,
                    team=team,
                    metadata=metadata,
                    role=role,
                )
            )

        return coaches
