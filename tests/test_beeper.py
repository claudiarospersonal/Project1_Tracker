import pytest

from beeper import Beeper


@pytest.fixture
def beeper(pin, pwm, timers):
    return Beeper()


def ticks(beeper, count):
    """Return if the buzzer sounds after each tick of the timer."""
    sounds = []
    for _ in range(count):
        beeper.tick(None)
        sounds.append(beeper.pwm.playing)
    return sounds


def test_silent_until_it_has_an_interval(beeper):
    assert ticks(beeper, 3) == [False] * 3


def test_beeps_once_per_interval(beeper):
    beeper.interval_ms = 200
    assert ticks(beeper, 8) == [True, False, False, False] * 2


def test_the_fastest_beeps_still_have_a_gap(beeper):
    beeper.interval_ms = 100
    assert ticks(beeper, 4) == [True, False] * 2


def test_goes_silent_when_the_signal_is_lost(beeper):
    beeper.interval_ms = 100
    ticks(beeper, 1)
    beeper.interval_ms = None
    assert ticks(beeper, 1) == [False]


def test_stop_leaves_the_transistor_off(beeper, pin, timers):
    beeper.interval_ms = 100
    ticks(beeper, 1)
    beeper.stop()
    assert beeper.pwm.playing is False
    assert timers[1].running is False
    assert pin.values == [0]
