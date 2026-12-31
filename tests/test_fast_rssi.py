import fast_rssi
import fast_tracker


def test_run_prints_the_answers_and_the_mean(monkeypatch, capsys):
    readings = iter([-20, None] + [-23] * 17)
    monkeypatch.setattr(fast_rssi, "ping", lambda uart, n: None if n == 1 else 400)
    monkeypatch.setattr(fast_rssi.lora, "read_rssi", lambda uart: next(readings))
    fast_rssi.run()
    out = capsys.readouterr().out
    assert "19 of 20 answered" in out
    assert "Mean RSSI -22.8 dBm, from -23 to -20" in out


def test_run_prints_no_mean_without_answers(monkeypatch, capsys):
    monkeypatch.setattr(fast_rssi, "ping", lambda uart, n: None)
    fast_rssi.run()
    out = capsys.readouterr().out
    assert "0 of 20 answered" in out
    assert "Mean" not in out


def test_fast_tracker_listens_at_sf7(monkeypatch):
    served = []
    monkeypatch.setattr(fast_tracker.tracker, "serve", lambda uart, ms: served.append(uart))
    fast_tracker.run()
    assert served[0].settings[5] == 7
