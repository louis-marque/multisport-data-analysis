"""Tests pour les conversions declarees dans les mappings."""

from loader.loaders_propres.value_mapper import apply_value_map


def test_apply_value_map_uses_exact_or_lowercase_key():
    value_maps = {"sexe": {"female": "F"}}

    assert apply_value_map(value_maps, "sexe", "Female") == "F"


def test_apply_value_map_returns_cleaned_value_without_mapping():
    assert apply_value_map({}, "role", " mid ") == "mid"
