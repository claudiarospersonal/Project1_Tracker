"""Flash the on-board LED once per second while other code runs."""

from machine import Pin, Timer


def start_flashing():
    led = Pin(8, Pin.OUT)
    # On for half a second, off for the other half.
    Timer(0).init(
        period=500, mode=Timer.PERIODIC, callback=lambda timer: led.value(not led.value())
    )
