"""Chargement des matchs depuis des fichiers CSV.

Le loader lit les lignes, retrouve les participants, puis delegue
l'interpretation sportive a un adaptateur de match.
"""

import pandas as pd
from typing import Any

from classes.matches.match import Match
from classes.people.team import Team
from loader.loaders_propres.equipe_loader import EquipeLoader
from loader.loaders_propres.player_loader import PlayerLoader
from loader.match_adapters import get_match_adapter
from loader.match_adapters.base_match_adapter import BaseMatchAdapter


class MatchLoader:
    """Charge des matchs a partir d'une configuration.

    Parameters
    ----------
    config : dict
        Configuration indiquant le chemin CSV, les colonnes a lire, les
        metadata et la maniere de relier les participants.

    Attributes
    ----------
    csv_path : str
        Chemin du fichier CSV de matchs.
    adapter : BaseMatchAdapter
        Adaptateur charge d'interpreter les scores et la classe de match.
    """

    def __init__(self, config: dict[str, Any]) -> None:
        """Initialise le loader et son adaptateur."""
        self.config = config
        self.csv_path = config["csv_path"]
        self.columns = config["columns"]
        self.metadata_mapping = config.get("metadata", {})
        self.equipe_config = config.get("equipe_config")
        self.participant_config = config.get("participant_config")
        self.adapter = get_match_adapter(config)

    @staticmethod
    def _normalize(value: object) -> str | None:
        """Nettoie une valeur brute issue des donnees."""
        return BaseMatchAdapter.normalize(value)

    def _build_team_index(self, equipes: list[Team], link_key_team: str) -> dict[str, Team]:
        """Construit l'index de recherche des equipes.

        Parameters
        ----------
        equipes : list
            Equipes candidates a indexer.
        link_key_team : str
            Cle utilisee dans les metadata ou attributs d'equipe.

        Returns
        -------
        dict
            Index normalise vers les objets equipe.
        """
        index: dict[str, Team] = {}

        for equipe in equipes:
            if hasattr(equipe, "metadata") and link_key_team in equipe.metadata:
                key = self._normalize(equipe.metadata.get(link_key_team))
                if key is not None:
                    index[key] = equipe

            if hasattr(equipe, "code") and link_key_team == "code":
                key = self._normalize(getattr(equipe, "code"))
                if key is not None:
                    index[key] = equipe

            if hasattr(equipe, "name") and link_key_team == "name":
                key = self._normalize(getattr(equipe, "name"))
                if key is not None:
                    index[key] = equipe

        return index

    def _build_participant_index(self) -> dict[str, Team]:
        """Construit l'index des participants individuels.

        Returns
        -------
        dict
            Index normalise vers des objets ``Team`` representant les joueurs.
        """
        if self.participant_config is None:
            return {}

        players = PlayerLoader(self.participant_config).load()
        link_key = self.columns["link_key_team"]
        index: dict[str, Team] = {}

        for player in players:
            if link_key == "name":
                key = self._normalize(player.full_name())
            elif hasattr(player, link_key):
                key = self._normalize(getattr(player, link_key))
            else:
                key = self._normalize(player.metadata.get(link_key))

            if key is None:
                continue

            index[key] = Team(
                name=player.full_name(),
                sport=self.config.get("sport", "Sport individuel"),
                players={player},
                sexe=player.sexe,
                metadata={"participant_key": key},
            )

        return index

    def _get_or_create_participant(self, index: dict[str, Team], key: str | None) -> Team | None:
        """Retourne un participant existant ou genere si la config l'autorise.

        Parameters
        ----------
        index : dict
            Index des participants deja connus.
        key : str or None
            Cle normalisee du participant.

        Returns
        -------
        Team or None
            Participant trouve, genere ou absent.
        """
        if key is None:
            return None

        should_generate = self.participant_config is not None or self.config.get(
            "generate_missing_teams", False
        )

        if key not in index and should_generate:
            index[key] = Team(
                name=str(key),
                sport=self.config.get("sport", "Sport"),
                players=set(),
                sexe=self.config.get("sexe", "M"),
                metadata={"participant_key": key, "generated": True},
            )

        return index.get(key)

    def load(self) -> list[Match]:
        """Charge les matchs du fichier CSV."""
        df = pd.read_csv(self.csv_path)

        link_key_team = self.columns["link_key_team"]
        if self.equipe_config is not None:
            equipes = EquipeLoader(self.equipe_config).load()
            team_index = self._build_team_index(equipes, link_key_team)
        else:
            team_index = self._build_participant_index()

        matchs: list[Match] = []

        for row_index, row in df.iterrows():
            team_1_key = self._normalize(row[self.columns["team_1"]])
            team_2_key = self._normalize(row[self.columns["team_2"]])

            team_1 = self._get_or_create_participant(team_index, team_1_key)
            team_2 = self._get_or_create_participant(team_index, team_2_key)

            if team_1 is None or team_2 is None:
                continue

            matchs.append(self.adapter.build_match(row_index, row, team_1, team_2))

        return matchs
