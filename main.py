"""Find the tracker. Run this on the computer, not on the boards: python main.py"""

from pc.boards import find_boards
from pc.programs import find

TRACKER_PORT = "COM6"
RECEIVER_PORT = "COM7"


def main():
    find(find_boards(), TRACKER_PORT, RECEIVER_PORT)


if __name__ == "__main__":
    main()
