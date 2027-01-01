import main


def test_main_installs_both_programs(monkeypatch):
    calls = []
    monkeypatch.setattr(main, "find_boards", lambda: ["COM6", "COM7"])
    monkeypatch.setattr(main, "install", lambda *args: calls.append(args))
    main.main()
    assert calls == [(["COM6", "COM7"], main.TRACKER_PORT, main.RECEIVER_PORT)]
