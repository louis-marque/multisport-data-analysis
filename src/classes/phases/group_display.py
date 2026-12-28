"""Regles d'affichage des groupes d'une phase."""

from typing import Any


def normalize_group_value(value: object) -> str | None:
    """Normalise une valeur vide issue des metadata."""
    if value in (None, "", "nan"):
        return None
    text = str(value).strip()
    if text == "" or text.lower() == "nan":
        return None
    return text.removesuffix(".0")


def group_label_from_match(match: Any, config: dict[str, Any] | None) -> str | None:
    """Retourne le libelle de groupe d'un match selon une configuration."""
    config = config or {}
    mode = config.get("mode", "metadata")

    if mode == "none":
        return None

    metadata = getattr(match, "metadata", {}) or {}

    if mode == "round_and_group":
        round_value = normalize_group_value(
            metadata.get(config.get("round_key", "round")) or match.stage
        )
        group_value = normalize_group_value(metadata.get(config.get("group_key", "group")))
        if round_value is None or group_value is None:
            return None
        prefix = config.get("group_prefix", "Groupe")
        return f"{round_value} - {prefix} {group_value.upper()}"

    keys = config.get("keys", ["group"])
    prefix = config.get("prefix")
    uppercase_single_letter = config.get("uppercase_single_letter", True)

    for key in keys:
        value = normalize_group_value(metadata.get(key))
        if value is None:
            continue

        if prefix:
            if uppercase_single_letter and len(value) == 1 and value.isalpha():
                value = value.upper()
            return f"{prefix} {value}"

        if uppercase_single_letter and len(value) == 1 and value.isalpha():
            return f"Groupe {value.upper()}"

        return value

    return None
