"""Find the ESP32-C3 boards and run functions of src/ on them over USB."""

import subprocess
import sys
from pathlib import Path

from serial.tools import list_ports

SRC = Path(__file__).parent.parent / "src"
ESPRESSIF_USB_ID = 0x303A


def find_boards():
    """Return the ports of the connected boards. Exit if there are none."""
    ports = [p.device for p in list_ports.comports() if p.vid == ESPRESSIF_USB_ID]
    print("Boards connected:", ", ".join(ports) or "none")
    if not ports:
        sys.exit("Connect a board with a USB data cable")
    return ports


def mpremote(port, *args):
    return [sys.executable, "-m", "mpremote", "connect", port, *args]


def call(port, module):
    """Return the command that runs module.run() on a board."""
    return mpremote(port, "mount", str(SRC), "exec", f"import {module}; {module}.run()")


def run(port, module):
    subprocess.run(call(port, module), check=True)


def start(port, module):
    """Like run(), but do not wait for it to end."""
    return subprocess.Popen(
        call(port, module), stdout=subprocess.PIPE, text=True, errors="replace"
    )


def stop(port):
    # Closing mpremote does not stop a board, a soft reset does.
    subprocess.run(mpremote(port, "soft-reset"))
