"""Tests pour la classe Phase_groupe."""

from datetime import date

import pytest

from classes.matches.match import Match
from classes.phases.groupe_phase import Phase_groupe
from classes.phases.phase import Phase
from classes.people.team import Team


@pytest.fixture
def group_phase():
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    gamma = Team("Gamma", "Football", sexe="H")
    matchs = {
        Match("m1", alpha, beta, 2, 0, date(2024, 1, 1), metadata={"group": "A"}),
        Match("m2", alpha, gamma, 1, 1, date(2024, 1, 2), metadata={"group": "A"}),
        Match("m3", beta, gamma, 0, 3, date(2024, 1, 3), metadata={"group": "A"}),
    }
    return (
        Phase_groupe(
            name="Phase de groupes",
            sport="Football",
            equipes={alpha, beta, gamma},
            date_debut=date(2024, 1, 1),
            date_fin=date(2024, 1, 3),
            matchs=matchs,
            sexe="H",
            metadata={"groups": ["A"]},
        ),
        alpha,
        beta,
        gamma,
    )


def test_groupe_phase_builds_default_classement(teams, sample_matches):
    phase = Phase_groupe(
        name="Phase de groupes",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
        metadata={"groups": ["A"]},
    )

    text = str(phase)

    assert "Groupe A" in text
    assert "Classement" in text
    assert phase.to_dict()["format_phase"] == "groupes"
    assert isinstance(phase, Phase)


def test_groupe_phase_groupes_matchs(group_phase):
    phase, *_ = group_phase

    groupes_matchs = phase._groupes_matchs()

    assert list(groupes_matchs) == ["Groupe A"]
    assert [match.game_id for match in groupes_matchs["Groupe A"]] == ["m1", "m2", "m3"]
    assert phase.matchs_par_groupe() == groupes_matchs


def test_groupe_phase_build_classement(group_phase):
    phase, alpha, beta, gamma = group_phase

    classement = phase._build_classement(list(phase.matchs))

    assert classement == [(alpha, 4), (gamma, 4), (beta, 0)]
    assert phase._build_classement(list(phase.matchs)) == classement


def test_groupe_phase_calculate_default_classement_by_group(group_phase):
    phase, alpha, beta, gamma = group_phase

    classement = phase._calculate_default_classement(phase._groupes_matchs())

    assert classement["Groupe A"] == [(alpha, 4), (gamma, 4), (beta, 0)]


@pytest.mark.parametrize(
    "stage, expected",
    [
        ("1", "Journee 1"),
        ("Finale", "Finale"),
        ("", None),
        (None, None),
    ],
)
def test_groupe_phase_format_stage_label(group_phase, stage, expected):
    phase, *_ = group_phase

    assert phase._format_stage_label(stage) == expected


def test_groupe_phase_to_dict_and_classement_alias(group_phase):
    phase, *_ = group_phase

    classement = phase.renvoyer_classement()
    data = phase.to_dict()

    assert phase.renvoyer_classement() == classement
    assert phase.to_dict() == data
    assert data["classement"] == classement
