"""What main.py can do with the boards."""

import sys

from pc import boards


def install(ports, tracker_port, receiver_port):
    """Save each program on its board, so it starts by itself when it gets power."""
    modules = {tracker_port: "tracker", receiver_port: "find"}
    for port in modules:
        if port not in ports:
            sys.exit(f"No board on {port}: check the ports at the top of main.py")
    for port, module in modules.items():
        print(f"Installing {module} on {port}")
        boards.install(port, module)
    print("Done. Both boards now start without the computer.")
