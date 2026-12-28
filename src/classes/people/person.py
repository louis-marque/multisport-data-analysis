"""Definition de la classe Person."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from classes.people.team import Team


class Person:
    """Represente une personne.

    Parameters
    ----------
    first_name : str
        Prenom de la personne.
    last_name : str
        Nom de famille de la personne.
    age : int, optional
        Age de la personne.
    country : str, optional
        Pays de rattachement.
    birthdate : date, optional
        Date de naissance.
    sexe : str, default="M"
        Sexe de la personne : ``"H"``, ``"F"`` ou ``"M"``.
    team : Team or str, optional
        Equipe ou identifiant d'equipe rattache.
    metadata : dict, optional
        Informations supplementaires issues du jeu de donnees.

    Attributes
    ----------
    first_name : str
        Prenom de la personne.
    last_name : str
        Nom de famille de la personne.
    metadata : dict[str, str]
        Informations supplementaires conservees depuis les donnees source.

    Examples
    --------
    >>> person = Person(first_name="Ada", last_name="Lovelace")
    >>> person.full_name()
    'Ada Lovelace'
    """

    _counter = 0

    def __init__(
        self,
        first_name: str,
        last_name: str,
        age: int | None = None,
        country: str | None = None,
        birthdate: date | None = None,
        sexe: str = "M",
        team: Team | str | None = None,
        metadata: dict[str, object] | None = None,
    ) -> None:
        """Initialise l'objet avec les valeurs fournies."""
        if sexe not in {"H", "F", "M"}:
            raise ValueError("Le sexe doit etre 'H', 'F' ou 'M'")

        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        self.country = country
        self.birthdate = birthdate
        self.sexe = sexe
        self.team = team
        self.metadata = metadata or {}

        Person._counter += 1
        self._id = f"{self.__class__.__name__}_{Person._counter}"

    @property
    def id(self) -> str:
        """str: Identifiant interne unique de la personne."""
        return self._id

    def full_name(self) -> str:
        """Retourne le nom complet de la personne.

        Returns
        -------
        str
            Prenom et nom separes par un espace.
        """
        return f"{self.first_name} {self.last_name}"

    def _serialize_team(self) -> str | None:
        """Retourne le nom de l'equipe ou l'identifiant stocke."""
        if self.team is None:
            return None
        if isinstance(self.team, str):
            return self.team
        return self.team.name

    def __repr__(self) -> str:
        """Retourne une representation courte utile au debogage."""
        return f"{self.__class__.__name__}(id={self.id}, name={self.full_name()})"

    def to_dict(self) -> dict[str, Any]:
        """Convertit la personne en dictionnaire.

        Returns
        -------
        dict
            Representation serialisable de la personne.
        """
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "age": self.age,
            "country": self.country,
            "birthdate": self.birthdate.isoformat() if self.birthdate else None,
            "sexe": self.sexe,
            "team": self._serialize_team(),
            "metadata": self.metadata,
        }
