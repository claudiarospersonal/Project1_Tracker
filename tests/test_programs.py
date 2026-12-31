import types

import pytest

from pc import programs


@pytest.fixture
def log(monkeypatch):
    """Record what is done to the boards instead of doing it."""
    log = []

    def start(port, module):
        log.append(("start", port, module))
        return types.SimpleNamespace(
            stdout=iter(["Tracker listening\n"]), kill=lambda: None, wait=lambda: None
        )

    monkeypatch.setattr(programs.boards, "start", start)
    monkeypatch.setattr(programs.boards, "run", lambda *args: log.append(("run", *args)))
    monkeypatch.setattr(programs.boards, "stop", lambda port: log.append(("stop", port)))
    return log


STOPPED = [("stop", "COM3"), ("stop", "COM4")]


def test_find_starts_the_tracker_first_and_stops_both(log):
    programs.find(["COM3", "COM4"], "COM3", "COM4")
    assert log == [("start", "COM3", "tracker"), ("run", "COM4", "find")] + STOPPED


def test_find_needs_both_boards(log):
    with pytest.raises(SystemExit, match="COM4"):
        programs.find(["COM3"], "COM3", "COM4")
    assert log == []


def test_find_stops_both_on_ctrl_c(log, monkeypatch, capsys):
    def interrupt(*args):
        raise KeyboardInterrupt

    monkeypatch.setattr(programs.boards, "run", interrupt)
    programs.find(["COM3", "COM4"], "COM3", "COM4")
    assert log[1:] == STOPPED
    assert "Stopped" in capsys.readouterr().out


def test_find_stops_both_if_the_receiver_fails(log, monkeypatch):
    def fail(*args):
        raise RuntimeError

    monkeypatch.setattr(programs.boards, "run", fail)
    with pytest.raises(RuntimeError):
        programs.find(["COM3", "COM4"], "COM3", "COM4")
    assert log[1:] == STOPPED


def test_wait_until_listening_exits_if_the_tracker_fails():
    with pytest.raises(SystemExit):
        programs.wait_until_listening(types.SimpleNamespace(stdout=iter(["error\n"])))
