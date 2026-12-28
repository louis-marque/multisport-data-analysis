"""Tests pour la classe Elim_directe."""

from datetime import date

import pytest

from classes.matches.match import Match
from classes.phases.direct_elimination import Elim_directe
from classes.phases.phase import Phase
from classes.people.team import Team


@pytest.fixture
def four_team_bracket():
    """Phase finale simple avec demi-finales, petite finale et finale."""
    alpha = Team("Alpha", "Football", sexe="H")
    beta = Team("Beta", "Football", sexe="H")
    gamma = Team("Gamma", "Football", sexe="H")
    delta = Team("Delta", "Football", sexe="H")
    matchs = {
        Match("sf1", alpha, beta, 2, 0, date(2024, 1, 1), metadata={"round": "SF"}),
        Match("sf2", gamma, delta, 1, 2, date(2024, 1, 1), metadata={"round": "SF"}),
        Match("third", beta, gamma, 0, 1, date(2024, 1, 2), metadata={"round": "3P"}),
        Match("final", alpha, delta, 3, 1, date(2024, 1, 3), metadata={"round": "F"}),
    }

    phase = Elim_directe(
        name="Phase finale",
        sport="Football",
        equipes={alpha, beta, gamma, delta},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 3),
        matchs=matchs,
        sexe="H",
        nb_tours=2,
        classement=True,
        petite_finale=True,
    )
    return phase, alpha, beta, gamma, delta


def test_direct_elimination_orders_rounds_and_podium(teams):
    team_1, team_2 = teams
    final = Match(
        game_id="final",
        team_1=team_1,
        team_2=team_2,
        score_team_1=3,
        score_team_2=1,
        date_match=date(2024, 1, 1),
        metadata={"round": "F"},
    )
    phase = Elim_directe(
        name="Phase finale",
        sport="Football",
        equipes=set(teams),
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 1),
        matchs={final},
        sexe="H",
        nb_tours=1,
    )

    assert list(phase.matchs_par_tour()) == ["F"]
    assert phase.podium_competition()["or"] == team_1
    assert phase.podium_competition()["argent"] == team_2
    assert isinstance(phase, Phase)


def test_direct_elimination_matchs_par_tour(four_team_bracket):
    phase, *_ = four_team_bracket

    matchs_par_tour = phase.matchs_par_tour()

    assert list(matchs_par_tour) == ["SF", "3P", "F"]
    assert [match.game_id for match in matchs_par_tour["SF"]] == ["sf1", "sf2"]
    assert phase.matchs_par_round() == matchs_par_tour


def test_direct_elimination_matchs_par_equipe(four_team_bracket):
    phase, alpha, beta, *_ = four_team_bracket

    matchs_par_equipe = phase.matchs_par_equipe()

    assert [match.game_id for match in matchs_par_equipe[alpha]] == ["sf1", "final"]
    assert [match.game_id for match in matchs_par_equipe[beta]] == ["sf1", "third"]
    assert phase.parcours_des_equipes() == matchs_par_equipe


def test_direct_elimination_podium_with_third_place(four_team_bracket):
    phase, alpha, _, gamma, delta = four_team_bracket

    podium = phase.podium_competition()

    assert podium["or"] == alpha
    assert podium["argent"] == delta
    assert podium["bronze"] == gamma
    assert phase.podium() == podium
    assert phase.renvoyer_classement() == podium


@pytest.mark.parametrize(
    "team_index, expected_round",
    [
        (0, 3),
        (1, 1),
        (2, 1),
        (3, 2),
    ],
)
def test_direct_elimination_tour_equipe_eliminee(four_team_bracket, team_index, expected_round):
    phase, *teams_bracket = four_team_bracket

    assert phase.tour_equipe_eliminee(teams_bracket[team_index]) == expected_round


def test_direct_elimination_equipes_eliminees_par_tour(four_team_bracket):
    phase, _, beta, gamma, _ = four_team_bracket

    assert set(phase.equipes_eliminees_par_tour(1)) == {beta, gamma}


def test_direct_elimination_static_round_order_supports_ro_labels():
    assert Elim_directe.ordre_tour_static("RO8") < Elim_directe.ordre_tour_static("RO4")
    assert Elim_directe.ordre_tour_static("RO4") < Elim_directe.ordre_tour_static("RO2")


@pytest.mark.parametrize(
    "tour, expected_rank",
    [
        ("Round of 16", 4),
        ("Quarter final", 5),
        ("Semi final", 6),
        ("Bronze Medal Match", 7),
        ("Final", 8),
        ("Inconnu", 999),
    ],
)
def test_direct_elimination_static_round_order_keywords(tour, expected_rank):
    assert Elim_directe.ordre_tour_static(tour)[0] == expected_rank


def test_direct_elimination_to_dict_and_str(four_team_bracket):
    phase, *_ = four_team_bracket

    data = phase.to_dict()
    text = str(phase)

    assert data["nb_tours"] == 2
    assert data["petite_finale"] is True
    assert data["podium"]["or"] == "Alpha"
    assert phase.to_dict() == data
    assert "Podium" in text


@pytest.mark.parametrize(
    "kwargs, error_type",
    [
        ({"nb_tours": "1"}, TypeError),
        ({"classement": "oui"}, TypeError),
        ({"petite_finale": "non"}, TypeError),
    ],
)
def test_direct_elimination_init_echec(teams, kwargs, error_type):
    base = {
        "name": "Phase finale",
        "sport": "Football",
        "equipes": set(teams),
        "date_debut": date(2024, 1, 1),
        "date_fin": date(2024, 1, 1),
        "matchs": set(),
        "sexe": "H",
        "nb_tours": 1,
    }
    base.update(kwargs)

    with pytest.raises(error_type):
        Elim_directe(**base)
