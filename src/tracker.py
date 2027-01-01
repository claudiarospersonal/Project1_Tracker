"""Answer PONG to every PING and flash the LED, until the board is stopped."""

import time

import led
import lora


def answer(line):
    """Return the PONG for a received line, or None if it is not a PING."""
    start = line.find(b"PING ")
    if start < 0 or not line.endswith(b"\n"):
        return None
    return b"PONG " + line[start + 5 :]


def run():
    uart = lora.connect(spreading_factor=7)
    led.start_flashing()  # the LoRa is ready
    print("Tracker listening")
    while True:
        pong = answer(uart.readline() or b"")
        if pong:
            time.sleep_ms(50)  # the receiver needs time to go back to listening
            uart.write(pong)
