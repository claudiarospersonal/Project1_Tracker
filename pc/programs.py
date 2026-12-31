"""What main.py can do with the boards."""

import sys

from pc import boards


def blink(ports):
    for port in ports:
        print("Blinking the board on", port)
        boards.run(port, "blink")


def check_lora(ports):
    for port in ports:
        print("Checking the LoRa of the board on", port)
        boards.run(port, "check")


def wait_until_listening(tracker):
    for line in tracker.stdout:
        print("tracker:", line, end="")
        if "listening" in line:
            return
    sys.exit("The tracker did not start")


def ping_pong(ports, tracker_port, receiver_port):
    for port in (tracker_port, receiver_port):
        if port not in ports:
            sys.exit(f"No board on {port}: check the ports at the top of main.py")
    tracker = boards.start(tracker_port, "tracker")
    try:
        wait_until_listening(tracker)
        boards.run(receiver_port, "receiver")
    finally:
        tracker.kill()
        for line in tracker.stdout:
            print("tracker:", line, end="")
        tracker.wait()
        boards.stop(tracker_port)
        boards.stop(receiver_port)
