"""Replace the parts of MicroPython that do not exist on the computer."""

import sys
import time
import types

import pytest


class FakeLoRa:
    """A UART with a LoRa module on the other end."""

    def __init__(self, *args, size=14, obeys=True, **kwargs):
        self.settings = bytes([4, 0, 0x6C, 0x80, 0, 11, 0, 7, 0, 0, 0, 7, 0, 0][:size])
        self.obeys = obeys
        self.incoming = b""
        self.on_air = []

    def init(self, **kwargs):
        pass

    def any(self):
        return len(self.incoming)

    def read(self, count=None):
        data, self.incoming = self.incoming, b""
        return data or None

    def readline(self):
        line, newline, self.incoming = self.incoming.partition(b"\n")
        return line + newline or None

    def write(self, data):
        data = data.encode() if isinstance(data, str) else data
        if not data.startswith(b"\xaf\xaf"):
            self.on_air.append(data)
            return
        assert data[-3] == sum(data[:-3]) & 0xFF
        kind, size = data[6], len(self.settings)
        if kind == 2 and data[7] != (14 if size == 14 else 2):
            return
        if kind == 1 and self.obeys:
            self.settings = data[8:-3]
        reply = b"\xaf\xaf\x00\x00\xaf\x00" + bytes([kind, size]) + self.settings
        self.incoming = b"noise" + reply + bytes([sum(reply) & 0xFF]) + b"\r\n"


class FakePin:
    OUT = 1
    values = []

    def __init__(self, number, mode):
        FakePin.number = number

    def value(self, value):
        FakePin.values.append(value)


sys.modules["machine"] = types.SimpleNamespace(UART=FakeLoRa, Pin=FakePin)


@pytest.fixture(autouse=True)
def fake_time(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(time, "sleep_ms", lambda ms: None, raising=False)
    monkeypatch.setattr(time, "ticks_ms", lambda: 0, raising=False)
    monkeypatch.setattr(time, "ticks_diff", lambda a, b: a - b, raising=False)


@pytest.fixture
def make_lora():
    return FakeLoRa


@pytest.fixture
def pin():
    FakePin.values = []
    return FakePin
