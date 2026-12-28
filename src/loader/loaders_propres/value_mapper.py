"""Fonctions communes de conversion declarees dans les mappings."""

from typing import Any, cast

import pandas as pd


def apply_value_map(value_maps: dict[str, dict[str, str]], field: str, value: object) -> str | None:
    """Applique une table de conversion declaree dans un mapping.

    Parameters
    ----------
    value_maps : dict
        Tables de conversion indexees par nom logique de champ.
    field : str
        Nom logique du champ a convertir.
    value : object
        Valeur lue dans le CSV.

    Returns
    -------
    object
        Valeur convertie si une table existe, sinon valeur nettoyee.

    Examples
    --------
    >>> apply_value_map({"sexe": {"female": "F"}}, "sexe", "Female")
    'F'
    """
    if pd.isna(cast(Any, value)):
        return None

    value_map = value_maps.get(field, {})
    cleaned = str(value).strip()
    return value_map.get(cleaned, value_map.get(cleaned.lower(), cleaned))
