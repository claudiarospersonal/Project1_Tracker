import pytest

import tracker


def test_answers_with_the_same_number():
    assert tracker.answer(b"PING 7\n") == b"PONG 7\n"


def test_ignores_noise_before_the_ping():
    assert tracker.answer(b"\xfe\x01PING 7\n") == b"PONG 7\n"


@pytest.mark.parametrize("line", [b"", b"hello\n", b"PING 7", b"PONG 7\n"])
def test_does_not_answer_anything_else(line):
    assert tracker.answer(line) is None


def test_run_transmits_only_the_pong(make_lora, monkeypatch):
    class Stop(Exception):
        pass

    uart = make_lora()
    lines = iter([None, b"PING 1\n", b"noise\n"])

    def readline():
        try:
            return next(lines)
        except StopIteration:
            raise Stop

    uart.readline = readline
    monkeypatch.setattr(tracker.lora, "connect", lambda: uart)
    with pytest.raises(Stop):
        tracker.run()
    assert uart.on_air == [b"PONG 1\n"]
