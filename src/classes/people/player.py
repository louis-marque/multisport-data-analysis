"""Definition de la classe Player."""

from typing import Any, cast

from .person import Person


class Player(Person):
    """Represente un joueur.

    Parameters
    ----------
    position : str, optional
        Poste ou role du joueur.
    number : int, optional
        Numero du joueur.
    height : int, optional
        Taille du joueur en centimetres.
    **kwargs
        Informations personnelles transmises a :class:`Person`.

    Attributes
    ----------
    position : str or None
        Poste ou role du joueur.
    number : int or None
        Numero normalise du joueur.
    height : int or None
        Taille du joueur en centimetres.

    Examples
    --------
    >>> player = Player(first_name="Ada", last_name="Lovelace", number="7")
    >>> player.number
    7
    """

    def __init__(
        self,
        position: str | None = None,
        number: int | None = None,
        height: int | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        super().__init__(**kwargs)

        self.position = position
        self.number = self._parse_number(number)
        self.height = height

    @staticmethod
    def _parse_number(value: object) -> int | None:
        """Convertit une valeur brute dans le format attendu."""
        if value is None:
            return None
        try:
            return int(cast(Any, value))
        except (ValueError, TypeError):
            return None

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        return (
            f"Player(id={self.id}, name={self.full_name()}, "
            f"position={self.position}, height={self.height})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Convertit le joueur en dictionnaire.

        Returns
        -------
        dict
            Donnees personnelles completees par le poste, numero et taille.
        """
        data = super().to_dict()
        data.update(
            {
                "position": self.position,
                "number": self.number,
                "height": self.height,
            }
        )
        return data
