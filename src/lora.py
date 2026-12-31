"""Driver for the UART LoRa module (kit ERF-0032).

Commands come from the DRF1278DM data sheet, not confirmed on this module.
The module transmits whatever it does not recognise as a command, so it needs
an antenna even to read its settings.
"""

import time

from machine import UART

READ, WRITE, RSSI = 2, 1, 6
FREQUENCY = (434400000 * 256 // 15625 + 1).to_bytes(3, "big")  # 434.4 MHz in steps of 15625/256 Hz
POWER = 1  # 4 dBm, the lowest level in the data sheet table (3 is 10 dBm, 7 is 20 dBm)


def build_command(kind, data):
    frame = b"\xaf\xaf\x00\x00\xaf\x80" + bytes([kind, len(data)]) + data
    return frame + bytes([sum(frame) & 0xFF]) + b"\r\n"


def parse_reply(raw, kind):
    """Return the data in a reply, or None if there is no valid reply in raw."""
    start = raw.find(b"\xaf\xaf\x00\x00\xaf\x00" + bytes([kind]))
    if start < 0 or len(raw) < start + 8:
        return None
    reply = raw[start:]
    end = 8 + reply[7]
    if reply[end + 1 : end + 3] != b"\r\n":
        return None
    # The data sheet prints reply checksums 0x80 too high, so ignore that bit.
    if (sum(reply[:end]) - reply[end]) & 0x7F:
        return None
    return reply[8:end]


def command(uart, kind, data):
    """Send a command and return the data in the reply, or None."""
    uart.read()  # drop old input
    uart.write(build_command(kind, data))
    time.sleep(1)
    raw = uart.read() or b""
    reply = parse_reply(raw, kind)
    if reply is None:
        print("Unexpected reply:", raw)
    return reply


def read_settings(uart):
    # The size of the settings depends on the firmware: 2.7, 2.0 or older.
    for size in (14, 13, 12):
        data = command(uart, READ, bytes(size))
        if data and len(data) == size:
            khz = (int.from_bytes(data[2:5], "big") * 15625 + 128000) // 256000
            print(f"LoRa: {khz} kHz, SF{data[5]}, power code {data[11]}, baud code {data[0]}")
            return data
    raise RuntimeError("The LoRa did not return its settings")


def read_rssi(uart):
    """Return the dBm of the last message received, or None.

    The command comes from the RF1276 guide and a YL-800T library.
    """
    while uart.any():
        uart.read(uart.any())  # drop old input
    uart.write(build_command(RSSI, bytes(2)))
    raw = b""
    data = None
    for _ in range(100):  # wait up to 1 s, but stop as soon as the reply is complete
        time.sleep_ms(10)
        # A plain read() would wait for the long timeout that the receiver sets.
        raw += uart.read(uart.any()) or b""
        data = parse_reply(raw, RSSI)
        if data:
            break
    if not data:
        print("Unexpected RSSI reply:", raw)
        return None
    return data[0] - 164


def wanted_settings(old, spreading_factor=12):
    """Change only the radio settings and the power."""
    radio = FREQUENCY + bytes([spreading_factor, 0, 7])  # transparent mode, 125 kHz
    return old[:2] + radio + old[8:11] + bytes([POWER]) + old[12:]


def connect(spreading_factor=12):
    """Return a UART to a LoRa confirmed at 434.4 MHz and 4 dBm."""
    uart = UART(1, 9600, tx=4, rx=3, timeout=100, timeout_char=100)
    old = read_settings(uart)
    new = wanted_settings(old, spreading_factor)
    if old != new:
        command(uart, WRITE, new)
        if read_settings(uart) != new:
            raise RuntimeError("Settings not applied: it may still be at 20 dBm")
    return uart
