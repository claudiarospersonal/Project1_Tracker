import sys
import types

import pytest

from pc import menu

OPTIONS = {"blink": "Blink the LED", "ping-pong": "Time PINGs", "rssi": "Signal strength"}


@pytest.mark.parametrize(
    "keys, chosen",
    [
        (["enter"], "blink"),
        (["down", "enter"], "ping-pong"),
        (["down", "down", "up", "enter"], "ping-pong"),
        (["up", "enter"], "rssi"),
        (["down", "down", "down", "enter"], "blink"),
        ([None, "enter"], "blink"),
        (["down", "quit"], None),
    ],
)
def test_choose_moves_with_the_arrows(monkeypatch, keys, chosen):
    left = iter(keys)
    monkeypatch.setattr(menu, "read_key", lambda: next(left))
    assert menu.choose(OPTIONS) == chosen


@pytest.mark.parametrize(
    "typed, key",
    [("\xe0H", "up"), ("\xe0P", "down"), ("\x00P", "down"), ("\xe0K", None),
     ("\r", "enter"), ("\x1b", "quit"), ("\x03", "quit"), ("a", None)],
)
def test_read_key(monkeypatch, typed, key):
    left = iter(typed)
    fake = types.SimpleNamespace(getwch=lambda: next(left))
    monkeypatch.setitem(sys.modules, "msvcrt", fake)
    assert menu.read_key() == key
    assert list(left) == []
