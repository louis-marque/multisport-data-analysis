"""Definition de la classe Team."""

from typing import Any

from .player import Player
from .coach import Coach


class Team:
    """Represente une equipe ou un participant collectif.

    Parameters
    ----------
    name : str
        Nom de l'equipe.
    sport : str
        Sport pratique.
    players : set[Player], optional
        Joueurs de l'equipe.
    coachs : set[Coach], optional
        Coachs de l'equipe.
    country : str, optional
        Pays de rattachement.
    city : str, optional
        Ville de rattachement.
    sexe : str, default="M"
        Sexe de l'equipe : ``"H"``, ``"F"`` ou ``"M"``.
    metadata : dict, optional
        Informations supplementaires issues des jeux de donnees.

    Attributes
    ----------
    name : str
        Nom de l'equipe.
    players : set[Player]
        Joueurs rattaches a l'equipe.
    coachs : set[Coach]
        Coachs rattaches a l'equipe.
    metadata : dict[str, str]
        Informations supplementaires conservees depuis les donnees source.

    Examples
    --------
    >>> team = Team(name="Equipe A", sport="Football", sexe="H")
    >>> team.player_count()
    0
    """

    _counter = 0

    def __init__(
        self,
        name: str,
        sport: str,
        players: set[Player] | None = None,
        coachs: set[Coach] | None = None,
        country: str | None = None,
        city: str | None = None,
        sexe: str = "M",
        metadata: dict[str, object] | None = None,
    ):
        """Initialise l'objet avec les valeurs fournies."""
        if not name:
            raise ValueError("Le nom de l'équipe est obligatoire")
        if sexe not in {"H", "F", "M"}:
            raise ValueError("Le sexe doit être 'H', 'F' ou 'M'")

        self.name = name
        self.sport = sport
        self.sexe = sexe
        self.players = players if players is not None else set()
        self.coachs = coachs if coachs is not None else set()
        self.country = country
        self.city = city
        self.metadata = metadata or {}

        Team._counter += 1
        self._id = f"{self.__class__.__name__}_{Team._counter}"

    @property
    def id(self) -> str:
        """str: Identifiant interne unique de l'equipe."""
        return self._id

    def add_player(self, player: Player) -> None:
        """Ajoute un element a la collection."""
        if player:
            self.players.add(player)

    def remove_player(self, player: Player) -> None:
        """Retire un element de la collection."""
        self.players.discard(player)

    def add_coach(self, coach: Coach) -> None:
        """Ajoute un element a la collection."""
        if coach:
            self.coachs.add(coach)

    def remove_coach(self, coach: Coach) -> None:
        """Retire un element de la collection."""
        self.coachs.discard(coach)

    def player_count(self) -> int:
        """Compte les joueurs de l'equipe.

        Returns
        -------
        int
            Nombre de joueurs.
        """
        return len(self.players)

    def coach_count(self) -> int:
        """Compte les coachs de l'equipe.

        Returns
        -------
        int
            Nombre de coachs.
        """
        return len(self.coachs)

    def is_complete(self) -> bool:
        """Indique si les informations principales de l'equipe sont remplies.

        Returns
        -------
        bool
            ``True`` si sport, joueurs, coachs, pays et ville sont renseignes.
        """
        return all(
            [
                self.sport,
                self.players,
                self.coachs,
                self.country,
                self.city,
            ]
        )

    def short_label(self) -> str:
        """Retourne un libelle court pour l'equipe.

        Returns
        -------
        str
            Abreviation si elle existe dans les metadata, sinon nom complet.
        """
        return str(
            self.metadata.get("abbreviation") or self.metadata.get("short_name") or self.name
        )

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        noms_joueurs = sorted(player.full_name() for player in self.players)
        noms_coachs = sorted(coach.full_name() for coach in self.coachs)

        return (
            f"Team(id={self.id}, name={self.name}, sport={self.sport}, "
            f"players={noms_joueurs}, coachs={noms_coachs}, "
            f"country={self.country}, city={self.city}, sexe={self.sexe}, "
            f"metadata={self.metadata})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convertit l'equipe en dictionnaire.

        Returns
        -------
        dict
            Representation serialisable de l'equipe.
        """
        return {
            "id": self.id,
            "name": self.name,
            "sport": self.sport,
            "players": [player.full_name() for player in self.players],
            "coachs": [coach.full_name() for coach in self.coachs],
            "country": self.country,
            "city": self.city,
            "sexe": self.sexe,
            "metadata": self.metadata,
        }
