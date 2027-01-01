"""Beep faster and show a sonar as the tracker gets closer. The button starts and stops the search."""

import time

import led
import lora
import web
from beeper import Beeper
from button import Button

# A PING at SF7 takes about 40 ms on air and the band allows 10 % of the time.
PERIOD_MS = 500
ANSWER_TIMEOUT_MS = 600  # a PONG takes about 320 ms
READINGS = 4  # the mean covers the last 2 s

NEAR_DBM, FAR_DBM = -25, -95
FASTEST_MS, SLOWEST_MS = 100, 1500


def beep_interval(dbm):
    """Return the milliseconds between beeps for a signal strength."""
    dbm = min(NEAR_DBM, max(FAR_DBM, dbm))
    return FASTEST_MS + int((NEAR_DBM - dbm) * (SLOWEST_MS - FASTEST_MS) / (NEAR_DBM - FAR_DBM))


def mean_heard(readings):
    """Return the mean of the readings, skipping lost PONGs, or None if all were lost."""
    heard = [dbm for dbm in readings if dbm is not None]
    return sum(heard) / len(heard) if heard else None


def ping_rssi(uart, n):
    """Send PING n and return the dBm of its PONG, or None."""
    while uart.any():
        uart.read(uart.any())  # drop old input
    pong = f"PONG {n}\n".encode()
    raw = b""
    start = time.ticks_ms()
    uart.write(f"PING {n}\n")
    # uart.readline() would stop the beeps and the LED until the PONG arrives.
    while time.ticks_diff(time.ticks_ms(), start) < ANSWER_TIMEOUT_MS:
        time.sleep_ms(5)
        if uart.any():
            raw += uart.read(uart.any()) or b""
            if pong in raw:
                return lora.read_rssi(uart)
    return None


def search(uart, beeper, button):
    """Beep until the button turns the search off."""
    beeper.interval_ms = SLOWEST_MS  # beep now, to confirm the click
    readings = []
    n = 0
    web.status["searching"] = True
    while button.on:
        start = time.ticks_ms()
        n = n % 99 + 1  # two digits at most, to keep the message short
        dbm = ping_rssi(uart, n)
        readings = (readings + [dbm])[-READINGS:]
        mean = mean_heard(readings)
        silent = mean is None or button.muted
        beeper.interval_ms = None if silent else beep_interval(mean)
        web.status["dbm"] = mean
        if mean is None:
            print("No signal")
        else:
            sound = "sound off" if button.muted else f"a beep every {beeper.interval_ms} ms"
            print(f"RSSI {dbm} dBm, mean {mean:.1f}, {sound}")
        time.sleep_ms(max(0, PERIOD_MS - time.ticks_diff(time.ticks_ms(), start)))
    beeper.interval_ms = None
    web.status.update(searching=False, dbm=None)


def run():
    uart = lora.connect(spreading_factor=7)
    led.start_flashing()  # the LoRa is ready
    web.start()
    beeper = Beeper()
    button = Button()
    try:
        while True:
            print("Click the button to start")
            while not button.on:
                time.sleep_ms(20)
            print("Searching. Two clicks stop it, three turn the sound off or on")
            search(uart, beeper, button)
    finally:
        button.stop()
        beeper.stop()
