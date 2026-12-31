import pytest

import rssi


@pytest.fixture
def uart(make_lora, monkeypatch):
    uart = make_lora()
    monkeypatch.setattr(rssi.lora, "connect", lambda: uart)
    return uart


def test_run_prints_the_rssi_of_each_pong(uart, monkeypatch, capsys):
    monkeypatch.setattr(rssi, "ping", lambda uart, n: 2644)
    rssi.run()
    assert capsys.readouterr().out.count("RSSI -64 dBm") == 10


def test_run_does_not_read_the_rssi_without_a_pong(uart, monkeypatch, capsys):
    monkeypatch.setattr(rssi.lora, "read_rssi", None)
    rssi.run()
    assert capsys.readouterr().out.count("no answer") == 10
