import pytest

import lora

READ_REPLY = bytes.fromhex("afaf0000af000202000011 0d0a")


def test_build_command_matches_the_data_sheet():
    expected = bytes.fromhex("afaf0000af8002020000910d0a")
    assert lora.build_command(lora.READ, bytes(2)) == expected


def test_parse_reply_skips_noise():
    assert lora.parse_reply(b"noise" + READ_REPLY, lora.READ) == bytes(2)


def test_parse_reply_accepts_the_checksum_printed_in_the_data_sheet():
    raw = READ_REPLY.replace(b"\x11", b"\x91")
    assert lora.parse_reply(raw, lora.READ) == bytes(2)


@pytest.mark.parametrize(
    "raw",
    [b"", READ_REPLY[:7], READ_REPLY[:-1], READ_REPLY.replace(b"\x11", b"\x12")],
)
def test_parse_reply_rejects_bad_replies(raw):
    assert lora.parse_reply(raw, lora.READ) is None


def test_parse_reply_rejects_another_kind():
    assert lora.parse_reply(READ_REPLY, lora.WRITE) is None


@pytest.mark.parametrize("size", [12, 13, 14])
def test_read_settings_works_with_every_firmware(make_lora, size):
    uart = make_lora(size=size)
    assert lora.read_settings(uart) == uart.settings


def test_read_rssi_returns_dbm_without_transmitting(make_lora):
    uart = make_lora()
    uart.incoming = b"old input"
    assert lora.read_rssi(uart) == -64
    assert uart.on_air == []


def test_rssi_command_matches_the_guide():
    expected = bytes.fromhex("afaf0000af8006020000950d0a")
    assert lora.build_command(lora.RSSI, bytes(2)) == expected


def test_read_rssi_returns_none_if_the_module_is_silent(make_lora, monkeypatch):
    uart = make_lora()
    monkeypatch.setattr(uart, "write", lambda data: None)
    assert lora.read_rssi(uart) is None


def test_wanted_settings_changes_only_radio_and_power():
    old = bytes(range(100, 114))
    new = lora.wanted_settings(old)
    assert new[2:5] == b"\x6c\x99\x9a"  # 434.4 MHz
    assert new[5:8] == bytes([12, 0, 7])  # SF12, transparent, 125 kHz
    assert new[11] == 1  # 4 dBm
    assert new[:2] + new[8:11] + new[12:] == old[:2] + old[8:11] + old[12:]


def test_connect_configures_without_transmitting():
    uart = lora.connect()
    assert uart.settings == lora.wanted_settings(uart.settings)
    assert uart.on_air == []


def test_connect_changes_the_spreading_factor():
    assert lora.connect(spreading_factor=7).settings[5] == 7


def test_connect_refuses_if_the_power_is_not_confirmed(make_lora, monkeypatch):
    monkeypatch.setattr(lora, "UART", lambda *a, **k: make_lora(obeys=False))
    with pytest.raises(RuntimeError, match="20 dBm"):
        lora.connect()


def test_read_settings_fails_if_the_module_is_silent(make_lora, monkeypatch):
    uart = make_lora()
    monkeypatch.setattr(uart, "write", lambda data: None)
    with pytest.raises(RuntimeError):
        lora.read_settings(uart)
