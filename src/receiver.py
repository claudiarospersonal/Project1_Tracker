"""Send 10 PINGs and print the PONGs."""

import time

import lora


def ping(uart, n):
    """Send PING n. Return the milliseconds until its PONG, or None."""
    while uart.any():
        uart.read(uart.any())  # drop old input
    start = time.ticks_ms()
    uart.write(f"PING {n}\n")
    line = uart.readline() or b""
    if line.endswith(f"PONG {n}\n".encode()):
        return time.ticks_diff(time.ticks_ms(), start)
    return None


def run():
    uart = lora.connect()
    uart.init(timeout=8000)  # how long readline() waits for the answer
    for n in range(1, 11):
        ms = ping(uart, n)
        print(f"PING {n} ->", "no answer" if ms is None else f"PONG in {ms} ms")
        time.sleep(10)  # an SF12 message takes about 1 s on air: do not hog the band
