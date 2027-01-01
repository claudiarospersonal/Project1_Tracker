"""Find the ESP32-C3 boards and save the code of src/ on them over USB."""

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


def install_command(port, module):
    """Return the command that saves src/ on a board and makes it run a module at power-on."""
    files = [str(path) for path in sorted(SRC.glob("*.py"))]
    startup = f"import autostart, {module}; autostart.run({module})"
    save = f"with open('main.py', 'w') as file: file.write('{startup}')"
    return mpremote(port, "cp", *files, ":", "+", "exec", save, "+", "reset")


def install(port, module):
    subprocess.run(install_command(port, module), check=True)
