"""Blink the on-board LED. Does not use the LoRa."""

import time

from machine import Pin


def run():
    led = Pin(8, Pin.OUT)
    for i in range(40):
        led.value(i % 2)
        time.sleep(0.3)
    led.value(1)  # active low: 1 is off
