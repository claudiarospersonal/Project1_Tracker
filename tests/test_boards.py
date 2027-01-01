import types
from pathlib import Path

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


def test_install_copies_the_code_and_starts_the_module():
    command = boards.install_command("COM5", "find")
    assert command[1:5] == ["-m", "mpremote", "connect", "COM5"]
    copied = command[command.index("cp") + 1 : command.index(":")]
    assert {"autostart.py", "find.py", "lora.py", "page.html"} <= {Path(path).name for path in copied}
    assert command[-1] == "reset"


def test_install_writes_a_valid_startup_file(tmp_path, monkeypatch):
    command = boards.install_command("COM5", "find")
    monkeypatch.chdir(tmp_path)
    exec(command[command.index("exec") + 1])
    startup = (tmp_path / "main.py").read_text()
    assert startup == "import autostart, find; autostart.run(find)"
