"""Definition de la classe NationalTeam."""

from typing import Any

from .player import Player
from .coach import Coach
from .team import Team


class NationalTeam(Team):
    """Represente une equipe nationale.

    Parameters
    ----------
    code : str
        Code court du pays.
    name : str
        Nom court du pays.
    name_long : str
        Nom long du pays.
    sport : str, default="Volleyball"
        Sport concerne.
    players : set[Player], optional
        Joueurs rattaches au pays.
    coachs : set[Coach], optional
        Coachs rattaches au pays.
    sexe : str, default="M"
        Sexe de l'equipe nationale.
    metadata : dict, optional
        Informations supplementaires.

    Attributes
    ----------
    code : str
        Code pays en majuscules.
    name_long : str
        Nom long du pays.

    Examples
    --------
    >>> team = NationalTeam(code="fra", name="France", name_long="France")
    >>> team.code
    'FRA'
    """

    def __init__(
        self,
        code: str,
        name: str,
        name_long: str,
        sport: str = "Volleyball",
        players: set[Player] | None = None,
        coachs: set[Coach] | None = None,
        sexe: str = "M",
        metadata: dict[str, object] | None = None,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        if not code:
            raise ValueError("Le code pays est obligatoire.")

        super().__init__(
            name=f"Equipe {name}",
            sport=sport,
            players=players,
            coachs=coachs,
            country=name,
            sexe=sexe,
            metadata=metadata,
        )

        self.code = code.upper()
        self.name_long = name_long

    def __eq__(self, other: object) -> bool:
        """Compare deux objets."""
        if isinstance(other, NationalTeam):
            return self.code == other.code
        return False

    def __hash__(self) -> int:
        """Retourne le hash de l'objet."""
        return hash(self.code)

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        noms_joueurs = sorted(player.full_name() for player in self.players)
        noms_coachs = sorted(coach.full_name() for coach in self.coachs)

        return (
            f"NationalTeam(id={self.id}, code={self.code}, name={self.name}, "
            f"name_long={self.name_long}, players={noms_joueurs}, coachs={noms_coachs}, "
            f"sexe={self.sexe}, metadata={self.metadata})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convertit l'equipe nationale en dictionnaire.

        Returns
        -------
        dict
            Donnees de l'equipe nationale avec code et nom long.
        """
        data = super().to_dict()
        data.update(
            {
                "code": self.code,
                "name_long": self.name_long,
            }
        )
        return data
