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
    run_with_tracker(ports, tracker_port, receiver_port, "receiver")


def measure_rssi(ports, tracker_port, receiver_port):
    run_with_tracker(ports, tracker_port, receiver_port, "rssi")


def fast_rssi(ports, tracker_port, receiver_port):
    run_with_tracker(ports, tracker_port, receiver_port, "fast_rssi", "fast_tracker")


def run_with_tracker(ports, tracker_port, receiver_port, module, tracker_module="tracker"):
    """Run a module on the receiver while the tracker answers its PINGs."""
    for port in (tracker_port, receiver_port):
        if port not in ports:
            sys.exit(f"No board on {port}: check the ports at the top of main.py")
    tracker = boards.start(tracker_port, tracker_module)
    try:
        wait_until_listening(tracker)
        boards.run(receiver_port, module)
    finally:
        tracker.kill()
        for line in tracker.stdout:
            print("tracker:", line, end="")
        tracker.wait()
        boards.stop(tracker_port)
        boards.stop(receiver_port)
