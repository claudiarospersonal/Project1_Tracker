"""Run this on the computer, not on the boards: python main.py"""

from pc.boards import find_boards
from pc.menu import choose
from pc.programs import blink, check_lora, fast_rssi, measure_rssi, ping_pong
from pc.reference import reference_rssi

# Only "ping-pong", "rssi" and "fast-rssi" use these. "blink" prints the port of each board.
TRACKER_PORT = "COM6"
RECEIVER_PORT = "COM7"

# Name: (description, function to run)
PROGRAMS = {
    "blink": ("Blink the LED of each board", lambda: blink(find_boards())),
    "check-lora": (
        "Check the LoRa wires, sends nothing to the LoRa",
        lambda: check_lora(find_boards()),
    ),
    "ping-pong": (
        "Time 10 PINGs, needs BOTH antennas",
        lambda: ping_pong(find_boards(), TRACKER_PORT, RECEIVER_PORT),
    ),
    "rssi": (
        "Signal strength of 10 PINGs, needs BOTH antennas",
        lambda: measure_rssi(find_boards(), TRACKER_PORT, RECEIVER_PORT),
    ),
    "fast-rssi": (
        "Mean signal strength over 10 s, needs BOTH antennas",
        lambda: fast_rssi(find_boards(), TRACKER_PORT, RECEIVER_PORT),
    ),
    "reference-rssi": ("Reference RSSI values: report or chart, needs no boards", reference_rssi),
}


def main():
    name = choose({name: description for name, (description, _) in PROGRAMS.items()})
    if name is None:
        return
    print("Program:", name)
    PROGRAMS[name][1]()


if __name__ == "__main__":
    main()
