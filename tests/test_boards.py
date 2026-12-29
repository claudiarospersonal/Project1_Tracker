import types

import pytest

from pc import boards


def connect_ports(monkeypatch, *ports):
    found = [types.SimpleNamespace(device=device, vid=vid) for device, vid in ports]
    monkeypatch.setattr(boards.list_ports, "comports", lambda: found)


def test_find_boards_ignores_other_devices(monkeypatch):
    connect_ports(monkeypatch, ("COM1", None), ("COM2", 0x1234), ("COM5", 0x303A))
    assert boards.find_boards() == ["COM5"]


def test_find_boards_exits_without_boards(monkeypatch):
    connect_ports(monkeypatch)
    with pytest.raises(SystemExit):
        boards.find_boards()


def test_call_runs_the_module_from_src():
    command = boards.call("COM5", "blink")
    assert command[1:5] == ["-m", "mpremote", "connect", "COM5"]
    assert command[-1] == "import blink; blink.run()"
    assert (boards.SRC / "blink.py").exists()
