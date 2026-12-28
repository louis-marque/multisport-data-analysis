"""Tests pour la classe Phase_groupe_basket."""

from datetime import date

from classes.matches.match import Match
from classes.phases.groupe_phase_basket import Phase_groupe_basket
from classes.people.team import Team


def test_groupe_phase_basket_splits_conferences():
    celtics = Team(name="Boston Celtics", sport="Basketball", sexe="H")
    lakers = Team(name="Los Angeles Lakers", sport="Basketball", sexe="H")
    knicks = Team(name="New York Knicks", sport="Basketball", sexe="H")
    warriors = Team(name="Golden State Warriors", sport="Basketball", sexe="H")
    matchs = {
        Match("m1", celtics, knicks, 100, 90, date(2024, 1, 1)),
        Match("m2", lakers, warriors, 110, 100, date(2024, 1, 2)),
    }
    phase = Phase_groupe_basket(
        name="Saison reguliere",
        sport="Basketball",
        equipes={celtics, lakers, knicks, warriors},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 2),
        matchs=matchs,
        sexe="H",
    )

    classements = phase.classement_par_conference()

    assert set(classements) == {"East", "West"}
    assert classements["East"][0][0] == celtics
    assert classements["West"][0][0] == lakers


def test_groupe_phase_basket_returns_detailed_conference_standings():
    celtics = Team(name="Boston Celtics", sport="Basketball", sexe="H")
    knicks = Team(name="New York Knicks", sport="Basketball", sexe="H")
    match = Match("m1", celtics, knicks, 100, 90, date(2024, 1, 1))
    phase = Phase_groupe_basket(
        name="Saison reguliere",
        sport="Basketball",
        equipes={celtics, knicks},
        date_debut=date(2024, 1, 1),
        date_fin=date(2024, 1, 1),
        matchs={match},
        sexe="H",
        points_system={"win": 1, "draw": 0, "loss": 0},
    )

    classements = phase.classement_par_conference_detaille()

    assert classements["East"][0]["team"] == celtics
    assert classements["East"][0]["points"] == 1
    assert classements["East"][0]["played"] == 1
    assert classements["East"][0]["wins"] == 1
    assert classements["East"][0]["losses"] == 0
    assert classements["East"][0]["diff"] == 10
