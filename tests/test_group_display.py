"""Tests des regles d'affichage des groupes."""

from classes.matches.match import Match
from classes.people.team import Team
from classes.phases.group_display import group_label_from_match


def test_group_display_none_mode():
    team_1 = Team("A", "Sport", sexe="H")
    team_2 = Team("B", "Sport", sexe="H")
    match = Match("m1", team_1, team_2, 1, 0, metadata={"group": "A"})

    assert group_label_from_match(match, {"mode": "none"}) is None


def test_group_display_metadata_with_prefix():
    team_1 = Team("A", "Sport", sexe="H")
    team_2 = Team("B", "Sport", sexe="H")
    match = Match("m1", team_1, team_2, 1, 0, metadata={"section": "3.0"})

    assert (
        group_label_from_match(
            match,
            {"mode": "metadata", "keys": ["section"], "prefix": "Section"},
        )
        == "Section 3"
    )


def test_group_display_round_and_group():
    team_1 = Team("A", "Sport", sexe="H")
    team_2 = Team("B", "Sport", sexe="H")
    match = Match("m1", team_1, team_2, 1, 0, metadata={"round": "RO32", "group": "b"})

    assert (
        group_label_from_match(
            match,
            {
                "mode": "round_and_group",
                "round_key": "round",
                "group_key": "group",
                "group_prefix": "Groupe",
            },
        )
        == "RO32 - Groupe B"
    )
