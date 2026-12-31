# Project1_Tracker

Find a lost object by radio, without GPS. The tracker goes on the object and you
carry the receiver, which beeps faster as you get closer.

Each device is an ESP32-C3 SuperMini with a 433 MHz LoRa module. The code is
MicroPython. For now, both devices run from a computer over USB.

## How it works

1. The receiver sends `PING` twice per second.
2. The tracker answers `PONG`.
3. The receiver reads the strength of that answer (RSSI) and takes the mean of the
   last 4 readings, about 2 s.
4. The stronger the signal, the shorter the time between beeps.

| Mean RSSI | Time between beeps |
|---|---|
| -25 dBm or more | 0.1 s |
| -60 dBm | 0.8 s |
| -95 dBm or less | 1.5 s |
| No answer to the last 4 pings | Silence |

We measured -23 dBm at 0.32 m and -45 dBm at 1.30 m. The other limits are
estimates. Walls and furniture reflect the signal, so the beeps tell you if you
are getting closer, not the distance in metres. The
[link test report](docs/lora_link_test_report.pdf) has the measurements.

A button on the receiver controls the search: one click starts it and a double
click stops it. The LED of each board flashes once per second while its program runs.

## What you need

- 2 ESP32-C3 SuperMini boards
- 2 ERF-0032 LoRa modules (433 MHz, UART), wired to the boards
- 2 antennas for 433 MHz, one on each LoRa module
- 1 push button, 1 passive buzzer, 1 BC337 transistor, 1 diode (1N4148 or 1N4007) and 2 resistors
  (100 ohm and 1 kohm), for the receiver
- **2 USB data cables**, one for each board. The board end is USB-C. With a
  charge-only cable the computer does not detect the board
- A Windows computer with Python and two free USB ports

| Large breadboard | Small breadboard |
|---|---|
| ![ESP32-C3, LoRa module and wire antenna on a large breadboard](docs/images/board_on_large_breadboard.jpg) | ![ESP32-C3, LoRa module and wire antenna on a small breadboard](docs/images/board_on_small_breadboard.jpg) |

*Both boards before adding the buzzer. The tape holds the stick, not the antenna
wire: tape around the base of the antennas cost us about 70 dB.*

## Wire the LoRa modules

The same on both boards:

| LoRa | ESP32-C3 |
|---|---|
| RXD | Pin 4 |
| TXD | Pin 3 |
| VCC | 5V |
| GND | G |
| EN | G (low turns the module on) |

**Put the antenna on each LoRa module before it gets power**, and never connect
5 V to its RXD, TXD or EN pins.

## Wire the buzzer to the receiver

The buzzer asks for more current than a pin can give, so the pin switches a
transistor instead. Unplug the USB cable first.

| From | Through | To |
|---|---|---|
| 5V pin | 100 ohm resistor | Buzzer + |
| Buzzer - | | BC337 collector |
| Pin 1 | 1 kohm resistor | BC337 base |
| G pin | | BC337 emitter |
| Buzzer + | Diode, stripe on this side | Buzzer - |

With the flat face of the BC337 towards you and its legs down, the legs are
collector, base and emitter from left to right.

## Wire the button to the receiver

Place the button across the channel in the middle of the breadboard, with two legs on
each side. Connect one leg to pin 0 and the leg diagonal to it to the G pin. It needs
no resistor, because the board has one inside.

With all the legs on the same side of the channel, the two wires are always joined
and the button does nothing.

## Install

In PowerShell, from the project folder:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

Each board needs MicroPython once. With the LoRa 5 V wire removed, download
[ESP32_GENERIC_C3-20260824-v1.29.0.bin](https://micropython.org/resources/firmware/ESP32_GENERIC_C3-20260824-v1.29.0.bin)
into this folder, connect one board and find its port:

    python -m mpremote connect list

Replace `COM3` with that port. The first command erases the board:

    python -m esptool --port COM3 erase-flash
    python -m esptool --port COM3 write-flash 0 ESP32_GENERIC_C3-20260824-v1.29.0.bin

If the board is not detected, hold BOOT, press and release RESET, then release
BOOT. Press RESET when flashing ends.

## Run

1. Set the port of each board at the top of `main.py`.
2. Connect both boards, with their antennas.
3. Activate `.venv` and run:

       python main.py

Both boards set their LoRa to 434.4 MHz, SF7 and 4 dBm, and stop if the module does
not confirm it. When the terminal prints
`Click the button to start`, click once. Click twice in less than 0.4 s to stop. The
beeps end within about half a second. Press Ctrl+C to finish the program.

You can change the tone and the volume with `TONE_HZ` and `VOLUME` in
`src/beeper.py`, and the limits of the table at the top of `src/find.py`.

**If something fails**, use the `hardware-tests` branch. It checks the LED, the
wires, the radio link and the signal strength one by one.

## Files

| Path | Purpose |
|---|---|
| `main.py` | The only file you run. Sets the ports and starts the search |
| `pc/programs.py` | Starts both boards and stops them at the end |
| `pc/boards.py` | Finds the boards and runs code on them over USB |
| `src/find.py` | On the receiver: sends `PING` and turns the RSSI into beeps |
| `src/tracker.py` | On the tracker: answers `PONG` |
| `src/beeper.py` | On the receiver: repeats the beep while the radio works |
| `src/button.py` | On the receiver: reads the clicks |
| `src/led.py` | On both boards: flashes the LED |
| `src/lora.py` | On both boards: everything that talks to the LoRa module |
| `tests/` | Unit tests, one file per module |

## Tests

They run on the computer against a simulated board, without hardware:

    python -m pytest
