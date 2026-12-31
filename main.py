"""Run this on the computer, not on the boards: python main.py"""

import sys

from pc.boards import find_boards
from pc.programs import blink, check_lora, ping_pong

# "blink", "check-lora" (sends nothing to the LoRa) or
# "ping-pong" (only with an antenna on BOTH LoRa modules)
PROGRAM = "check-lora"

# Only "ping-pong" uses these. The others print the port of each board.
TRACKER_PORT = "COM10"
RECEIVER_PORT = "COM11"


def main():
    boards = find_boards()
    if PROGRAM == "blink":
        blink(boards)
    elif PROGRAM == "check-lora":
        check_lora(boards)
    elif PROGRAM == "ping-pong":
        ping_pong(boards, TRACKER_PORT, RECEIVER_PORT)
    else:
        sys.exit(f"Unknown PROGRAM: {PROGRAM}")


if __name__ == "__main__":
    main()
