"""Answer PONG to every PING, until the board is stopped."""

import time

import lora


def answer(line):
    """Return the PONG for a received line, or None if it is not a PING."""
    start = line.find(b"PING ")
    if start < 0 or not line.endswith(b"\n"):
        return None
    return b"PONG " + line[start + 5 :]


def run():
    uart = lora.connect()
    print("Tracker listening")
    while True:
        pong = answer(uart.readline() or b"")
        if pong:
            time.sleep_ms(300)  # let the receiver go back to listening
            uart.write(pong)
            print("Sent", pong)
