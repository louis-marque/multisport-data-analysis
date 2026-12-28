"""Tests pour la classe Phase."""

from datetime import date

from classes.phases.phase import Phase


def test_phase_renvoyer_resultats_str(sample_matches, teams):
    phase = Phase(
        name="Phase test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )

    assert "Phase test" in phase.renvoyer_resultats_str()
    assert phase.renvoyer_classement() == {}


def test_phase_contient_equipe(sample_matches, teams):
    team_1, team_2 = teams
    phase = Phase(
        name="Phase test",
        sport="Football",
        equipes={team_1},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )

    assert phase.contient_equipe(team_1)
    assert not phase.contient_equipe(team_2)
