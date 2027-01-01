import pytest

from pc import programs


@pytest.fixture
def installed(monkeypatch):
    """Record what is installed on each board instead of installing it."""
    installed = []
    monkeypatch.setattr(programs.boards, "install", lambda *args: installed.append(args))
    return installed


def test_install_puts_each_program_on_its_board(installed):
    programs.install(["COM3", "COM4"], "COM3", "COM4")
    assert installed == [("COM3", "tracker"), ("COM4", "find")]


@pytest.mark.parametrize("ports, missing", [(["COM3"], "COM4"), (["COM4"], "COM3")])
def test_install_changes_nothing_without_both_boards(installed, ports, missing):
    with pytest.raises(SystemExit, match=missing):
        programs.install(ports, "COM3", "COM4")
    assert installed == []
