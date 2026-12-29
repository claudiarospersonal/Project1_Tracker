import pytest

import receiver


def replies_with(uart, reply):
    """Make the fake tracker send reply after each PING."""
    transmit = uart.write

    def write(data):
        transmit(data)
        uart.incoming += reply

    uart.write = write
    return uart


@pytest.mark.parametrize("reply", [b"PONG 3\n", b"\xfePONG 3\n"])
def test_ping_returns_the_time_of_its_pong(make_lora, reply):
    uart = replies_with(make_lora(), reply)
    assert receiver.ping(uart, 3) == 0
    assert uart.on_air == [b"PING 3\n"]


@pytest.mark.parametrize("reply", [b"", b"PONG 2\n", b"PONG 3"])
def test_ping_without_its_pong_returns_none(make_lora, reply):
    assert receiver.ping(replies_with(make_lora(), reply), 3) is None


def test_ping_drops_a_late_pong(make_lora):
    uart = replies_with(make_lora(), b"PONG 3\n")
    uart.incoming = b"PONG 2\n"
    assert receiver.ping(uart, 3) == 0


def test_run_sends_ten_pings(make_lora, monkeypatch, capsys):
    uart = make_lora()
    monkeypatch.setattr(receiver.lora, "connect", lambda: uart)
    receiver.run()
    assert uart.on_air == [f"PING {n}\n".encode() for n in range(1, 11)]
    assert capsys.readouterr().out.count("no answer") == 10
