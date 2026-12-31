"""What main.py can do with the boards."""

import sys

from pc import boards


def wait_until_listening(tracker):
    for line in tracker.stdout:
        print("tracker:", line, end="")
        if "listening" in line:
            return
    sys.exit("The tracker did not start")


def find(ports, tracker_port, receiver_port):
    """Run the receiver while the tracker answers its PINGs, until Ctrl+C."""
    for port in (tracker_port, receiver_port):
        if port not in ports:
            sys.exit(f"No board on {port}: check the ports at the top of main.py")
    print("Press Ctrl+C to stop")
    tracker = boards.start(tracker_port, "tracker")
    try:
        wait_until_listening(tracker)
        boards.run(receiver_port, "find")
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        tracker.kill()
        for line in tracker.stdout:
            print("tracker:", line, end="")
        tracker.wait()
        boards.stop(tracker_port)
        boards.stop(receiver_port)
