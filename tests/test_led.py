import led


def test_flashes_once_per_second(pin, timers):
    led.start_flashing()
    pin.level = 1
    timers[0].callback(None)
    pin.level = 0
    timers[0].callback(None)
    assert pin.number == 8
    assert pin.values == [0, 1]
    assert timers[0].period == 500
