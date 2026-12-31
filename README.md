# Project1_Tracker

Two ESP32-C3 SuperMini boards with 433 MHz LoRa modules. The receiver sends
`PING` and the tracker answers `PONG`. The code is MicroPython.

**Before you run anything, install the packages in `requirements.txt`**
([step 1](#1-install-the-tools)). Without them the programs and the tests fail
with `No module named ...`.

## What you need

- 2 ESP32-C3 SuperMini boards
- 2 ERF-0032 LoRa modules (433 MHz, UART), wired to the boards
- 2 antennas for 433 MHz, one on each LoRa module
- **2 USB data cables**, one for each board. The board end is USB-C. The other
  end, USB-A or USB-C, depends on the ports of your computer. With a charge-only
  cable the computer does not detect the board
- A Windows computer with Python and two free USB ports

| USB-C to USB-C | USB-A to USB-C |
|---|---|
| ![USB-C to USB-C cable](docs/images/cable_usb_c_to_usb_c.jpg) | ![USB-A to USB-C cable](docs/images/cable_usb_a_to_usb_c.jpg) |

Each ESP32-C3 and its LoRa module sit on a breadboard. The antenna is a thin
wire next to a wooden stick that keeps it straight. The tape holds the stick, not
the wire. We measured the [reference values](#5-signal-strength) with this setup.

| Large breadboard | Small breadboard |
|---|---|
| ![ESP32-C3, LoRa module and wire antenna on a large breadboard](docs/images/board_on_large_breadboard.jpg) | ![ESP32-C3, LoRa module and wire antenna on a small breadboard](docs/images/board_on_small_breadboard.jpg) |

## Files

| Path | Purpose |
|---|---|
| `main.py` | The only file you run. Lists the programs and the ports |
| `pc/menu.py` | The menu where you choose the program to run |
| `pc/boards.py` | Finds the boards and runs code on them over USB |
| `pc/programs.py` | The programs `main.py` calls: `blink`, `check_lora`, `ping_pong`, `measure_rssi` and `fast_rssi` |
| `pc/reference.py` | The second menu of `reference-rssi`: PDF report or chart |
| `pc/chart.py` | The reference RSSI values and the code that draws the chart |
| `docs/lora_link_test_report.pdf` | Test report with the reference values, conditions and raw data |
| `src/blink.py` | On the board: blinks the LED (does not use the LoRa) |
| `src/check.py` | On the board: checks the LoRa power and wiring, sends nothing |
| `src/lora.py` | On the board: everything that talks to the LoRa module |
| `src/tracker.py` | On the board: answers `PONG` |
| `src/receiver.py` | On the board: sends `PING` and prints the replies |
| `src/rssi.py` | On the board: sends `PING` and prints the signal strength of the replies |
| `src/fast_rssi.py`, `src/fast_tracker.py` | On the board: 2 `PING` per second for 10 s, and the mean signal strength |
| `tests/` | Unit tests, one file per module |

Status: the five programs that use the boards work on the real hardware. The modules identify
themselves as `YL_800T V3.8`. The command format comes from the data sheets of
similar modules (DRF1278DM, RF1276).

## What each test checks

This branch checks that every chip works before building the tracker. There are
two kinds of test.

**Hardware tests** run on the real boards, from the menu of `main.py`. Each one
depends on the previous one, so run them in this order:

| Program | What it checks | Good result |
|---|---|---|
| `blink` | The ESP32-C3 runs our code and answers over USB | The LED blinks |
| `check-lora` | The LoRa module has power and its TXD and RXD wires make contact | `OK` lines and the power-on message |
| `ping-pong` | Both LoRa modules accept their settings, send and receive | 10 of 10 `PONG`, about 2.6 s each |
| `rssi` | The module reports the strength of the signal it receives | 10 readings within 2 or 3 dB of each other |
| `fast-rssi` | The same at SF7, with 20 pings in about 10 s | 20 of 20 `PONG` and a steady mean |

**Unit tests** run on the computer with `python -m pytest`, without boards. They
check each function of the code against a simulated LoRa module. They find
mistakes in the code, but they cannot tell if a chip or a wire is broken.

## 1. Install the tools

Do this once on each computer, and again when `requirements.txt` changes. In
PowerShell, from the project folder:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

It installs:

| Package | Used for |
|---|---|
| `esptool` | Flashing MicroPython on the boards |
| `mpremote` | Running our code on the boards over USB |
| `matplotlib` | Drawing the chart of `reference-rssi` |
| `pytest` | Running the unit tests |

In a new terminal, activate `.venv` again before you run `python main.py`.

## 2. Flash MicroPython (once per board)

Do this with the LoRa 5 V wires removed. Download
[ESP32_GENERIC_C3-20260824-v1.29.0.bin](https://micropython.org/resources/firmware/ESP32_GENERIC_C3-20260824-v1.29.0.bin)
into this folder. Connect one board and find its port:

    python -m mpremote connect list

Replace `COM3` with that port. The first command erases the board:

    python -m esptool --port COM3 erase-flash
    python -m esptool --port COM3 write-flash 0 ESP32_GENERIC_C3-20260824-v1.29.0.bin

If the board is not detected, hold BOOT, press and release RESET, then release
BOOT. Press RESET when flashing ends.

## 3. Blink test (no antenna needed)

Run this command, move with the up and down arrows and press Enter to run a
program (Esc quits). The menu works on Windows only. For this test, choose `blink`:

    python main.py

It blinks the LED of every connected board and prints its port. With one board
connected at a time, you learn which port belongs to which board.

## 4. Ping-pong

**Both LoRa modules need an antenna before their 5 V wires are connected.** The
module may start at 20 dBm, and it transmits any command it does not recognise.
Keep the boards a couple of metres apart.

At the top of `main.py`, set the port of each board. Connect both boards to the
computer, run `python main.py` and choose `ping-pong`.

Each board first sets its LoRa to 434.4 MHz, SF12 and 4 dBm, then reads the
settings back. If they do not match, it stops before sending any message. The
receiver then sends 10 pings.

`main.py` stops both boards at the end. If you close it by force, unplug them.

## 5. Signal strength

Run `main.py` and choose `rssi`, with the same setup as the ping-pong.
It prints the RSSI of each `PONG` in dBm. Repeat it at several distances: the
number should fall as you move the boards apart.

RSSI is negative: -20 dBm is a strong signal and -50 dBm a weaker one. With
nothing around, the signal loses 6 dB each time the distance doubles:

    RSSI(d) = RSSI(d0) - 20 * log10(d / d0)

The expected values start from our own `fast-rssi` reading at 0.32 m. They hold
only for these antennas (17.3 cm wires) at power code 1:

| Distance | Expected in free space | Measured (mean of 20) | Lowest to highest |
|---|---|---|---|
| 0.32 m | reference | -23.1 dBm | -26 to -22 |
| 0.60 m | -28.6 dBm | -26.0 dBm | -28 to -25 |
| 0.90 m | -32.1 dBm | -34.8 dBm | -36 to -32 |
| 1.10 m | -33.8 dBm | -43.4 dBm | -44 to -42 |
| 1.30 m | -35.3 dBm | -44.7 dBm | -47 to -44 |
| 2 m | -39 dBm | not measured | |
| 5 m | -47 dBm | not measured | |

All 100 pings got an answer.

Choose `reference-rssi` to see these values. It needs no boards. A second menu
gives you two options:

- `report` opens the [test report](docs/lora_link_test_report.pdf) (PDF).
- `chart` plots this table in a window and saves it as `rssi_vs_distance.png`.

When you measure a new reference, change `REFERENCE` in `pc/chart.py` and
replace the PDF.

Floors, walls and furniture reflect the signal. The reflections add to the
direct signal or cancel it, so a reading can be up to about 6 dB above the table
or 20 dB or more below it. Reflections may explain the readings at 1.10 m
and 1.30 m, about 9.5 dB below the table, but we have not confirmed it. For this reason one reading does not give a distance in
metres.

More pings at one spot reduce the random noise, but not the effect of the
reflections, which stays the same while nothing moves. To reduce that too,
average readings from several spots about 10 cm apart, over at least 35 cm
(half a wavelength).

To measure, choose `fast-rssi`. It sends 2 pings per second for 10 s and prints
the mean, the lowest and the highest reading. It uses SF7 instead of SF12: a
message takes about 40 ms on air instead of 1 s, but the range is shorter. It
never sends faster, to stay under the 10 % duty cycle of the band. The next
`ping-pong` or `rssi` sets the modules back to SF12.

If all the readings are tens of dB below the table, check the antennas first.
Duct tape around their base cost us about 70 dB.

## 6. Check a new chip

Test one new board at a time, together with a board that is known to work.
Then, if something fails, the new board or its wiring is the first suspect.

1. Run `blink`, `check-lora` and `ping-pong`, in that order.
2. Place the antennas 32 cm apart, flat and parallel as in the photo below. Use
   the same antennas and the same place as the reference reading.
3. Run `fast-rssi` and compare the mean with the reference reading, -23.1 dBm.

If the mean is far below the reference, swap the antennas between the boards and
repeat. If the problem follows the antenna, the chip is fine.

![Two boards on breadboards with their antennas parallel, next to a tape measure](docs/images/boards_32_cm_apart.jpg)

*The two boards with the antennas about 32 cm apart.*

## If the LoRa does not answer

Run `main.py` and choose `check-lora`. It sends nothing to the LoRa. It
checks that the module has power, then waits for the text it prints when powered
on, such as `9600 N 8 1 YL_800T V3.8` (the last part is the firmware version).

## Tests

They need no boards or antennas:

    python -m pytest
