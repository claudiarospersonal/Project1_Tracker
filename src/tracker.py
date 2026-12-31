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
    serve(lora.connect(), 300)


def serve(uart, delay_ms):
    """Answer every PING after delay_ms, so the receiver can go back to listening."""
    print("Tracker listening")
    while True:
        pong = answer(uart.readline() or b"")
        if pong:
            time.sleep_ms(delay_ms)
            uart.write(pong)
            print("Sent", pong)
