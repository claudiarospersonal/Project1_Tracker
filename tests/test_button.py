import pytest

import button


@pytest.fixture
def press(pin, timers, monkeypatch):
    """Return a function that clicks the button at a time in ms."""

    def click_at(ms):
        monkeypatch.setattr(button.time, "ticks_ms", lambda: ms, raising=False)
        for pin.level in (0, 0, 1):
            timers[-1].callback(None)

    return click_at


def test_off_until_the_first_click(press):
    found = button.Button()
    assert found.on is False
    press(0)
    assert found.on is True


def test_a_double_click_turns_it_off(press):
    found = button.Button()
    for ms in (0, 5000, 5300):
        press(ms)
    assert found.on is False


def test_two_slow_clicks_do_not_turn_it_off(press):
    found = button.Button()
    for ms in (0, 5000, 5500):
        press(ms)
    assert found.on is True


def test_a_double_click_from_off_leaves_it_on(press):
    found = button.Button()
    for ms in (0, 200):
        press(ms)
    assert found.on is True


def test_one_click_turns_it_on_again(press):
    found = button.Button()
    for ms in (0, 5000, 5300, 9000):
        press(ms)
    assert found.on is True


def test_a_button_held_at_the_start_is_not_a_click(pin, timers):
    pin.level = 0
    found = button.Button()
    timers[-1].callback(None)
    assert found.on is False
