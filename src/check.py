"""Check the serial link with the LoRa without sending it anything."""

import time

from machine import ADC, UART, Pin

PROBLEMS = {
    "low": "TXD is held low: this LoRa probably has no 5 V, no GND, or EN is not on GND",
    "floating": "nothing holds TXD: its wire makes no contact, or this LoRa has no power",
}


def txd_state():
    """Return "high" (LoRa powered), "low" or "floating"."""
    levels = []
    for pull in (Pin.PULL_DOWN, Pin.PULL_UP):
        txd = Pin(3, Pin.IN, pull)
        time.sleep_ms(10)
        levels.append(txd.value())
    if levels == [1, 1]:
        return "high"
    return "low" if levels == [0, 0] else "floating"


def rxd_is_held_high():
    """True if the LoRa pulls its RXD line up. False proves nothing.

    Only measure: pulling RXD down could look like a byte, and be transmitted.
    """
    rxd = ADC(Pin(4))
    time.sleep_ms(500)  # let any charge left on a loose wire leak away
    for _ in range(50):
        if rxd.read_uv() < 2_000_000:
            return False
        time.sleep_ms(2)
    return True


def power_on_message(seconds=30):
    """Return what the module says when its 5 V wire is plugged in again."""
    Pin(4, Pin.IN, Pin.PULL_UP)  # keep the RXD line of the LoRa quiet
    uart = UART(1, 9600, tx=-1, rx=3, timeout=100, timeout_char=100)
    message = b""
    for _ in range(seconds * 10):
        message += uart.read() or b""
        if len(message) > 10:  # more than the noise of moving the wire
            break
    return message


def run():
    state = txd_state()
    if state != "high":
        print("FAIL:", PROBLEMS[state])
        return
    print("OK: the LoRa has power and its TXD wire works")
    if rxd_is_held_high():
        print("OK: the RXD wire makes contact")
    else:
        print("UNKNOWN: no sign of the RXD wire. It may be loose, or this LoRa has no pull-up")
    print("Now unplug its 5 V wire at the C3 end, wait 3 s and plug it back (30 s)")
    print("Power-on message:", power_on_message())
