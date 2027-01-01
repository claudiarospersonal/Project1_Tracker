"""Replace the parts of MicroPython that do not exist on the computer."""

import sys
import time
import types

import pytest


class FakeLoRa:
    """A UART with a LoRa module on the other end."""

    rssi = 100  # -64 dBm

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
        if data[6] == 6:
            reply = b"\xaf\xaf\x00\x00\xaf\x00\x06\x02" + bytes([self.rssi, 0])
            self.incoming = reply + bytes([sum(reply) & 0xFF]) + b"\r\n"
            return
        kind, size = data[6], len(self.settings)
        if data[7] != size:  # another firmware: not recognised, so transmitted
            self.on_air.append(data)
            return
        if kind == 1 and self.obeys:
            self.settings = data[8:-3]
        reply = b"\xaf\xaf\x00\x00\xaf\x00" + bytes([kind, size]) + self.settings
        self.incoming = b"noise" + reply + bytes([sum(reply) & 0xFF]) + b"\r\n"


class FakePin:
    IN, OUT, PULL_UP = range(3)
    values = []
    level = 1

    def __init__(self, number, mode=None, pull=None):
        FakePin.number = number

    def value(self, value=None):
        if value is None:
            return FakePin.level
        FakePin.values.append(value)


class FakePWM:
    tones = []
    playing = False

    def __init__(self, pin, freq, duty_u16):
        FakePWM.tones.append(freq)
        FakePWM.playing = duty_u16 > 0

    def duty_u16(self, duty):
        FakePWM.playing = duty > 0

    def deinit(self):
        FakePWM.playing = False


class FakeTimer:
    PERIODIC = 1
    created = {}

    def __init__(self, number):
        FakeTimer.created[number] = self

    def init(self, period, mode, callback):
        self.period, self.callback, self.running = period, callback, True

    def deinit(self):
        self.running = False


sys.modules["machine"] = types.SimpleNamespace(
    UART=FakeLoRa, Pin=FakePin, PWM=FakePWM, Timer=FakeTimer
)


class FakeWLAN:
    """The Wi-Fi of the board."""

    def __init__(self, interface):
        FakeWLAN.created = self

    def active(self, on):
        self.on = on

    def config(self, **settings):
        self.settings = settings

    def ifconfig(self, addresses):
        self.addresses = addresses


sys.modules["network"] = types.SimpleNamespace(WLAN=FakeWLAN, AP_IF=1)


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
    FakePin.level = 1
    return FakePin


@pytest.fixture
def pwm():
    FakePWM.tones = []
    FakePWM.playing = False
    return FakePWM


@pytest.fixture
def timers():
    """The timers created by the test, by number."""
    FakeTimer.created = {}
    return FakeTimer.created
