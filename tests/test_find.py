import itertools
import types

import pytest

import find


def replies_with(uart, reply):
    """Make the fake tracker send reply after each PING."""
    transmit = uart.write

    def write(data):
        transmit(data)
        if data == "PING 3\n":
            uart.incoming += reply

    uart.write = write
    return uart


@pytest.fixture
def clock(monkeypatch):
    """Advance 5 ms each time the code asks for the time."""
    now = itertools.count(0, 5)
    monkeypatch.setattr(find.time, "ticks_ms", lambda: next(now), raising=False)


@pytest.mark.parametrize(
    "dbm, ms", [(-10, 100), (-25, 100), (-60, 800), (-95, 1500), (-120, 1500)]
)
def test_beep_interval(dbm, ms):
    assert find.beep_interval(dbm) == ms


def test_mean_skips_lost_pongs():
    assert find.mean_heard([-20, None, -30]) == -25
    assert find.mean_heard([None, None]) is None


def test_ping_rssi_reads_the_strength_of_the_pong(make_lora, clock):
    uart = replies_with(make_lora(), b"\xfePONG 3\n")
    assert find.ping_rssi(uart, 3) == -64
    assert uart.on_air == [b"PING 3\n"]


def test_ping_rssi_drops_a_late_pong(make_lora, clock):
    uart = make_lora()
    uart.incoming = b"PONG 3\n"
    assert find.ping_rssi(uart, 3) is None


@pytest.mark.parametrize("reply", [b"", b"PONG 2\n", b"PONG 33\n"])
def test_ping_rssi_gives_up_without_its_pong(make_lora, clock, reply):
    assert find.ping_rssi(replies_with(make_lora(), reply), 3) is None


def test_search_goes_silent_and_ends_when_turned_off(monkeypatch, capsys):
    button = types.SimpleNamespace(on=True, muted=False)
    beeper = types.SimpleNamespace(interval_ms=None)
    results = iter([-25, None, None, None, None, -25])
    intervals = []
    shown = []

    def ping_rssi(uart, n):
        intervals.append(beeper.interval_ms)
        shown.append(dict(find.web.status))
        button.on = n < 6
        return next(results)

    monkeypatch.setattr(find, "ping_rssi", ping_rssi)
    find.search(None, beeper, button)
    assert intervals == [1500, 100, 100, 100, 100, None]
    assert beeper.interval_ms is None
    assert [status["dbm"] for status in shown] == [None, -25, -25, -25, -25, None]
    assert all(status["searching"] for status in shown)
    assert find.web.status == {"searching": False, "dbm": None}
    assert capsys.readouterr().out.count("No signal") == 1


def test_search_goes_on_without_sound(monkeypatch):
    button = types.SimpleNamespace(on=True, muted=True)
    beeper = types.SimpleNamespace(interval_ms=None)
    heard = []

    def ping_rssi(uart, n):
        heard.append((beeper.interval_ms, find.web.status["dbm"]))
        button.on = n < 2
        return -25

    monkeypatch.setattr(find, "ping_rssi", ping_rssi)
    find.search(None, beeper, button)
    assert heard[1] == (None, -25)


def test_run_waits_for_a_click_and_stops_the_timers(monkeypatch, pin, pwm, timers, capsys):
    class Stop(Exception):
        pass

    def search(uart, beeper, button):
        assert button.on
        raise Stop

    def click_while_waiting(ms):
        if -1 in timers:
            pin.level = 1 - pin.level
            timers[-1].callback(None)

    monkeypatch.setattr(find, "search", search)
    monkeypatch.setattr(find.web, "start", lambda: None)
    monkeypatch.setattr(find.time, "sleep_ms", click_while_waiting)
    with pytest.raises(Stop):
        find.run()
    assert "Click the button to start" in capsys.readouterr().out
    assert timers[1].running is False
    assert timers[-1].running is False
