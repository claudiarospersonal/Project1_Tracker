"""Send 10 PINGs and print the signal strength of each PONG."""

import time

import lora
from receiver import ping


def run():
    uart = lora.connect()
    uart.init(timeout=8000)  # how long readline() waits for the answer
    for n in range(1, 11):
        if ping(uart, n) is None:
            print(f"PING {n} -> no answer")
        else:
            print(f"PING {n} -> RSSI {lora.read_rssi(uart)} dBm")
        time.sleep(10)  # an SF12 message takes about 1 s on air: do not hog the band
