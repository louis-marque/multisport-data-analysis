"""Chargement des equipes depuis les fichiers CSV."""

from typing import Any, TypeAlias, cast

import pandas as pd

from loader.loaders_propres.player_loader import PlayerLoader
from loader.loaders_propres.coach_loader import CoachLoader
from loader.loaders_propres.value_mapper import apply_value_map
from classes.people.team import Team
from classes.people.team_basket import TeamBasket
from classes.people.national_team import NationalTeam

LoadedTeam: TypeAlias = Team | NationalTeam


class EquipeLoader:
    """Charge des equipes ou des equipes nationales a partir d'une configuration.

    Parameters
    ----------
    config : dict
        Configuration contenant le chemin CSV, les colonnes, les mappings de
        metadata et les configurations optionnelles de joueurs et coachs.

    Attributes
    ----------
    csv_path : str
        Chemin du fichier CSV a charger.
    sport : str
        Sport associe aux equipes chargees.
    entity_type : str
        Type d'objet a construire : ``"team"`` ou ``"national_team"``.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        self.csv_path = config["csv_path"]
        self.columns = config["columns"]
        self.metadata_mapping = config["metadata"]

        self.player_config = config.get("player_config")
        self.coach_config = config.get("coach_config")

        self.sport = config["sport"]
        self.entity_type = config["entity_type"]
        self.value_maps = config.get("value_maps", {})
        self.team_class = TeamBasket if config.get("team_type") == "basketball" else Team

    @staticmethod
    def _normalize(value: object) -> str | None:
        """Normalise une valeur CSV vide ou manquante.

        Parameters
        ----------
        value : object
            Valeur lue dans le CSV.

        Returns
        -------
        str or None
            Chaine nettoyee ou ``None``.
        """
        if pd.isna(cast(Any, value)):
            return None
        return str(value).strip()

    def load(self) -> list[LoadedTeam]:
        """Charge les equipes decrites dans le fichier CSV.

        Returns
        -------
        list[Team] or list[NationalTeam]
            Equipes ou equipes nationales construites selon ``entity_type``.

        Notes
        -----
        ``entity_type`` doit valoir ``"team"`` ou ``"national_team"``.
        """
        df = pd.read_csv(self.csv_path)

        players = []
        if self.player_config is not None:
            players = PlayerLoader(self.player_config).load()

        coachs = []
        if self.coach_config is not None:
            coachs = CoachLoader(self.coach_config).load()

        equipes: list[LoadedTeam] = []

        csv_link_column = self.columns["link_key_csv"]
        people_link_attr = self.columns["link_key_people"]

        for _, r in df.iterrows():
            link_value = self._normalize(r[csv_link_column])

            team_players = {
                player
                for player in players
                if self._normalize(getattr(player, people_link_attr, None)) == link_value
            }

            team_coachs = {
                coach
                for coach in coachs
                if self._normalize(getattr(coach, people_link_attr, None)) == link_value
            }

            metadata: dict[str, object] = {}
            for key, column in self.metadata_mapping.items():
                value = r[column]
                metadata[key] = None if pd.isna(value) else value

            if self.entity_type == "team":
                equipe = self.team_class(
                    name=str(r[self.columns["name"]]),
                    sport=self.sport,
                    players=team_players,
                    coachs=team_coachs,
                    country=str(r[self.columns["country"]])
                    if "country" in self.columns and pd.notna(r[self.columns["country"]])
                    else None,
                    city=str(r[self.columns["city"]])
                    if "city" in self.columns and pd.notna(r[self.columns["city"]])
                    else None,
                    sexe=(
                        apply_value_map(self.value_maps, "sexe", r[self.columns["sexe"]]) or "M"
                        if "sexe" in self.columns and pd.notna(r[self.columns["sexe"]])
                        else "M"
                    ),
                    metadata=metadata,
                )

            elif self.entity_type == "national_team":
                code = r[self.columns["code"]]
                name = r[self.columns["name"]]
                name_long = (
                    r[self.columns["name_long"]]
                    if "name_long" in self.columns and pd.notna(r[self.columns["name_long"]])
                    else name
                )
                sexe = (
                    apply_value_map(self.value_maps, "sexe", r[self.columns["sexe"]]) or "M"
                    if "sexe" in self.columns and pd.notna(r[self.columns["sexe"]])
                    else "M"
                )

                equipe = NationalTeam(
                    code=str(code),
                    name=str(name),
                    name_long=str(name_long),
                    sport=self.sport,
                    players=team_players,
                    coachs=team_coachs,
                    sexe=sexe,
                    metadata=metadata,
                )

            else:
                raise ValueError("entity_type doit etre 'team' ou 'national_team'")

            equipes.append(equipe)

        return equipes
