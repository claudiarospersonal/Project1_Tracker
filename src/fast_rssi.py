"""Send 2 PINGs per second for 10 s at SF7 and print the mean signal strength."""

import time

import lora
from receiver import ping

PINGS = 20
# A PING at SF7 takes about 40 ms on air and the band allows 10 % of the time.
PERIOD_MS = 500


def run():
    uart = lora.connect(spreading_factor=7)
    uart.init(timeout=1000)  # how long readline() waits for the answer
    readings = []
    answers = 0
    start = time.ticks_ms()
    for n in range(1, PINGS + 1):
        ping_start = time.ticks_ms()
        ms = ping(uart, n)
        if ms is None:
            print(f"PING {n} -> no answer")
        else:
            answers += 1
            dbm = lora.read_rssi(uart)
            print(f"PING {n} -> PONG in {ms} ms, RSSI {dbm} dBm")
            if dbm is not None:
                readings.append(dbm)
        time.sleep_ms(max(0, PERIOD_MS - time.ticks_diff(time.ticks_ms(), ping_start)))
    seconds = time.ticks_diff(time.ticks_ms(), start) / 1000
    print(f"{answers} of {PINGS} answered in {seconds:.1f} s")
    if readings:
        mean = sum(readings) / len(readings)
        print(f"Mean RSSI {mean:.1f} dBm, from {min(readings)} to {max(readings)}")
