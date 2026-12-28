"""Tests pour la classe Tournoi."""

from datetime import date

import pytest

from classes.phases.groupe_phase import Phase_groupe
from classes.competitions.tournoi import Tournoi


def test_tournoi_renvoyer_classement(sample_matches, teams):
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
    tournoi = Tournoi(
        name="Tournoi test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
        phases=[phase],
    )

    classement = tournoi.renvoyer_classement()

    assert list(classement) == ["Phase de groupes"]
    assert "Groupe A" in classement["Phase de groupes"]


def test_tournoi_renvoyer_resultats_str(sample_matches, teams):
    tournoi = Tournoi(
        name="Tournoi test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )

    assert "Tournoi test" in tournoi.renvoyer_resultats_str()


def test_tournoi_ajouter_phase(sample_matches, teams):
    phase = Phase_groupe(
        name="Phase de groupes",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )
    tournoi = Tournoi(
        name="Tournoi test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )

    tournoi.ajouter_phase(phase)

    assert tournoi.phases == [phase]
    assert tournoi.to_dict()["phases"] == ["Phase de groupes"]


def test_tournoi_phase_par_nom_et_equipes_phase(sample_matches, teams):
    phase = Phase_groupe(
        name="Phase de groupes",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )
    tournoi = Tournoi(
        name="Tournoi test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
        phases=[phase],
    )

    assert tournoi.phase_par_nom("Phase de groupes") == phase
    assert tournoi.phase_par_nom("Inconnue") is None
    assert tournoi.equipes_phase("Phase de groupes") == set(teams)
    assert tournoi.equipes_phase("Inconnue") == set()


def test_tournoi_ajouter_phase_echec_type(sample_matches, teams):
    tournoi = Tournoi(
        name="Tournoi test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )

    with pytest.raises(TypeError):
        tournoi.ajouter_phase(object())
