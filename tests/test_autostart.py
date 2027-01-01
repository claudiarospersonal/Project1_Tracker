import types

import pytest

import autostart


@pytest.fixture
def resets(monkeypatch):
    resets = []
    monkeypatch.setattr(autostart.machine, "reset", lambda: resets.append(1), raising=False)
    monkeypatch.setattr(autostart.sys, "print_exception", print, raising=False)
    return resets


def test_runs_the_module(resets):
    runs = []
    autostart.run(types.SimpleNamespace(run=lambda: runs.append(1)))
    assert runs == [1]
    assert resets == []


def test_starts_again_after_an_error(resets):
    def fail():
        raise RuntimeError("The LoRa did not return its settings")

    autostart.run(types.SimpleNamespace(run=fail))
    assert resets == [1]


def test_ctrl_c_still_stops_the_board(resets):
    def interrupt():
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        autostart.run(types.SimpleNamespace(run=interrupt))
    assert resets == []
