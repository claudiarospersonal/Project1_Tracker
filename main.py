"""Install the programs on the boards. Run this on the computer: python main.py"""

from pc.boards import find_boards
from pc.programs import install

TRACKER_PORT = "COM6"
RECEIVER_PORT = "COM7"


def main():
    install(find_boards(), TRACKER_PORT, RECEIVER_PORT)


if __name__ == "__main__":
    main()
