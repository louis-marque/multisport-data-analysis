"""Tests pour le stockage des donnees utilisees par les interfaces."""

from pathlib import Path

from interface import data_store
from interface.data_store import DataStore, SPORT_CONFIGS, loader_working_directory


class FakeCompetitionLoader:
    """Loader factice pour verifier le cache de DataStore."""

    calls = []

    def __init__(self, config) -> None:
        """Memorise la configuration recue."""
        self.config = config
        self.calls.append(config)

    def load_competitions(self):
        """Retourne une competition factice."""
        return [f"competition-{self.config['name']}"]


def test_data_store_initializes_available_configs():
    store = DataStore()

    assert store.cache == {}
    assert store.configs == dict(SPORT_CONFIGS)
    assert "Basketball" in store.configs


def test_competitions_for_loads_once_and_reuses_cache(monkeypatch):
    FakeCompetitionLoader.calls = []
    monkeypatch.setattr(data_store, "CompetitionLoader", FakeCompetitionLoader)
    store = DataStore()
    store.configs = {"Sport test": {"name": "test"}}

    first = store.competitions_for("Sport test")
    second = store.competitions_for("Sport test")

    assert first == ["competition-test"]
    assert second is first
    assert FakeCompetitionLoader.calls == [{"name": "test"}]


def test_all_loaded_competitions_returns_cached_competitions():
    store = DataStore()
    store.cache = {
        "Sport A": ["competition-a1", "competition-a2"],
        "Sport B": ["competition-b1"],
    }

    assert store.all_loaded_competitions() == [
        "competition-a1",
        "competition-a2",
        "competition-b1",
    ]


def test_load_all_uses_each_configured_sport(monkeypatch):
    FakeCompetitionLoader.calls = []
    monkeypatch.setattr(data_store, "CompetitionLoader", FakeCompetitionLoader)
    monkeypatch.setattr(
        data_store,
        "SPORT_CONFIGS",
        [
            ("Sport A", {"name": "a"}),
            ("Sport B", {"name": "b"}),
        ],
    )
    store = DataStore()

    competitions = store.load_all()

    assert competitions == ["competition-a", "competition-b"]
    assert FakeCompetitionLoader.calls == [{"name": "a"}, {"name": "b"}]


def test_loader_working_directory_restores_previous_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    with loader_working_directory():
        assert Path.cwd() == data_store.SRC_DIR

    assert Path.cwd() == tmp_path
