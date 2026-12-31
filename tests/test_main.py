import pytest

import main


@pytest.fixture
def log(monkeypatch):
    """Record which program runs instead of running it."""
    log = []
    monkeypatch.setattr(main, "find_boards", lambda: ["COM6", "COM7"])
    monkeypatch.setattr(main, "ping_pong", lambda *args: log.append(("ping-pong", *args)))
    monkeypatch.setattr(main, "measure_rssi", lambda *args: log.append(("rssi", *args)))
    monkeypatch.setattr(main, "fast_rssi", lambda *args: log.append(("fast-rssi", *args)))
    return log


@pytest.mark.parametrize("name", ["ping-pong", "rssi", "fast-rssi"])
def test_main_runs_the_program_chosen(log, monkeypatch, name):
    monkeypatch.setattr(main, "choose", lambda options: name)
    main.main()
    assert log == [(name, ["COM6", "COM7"], main.TRACKER_PORT, main.RECEIVER_PORT)]


@pytest.mark.parametrize("name", ["blink", "check_lora"])
def test_main_passes_the_boards(monkeypatch, name):
    ports = []
    monkeypatch.setattr(main, "find_boards", lambda: ["COM6"])
    monkeypatch.setattr(main, name, ports.append)
    monkeypatch.setattr(main, "choose", lambda options: name.replace("_", "-"))
    main.main()
    assert ports == [["COM6"]]


def test_reference_rssi_does_not_look_for_boards():
    assert main.PROGRAMS["reference-rssi"][1] is main.reference_rssi


def test_main_runs_nothing_if_you_quit(log, monkeypatch):
    monkeypatch.setattr(main, "choose", lambda options: None)
    main.main()
    assert log == []
