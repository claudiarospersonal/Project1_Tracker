import blink


def test_blinks_and_ends_with_the_led_off(pin):
    blink.run()
    assert pin.number == 8
    assert pin.values.count(0) == 20
    assert pin.values[-1] == 1
