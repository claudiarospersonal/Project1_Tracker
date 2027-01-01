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


@pytest.fixture
def click(press, timers, monkeypatch):
    """Return a function that makes a group of clicks 200 ms apart and waits for it to end."""

    def click_group(start, count):
        for i in range(count):
            press(start + 200 * i)
        monkeypatch.setattr(button.time, "ticks_ms", lambda: start + 200 * count + 400, raising=False)
        timers[-1].callback(None)

    return click_group


def test_off_until_the_first_click(press):
    found = button.Button()
    assert found.on is False
    press(0)
    assert found.on is True


def test_two_clicks_turn_it_off(click):
    found = button.Button()
    click(0, 1)
    click(5000, 2)
    assert found.on is False


def test_two_slow_clicks_do_nothing(press, click):
    found = button.Button()
    press(0)
    press(5000)
    click(5500, 1)
    assert (found.on, found.muted) == (True, False)


def test_three_clicks_turn_the_sound_off_and_on(click):
    found = button.Button()
    click(0, 1)
    click(5000, 3)
    assert (found.on, found.muted) == (True, True)
    click(9000, 3)
    assert (found.on, found.muted) == (True, False)


def test_waits_for_the_third_click(press):
    found = button.Button()
    for ms in (0, 5000, 5300):
        press(ms)
    assert found.on is True


def test_two_clicks_also_stop_a_silent_search(click):
    found = button.Button()
    click(0, 1)
    click(5000, 3)
    click(9000, 2)
    assert found.on is False
    click(12000, 1)
    assert (found.on, found.muted) == (True, False)


@pytest.mark.parametrize("count", [1, 2, 3])
def test_any_clicks_start_it_with_sound(click, count):
    found = button.Button()
    click(0, count)
    assert (found.on, found.muted) == (True, False)


def test_a_button_held_at_the_start_is_not_a_click(pin, timers):
    pin.level = 0
    found = button.Button()
    timers[-1].callback(None)
    assert found.on is False
