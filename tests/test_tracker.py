import pytest

import tracker


def test_answers_with_the_same_number():
    assert tracker.answer(b"PING 7\n") == b"PONG 7\n"


def test_ignores_noise_before_the_ping():
    assert tracker.answer(b"\xfe\x01PING 7\n") == b"PONG 7\n"


@pytest.mark.parametrize("line", [b"", b"hello\n", b"PING 7", b"PONG 7\n"])
def test_does_not_answer_anything_else(line):
    assert tracker.answer(line) is None


def test_run_answers_at_sf7_and_flashes(make_lora, monkeypatch, timers):
    uart = make_lora()
    settings = []
    lines = iter([None, b"PING 1\n", b"noise\n"])
    uart.readline = lambda: next(lines)

    def connect(spreading_factor):
        settings.append(spreading_factor)
        return uart

    monkeypatch.setattr(tracker.lora, "connect", connect)
    with pytest.raises(StopIteration):
        tracker.run()
    assert settings == [7]
    assert uart.on_air == [b"PONG 1\n"]
    assert timers[0].running
