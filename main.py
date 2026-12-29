"""Run this on the computer, not on the boards: python main.py"""

import sys

from pc.boards import find_boards
from pc.programs import blink, ping_pong

PROGRAM = "blink"  # "blink" or "ping-pong" (only with an antenna on BOTH LoRa modules)

# Only "ping-pong" uses these. "blink" prints the port of each board.
TRACKER_PORT = "COM10"
RECEIVER_PORT = "COM11"


def main():
    boards = find_boards()
    if PROGRAM == "blink":
        blink(boards)
    elif PROGRAM == "ping-pong":
        ping_pong(boards, TRACKER_PORT, RECEIVER_PORT)
    else:
        sys.exit(f"Unknown PROGRAM: {PROGRAM}")


if __name__ == "__main__":
    main()
