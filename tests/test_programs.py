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


def test_blink_runs_on_every_board(log):
    programs.blink(["COM3", "COM4"])
    assert log == [("run", "COM3", "blink"), ("run", "COM4", "blink")]


def test_check_lora_runs_on_every_board(log):
    programs.check_lora(["COM3", "COM4"])
    assert log == [("run", "COM3", "check"), ("run", "COM4", "check")]


def test_ping_pong_starts_the_tracker_first_and_stops_both(log):
    programs.ping_pong(["COM3", "COM4"], "COM3", "COM4")
    assert log == [("start", "COM3", "tracker"), ("run", "COM4", "receiver")] + STOPPED


def test_measure_rssi_runs_on_the_receiver(log):
    programs.measure_rssi(["COM3", "COM4"], "COM3", "COM4")
    assert log == [("start", "COM3", "tracker"), ("run", "COM4", "rssi")] + STOPPED


def test_fast_rssi_uses_the_fast_tracker(log):
    programs.fast_rssi(["COM3", "COM4"], "COM3", "COM4")
    assert log == [("start", "COM3", "fast_tracker"), ("run", "COM4", "fast_rssi")] + STOPPED


def test_ping_pong_needs_both_boards(log):
    with pytest.raises(SystemExit, match="COM4"):
        programs.ping_pong(["COM3"], "COM3", "COM4")
    assert log == []


def test_ping_pong_stops_both_if_the_receiver_fails(log, monkeypatch):
    def fail(*args):
        raise RuntimeError

    monkeypatch.setattr(programs.boards, "run", fail)
    with pytest.raises(RuntimeError):
        programs.ping_pong(["COM3", "COM4"], "COM3", "COM4")
    assert log[1:] == STOPPED


def test_wait_until_listening_exits_if_the_tracker_fails():
    with pytest.raises(SystemExit):
        programs.wait_until_listening(types.SimpleNamespace(stdout=iter(["error\n"])))
