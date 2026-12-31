"""One click turns the search on, a double click turns it off."""

import time

from machine import Pin, Timer

BUTTON_PIN = 0  # the other side of the button goes to G
SAMPLE_MS = 20  # longer than the bounce of the contacts
DOUBLE_CLICK_MS = 400  # longest time between the two clicks


class Button:
    def __init__(self):
        self.on = False
        self.last_click = None
        self.pin = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        self.was_pressed = self.is_pressed()
        # Timers 0 and 1 belong to the LED and the beeper, -1 is a software timer.
        self.timer = Timer(-1)
        self.timer.init(period=SAMPLE_MS, mode=Timer.PERIODIC, callback=self.sample)

    def is_pressed(self):
        return self.pin.value() == 0

    def sample(self, timer):
        pressed = self.is_pressed()
        if pressed and not self.was_pressed:
            self.click(time.ticks_ms())
        self.was_pressed = pressed

    def click(self, now):
        if not self.on:
            self.on = True
            self.last_click = None
        elif (
            self.last_click is not None
            and time.ticks_diff(now, self.last_click) <= DOUBLE_CLICK_MS
        ):
            self.on = False
        else:
            self.last_click = now

    def stop(self):
        self.timer.deinit()
