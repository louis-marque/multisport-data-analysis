"""Definition de la classe Coach."""

from typing import Any

from .person import Person


class Coach(Person):
    """Represente un coach.

    Parameters
    ----------
    role : str, optional
        Role du coach.
    **kwargs
        Informations personnelles transmises a :class:`Person`.

    Attributes
    ----------
    role : str or None
        Role du coach dans l'equipe.

    Examples
    --------
    >>> coach = Coach(first_name="Pat", last_name="Coach", role="Head coach")
    >>> coach.role
    'Head coach'
    """

    def __init__(
        self,
        role: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        super().__init__(**kwargs)
        self.role = role

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        return f"Coach(id={self.id}, name={self.full_name()}, role={self.role})"

    def to_dict(self) -> dict[str, Any]:
        """Convertit le coach en dictionnaire.

        Returns
        -------
        dict
            Donnees personnelles completees par le role.
        """
        data = super().to_dict()
        data["role"] = self.role
        return data
