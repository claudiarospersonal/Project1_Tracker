# Project1_Tracker

Two ESP32-C3 SuperMini boards with 433 MHz LoRa modules. The receiver sends
`PING` and the tracker answers `PONG`. The code is MicroPython.

| Path | Purpose |
|---|---|
| `main.py` | The only file you run. Chooses the program and the ports |
| `pc/boards.py` | Finds the boards and runs code on them over USB |
| `pc/programs.py` | The programs `main.py` calls: `blink`, `check_lora` and `ping_pong` |
| `src/blink.py` | On the board: blinks the LED (does not use the LoRa) |
| `src/check.py` | On the board: checks the LoRa power and wiring, sends nothing |
| `src/lora.py` | On the board: everything that talks to the LoRa module |
| `src/tracker.py` | On the board: answers `PONG` |
| `src/receiver.py` | On the board: sends `PING` and prints the replies |
| `tests/` | Unit tests, one file per module |

Status: tested against a simulated module only. The command format comes from
the data sheets of similar modules (DRF1278DM, RF1276).

## 1. Install the tools

    python -m pip install -r requirements.txt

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

Set `PROGRAM = "blink"` at the top of `main.py` and run:

    python main.py

It blinks the LED of every connected board and prints its port. With one board
connected at a time, you learn which port belongs to which board.

## 4. Ping-pong

**Both LoRa modules need an antenna before their 5 V wires are connected.** The
module may start at 20 dBm, and it transmits any command it does not recognise.
Keep the boards a couple of metres apart.

At the top of `main.py`, set `PROGRAM = "ping-pong"` and the port of each board.
Connect both boards to the computer and run:

    python main.py

Each board first sets its LoRa to 434.4 MHz, SF12 and 4 dBm, then reads the
settings back. If they do not match, it stops before sending any message. The
receiver then sends 10 pings.

`main.py` stops both boards at the end. If you close it by force, unplug them.

## If the LoRa does not answer

Set `PROGRAM = "check-lora"` and run `main.py`. It sends nothing to the LoRa. It
checks that the module has power, then waits for the text it prints when powered
on, such as `9600 N 8 1 DRF1278X V2.7` (the last part is the firmware version).

## Tests

They need no boards:

    python -m pytest
