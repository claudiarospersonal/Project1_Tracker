import pytest

import check


@pytest.mark.parametrize("level, state", [(1, "high"), (0, "low")])
def test_txd_state_when_the_lora_holds_the_line(pin, level, state):
    pin.level = level
    assert check.txd_state() == state


def test_txd_state_floating_when_the_pull_resistor_wins(monkeypatch, pin):
    levels = iter([0, 1])  # pull-down, then pull-up
    monkeypatch.setattr(pin, "value", lambda self: next(levels))
    assert check.txd_state() == "floating"


@pytest.mark.parametrize("level, held", [(1, True), (0, False)])
def test_rxd_is_held_high(pin, level, held):
    pin.level = level
    assert check.rxd_is_held_high() is held


def test_rxd_that_drifts_is_not_held_high(monkeypatch, pin):
    readings = iter([2_900_000, 2_900_000, 900_000])
    monkeypatch.setattr(check.ADC, "read_uv", lambda self: next(readings))
    assert not check.rxd_is_held_high()


def fake_uart(monkeypatch, make_lora, incoming):
    uart = make_lora()
    uart.incoming = incoming
    monkeypatch.setattr(check, "UART", lambda *args, **kwargs: uart)
    return uart


def test_power_on_message_returns_the_text(monkeypatch, make_lora, pin):
    fake_uart(monkeypatch, make_lora, b"\x009600 N 8 1 DRF1278X V2.7\r\n")
    assert b"V2.7" in check.power_on_message()


def test_power_on_message_keeps_listening_after_the_noise_of_the_wire(
    monkeypatch, make_lora, pin
):
    uart = fake_uart(monkeypatch, make_lora, b"")
    chunks = iter([b"\x00", None, b"9600 N 8 1 DRF1278X V2.7"])
    uart.read = lambda: next(chunks)
    assert b"V2.7" in check.power_on_message()


def test_power_on_message_gives_up(monkeypatch, make_lora, pin):
    fake_uart(monkeypatch, make_lora, b"")
    assert check.power_on_message() == b""


def test_run_does_not_listen_without_power(monkeypatch, pin, capsys):
    pin.level = 0
    monkeypatch.setattr(check, "power_on_message", None)
    check.run()
    assert "FAIL" in capsys.readouterr().out


def test_run_sends_nothing(monkeypatch, make_lora, pin):
    uart = fake_uart(monkeypatch, make_lora, b"hello")
    uart.write = None
    check.run()
