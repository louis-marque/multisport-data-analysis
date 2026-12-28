"""Tests unitaires de la classe Competition."""

from datetime import date

import pytest

from classes.competitions.competition import Competition
from classes.people.team import Team


class ConcreteCompetition(Competition):
    def renvoyer_classement(self):
        return {}

    def renvoyer_resultats_str(self) -> str:
        return str(self)


@pytest.fixture
def competition(sample_matches, teams):
    return ConcreteCompetition(
        name="Competition test",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(sample_matches),
        sexe="H",
    )


def test_competition_to_dict(competition):
    data = competition.to_dict()

    assert data["name"] == "Competition test"
    assert data["sport"] == "Football"
    assert data["sexe"] == "H"
    assert len(data["equipes"]) == 2
    assert len(data["matchs"]) == 2
    assert competition.to_dict() == data


@pytest.mark.parametrize(
    "sexe, expected",
    [
        ("H", "Competition reservee aux hommes"),
        ("F", "Competition reservee aux femmes"),
        ("M", "Competition mixte"),
    ],
)
def test_competition_sexe_compet(sexe, expected):
    competition = ConcreteCompetition(
        name="Competition test",
        sport="Football",
        equipes=set(),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=set(),
        sexe=sexe,
    )

    assert competition.sexe_compet() == expected


def test_competition_est_inscrit_and_ajouter_retirer_equipe(competition):
    new_team = Team(name="Equipe C", sport="Football", sexe="H")

    assert not competition.est_inscrit(new_team)

    competition.ajouter_equipe(new_team)
    assert competition.est_inscrit(new_team)

    competition.retirer_equipe(new_team)
    assert not competition.est_inscrit(new_team)


def test_competition_ajouter_equipe_echec_deja_inscrite(competition, teams):
    with pytest.raises(ValueError):
        competition.ajouter_equipe(teams[0])


def test_competition_ajouter_equipe_echec_sexe_incompatible(competition):
    new_team = Team(name="Equipe F", sport="Football", sexe="F")

    with pytest.raises(ValueError):
        competition.ajouter_equipe(new_team)


def test_competition_retirer_equipe_echec_non_inscrite(competition):
    new_team = Team(name="Equipe C", sport="Football", sexe="H")

    with pytest.raises(ValueError):
        competition.retirer_equipe(new_team)


def test_competition_matchs_phase(competition):
    assert {match.game_id for match in competition.matchs_phase("group")} == {"m1", "m2"}
    assert competition.matchs_de_phase("group") == competition.matchs_phase("group")


def test_competition_matchs_equipe_and_bilan(competition, teams):
    team_1, _ = teams

    assert [match.game_id for match in competition.matchs_equipe(team_1)] == ["m1", "m2"]
    assert competition.matchs_de_equipe(team_1) == competition.matchs_equipe(team_1)
    assert competition.bilan_equipe(team_1) == {
        "matchs": 2,
        "victoires": 1,
        "defaites": 0,
        "nuls": 1,
    }


def test_competition_taux_victoire_and_nuls(competition, teams):
    team_1, _ = teams
    unknown_team = Team(name="Equipe inconnue", sport="Football", sexe="H")

    assert competition.taux_victoire(team_1) == 0.5
    assert competition.taux_victoire(unknown_team) == 0.0
    assert competition.nombre_matchs_nuls() == 1
    assert competition.nombre_matchs_nuls() == 1


@pytest.mark.parametrize(
    "kwargs, error_type",
    [
        ({"name": ""}, TypeError),
        ({"sport": 123}, TypeError),
        ({"sexe": "X"}, ValueError),
        ({"best_of": "3"}, TypeError),
    ],
)
def test_competition_invalid_arguments(sample_matches, teams, kwargs, error_type):
    base = {
        "name": "Competition test",
        "sport": "Football",
        "equipes": set(teams),
        "date_debut": date(2024, 1, 1),
        "date_fin": date(2024, 1, 2),
        "matchs": set(sample_matches),
        "sexe": "H",
    }
    base.update(kwargs)

    with pytest.raises(error_type):
        ConcreteCompetition(**base)


def test_competition_is_abstract(sample_matches, teams):
    with pytest.raises(TypeError):
        Competition(
            name="Competition test",
            sport="Football",
            equipes=set(teams),
            date_debut=date(2024, 1, 1),
            date_fin=date(2024, 1, 2),
            matchs=set(sample_matches),
            sexe="H",
        )
