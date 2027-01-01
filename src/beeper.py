"""Repeat a short beep in the background, while the radio waits for messages."""

from machine import PWM, Pin, Timer

BUZZER_PIN = 1  # drives the base of the transistor through 1 kOhm
TONE_HZ = 2000
VOLUME = 5  # % of each cycle with current: 50 is the loudest
BEEP_MS = 50


class Beeper:
    def __init__(self):
        self.interval_ms = None  # from one beep to the next, None is silence
        self.elapsed_ms = 0
        self.pwm = PWM(Pin(BUZZER_PIN), freq=TONE_HZ, duty_u16=0)
        self.timer = Timer(1)
        self.timer.init(period=BEEP_MS, mode=Timer.PERIODIC, callback=self.tick)

    def tick(self, timer):
        if self.interval_ms is None:
            self.pwm.duty_u16(0)
            self.elapsed_ms = 0
            return
        self.pwm.duty_u16(65535 * VOLUME // 100 if self.elapsed_ms == 0 else 0)
        self.elapsed_ms += BEEP_MS
        if self.elapsed_ms >= self.interval_ms:
            self.elapsed_ms = 0

    def stop(self):
        self.timer.deinit()
        self.pwm.deinit()
        Pin(BUZZER_PIN, Pin.OUT).value(0)  # transistor off, no current in the buzzer
