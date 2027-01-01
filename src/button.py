"""One click turns the search on, two turn it off and three turn the sound off or on."""

import time

from machine import Pin, Timer

BUTTON_PIN = 0  # the other side of the button goes to G
SAMPLE_MS = 20  # longer than the bounce of the contacts
NEXT_CLICK_MS = 400  # longest time between two clicks of the same group


class Button:
    def __init__(self):
        self.on = False
        self.muted = False
        self.starting = False
        self.clicks = 0
        self.last_click = 0
        self.pin = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        self.was_pressed = self.is_pressed()
        # Timers 0 and 1 belong to the LED and the beeper, -1 is a software timer.
        self.timer = Timer(-1)
        self.timer.init(period=SAMPLE_MS, mode=Timer.PERIODIC, callback=self.sample)

    def is_pressed(self):
        return self.pin.value() == 0

    def sample(self, timer):
        now = time.ticks_ms()
        if self.clicks and time.ticks_diff(now, self.last_click) > NEXT_CLICK_MS:
            self.finish_group()
        pressed = self.is_pressed()
        if pressed and not self.was_pressed:
            self.click(now)
        self.was_pressed = pressed

    def click(self, now):
        self.clicks += 1
        self.last_click = now
        if not self.on:  # start without waiting to see if more clicks follow
            self.on = True
            self.muted = False
            self.starting = True

    def finish_group(self):
        """Act on the clicks, now that no more are coming."""
        if self.starting:
            self.starting = False  # extra clicks at the start mean nothing
        elif self.clicks == 2:
            self.on = False
        elif self.clicks >= 3:
            self.muted = not self.muted
        self.clicks = 0

    def stop(self):
        self.timer.deinit()
