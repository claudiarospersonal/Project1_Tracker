# Project1_Tracker

Find a lost object by radio, without GPS. You put the tracker on the object and carry
the receiver. As you get closer, the receiver beeps faster and your phone shows a live
sonar.

![The eight sonar designs on a phone screen](docs/images/sonar_designs.png)

*The eight designs you can choose on the phone, captured with a simulated signal of -48 dBm.*

Each device is an ESP32-C3 SuperMini with a 433 MHz LoRa module. The boards run
MicroPython and the sonar is a web page, so there is no app to install. A computer
installs the programs once. After that, each device only needs USB power.

**Contents:** [How it works](#how-it-works) · [The sonar](#the-sonar) ·
[Use it](#use-it) · [Build it](#build-it) · [If something fails](#if-something-fails) ·
[Limits](#limits) · [Code](#code)

## How it works

```mermaid
flowchart LR
    R[Receiver<br>ESP32-C3 + LoRa] -- "PING, twice per second" --> T[Tracker<br>ESP32-C3 + LoRa]
    T -- PONG --> R
    R --> B[Buzzer]
    K[Button] --> R
    R -- "Wi-Fi: page and signal" --> P[Phone<br>browser]
```

1. The receiver sends `PING` twice per second over LoRa.
2. The tracker answers `PONG`.
3. The receiver reads the strength of that answer (RSSI, in dBm) and takes the mean of
   the last 4 readings, about 2 s.
4. That mean sets the time between beeps. The phone asks the receiver for it twice per
   second and draws it.

An RSSI closer to zero means a stronger signal: -30 dBm is near and -90 dBm is far.

| Mean RSSI | Time between beeps |
|---|---|
| -25 dBm or more | 0.1 s |
| -60 dBm | 0.8 s |
| -95 dBm or less | 1.5 s |
| No answer to the last 4 pings | Silence |

We measured -23 dBm at 0.32 m and -45 dBm at 1.30 m. The
[link test report](docs/lora_link_test_report.pdf) has the measurements. The limit of
-95 dBm is an estimate.

## The sonar

The receiver creates its own Wi-Fi network, called `Tracker`, and serves the page from
its memory. It works without internet or a router.

You choose the design with the buttons at the bottom, and the browser remembers it:

| Design | As you get closer |
|---|---|
| Rings | The bright ring closes around you |
| Submarine | The ring closes and the sweep lights it up. The sweep is decoration |
| Thermometer | The mercury rises from blue to red. It changes from COLD to HOT at -60 dBm |
| Needle | The needle moves from Far to Near |
| Parking | The arcs light up from green to red, like a car parking sensor |
| Eclipse | The moon covers the sun |
| Fighter | The diamond closes, and shows LOCKED above -32 dBm |
| Landing | The plane comes down, and shows LANDED above -32 dBm |

![A plane high in the sky, then lower with its wheels out, then on the runway](docs/images/sonar_landing.png)

*Landing with a simulated signal of -82, -60 and -26 dBm.*

Below the drawing, the page compares the signal with the one from 3 s before:

| Message | Meaning |
|---|---|
| Getting closer | The signal grew 3 dB or more |
| Moving away | The signal fell 3 dB or more |
| No clear change | The change is too small to tell it from noise |
| No signal | The tracker did not answer the last 4 pings |
| Search is off | Click the button on the receiver |
| Receiver not found | The phone lost the `Tracker` Wi-Fi |

## Use it

1. **Check that both LoRa modules have their antenna.** Without it, the radio can break.
2. Power each board from any USB source, such as a power bank. Some power banks switch
   off when a device uses little current.
3. Wait about 10 s, until the LED of each board flashes once per second.
4. On the phone, join the Wi-Fi `Tracker`. It has no password. If the sonar does not open
   by itself, go to `http://192.168.4.1` in the browser.
5. Click the button on the receiver. It beeps and the search starts.
6. Walk around. Follow the faster beeps, or "Getting closer" on the phone.

The button does three things. Leave less than 0.4 s between the clicks of a group:

| Clicks | Action |
|---|---|
| 1 | Start the search |
| 2 | Stop the search |
| 3 | Turn the sound off and keep searching. Three more turn it on again |

Each new search starts with sound. You can also search without the phone, with the beeps
alone.

## Build it

### What you need

- 2 ESP32-C3 SuperMini boards
- 2 ERF-0032 LoRa modules (433 MHz, UART), wired to the boards
- 2 antennas for 433 MHz, one on each LoRa module
- 1 push button, 1 passive buzzer, 1 BC337 transistor, 1 diode (1N4148 or 1N4007) and 2 resistors
  (100 ohm and 1 kohm), for the receiver
- **2 USB data cables**, one for each board. The board end is USB-C. With a
  charge-only cable the computer does not detect the board
- An iPhone or any phone with Wi-Fi and a browser, to see the sonar
- A Windows computer with Python and two free USB ports

| Large breadboard | Small breadboard |
|---|---|
| ![ESP32-C3, LoRa module and wire antenna on a large breadboard](docs/images/board_on_large_breadboard.jpg) | ![ESP32-C3, LoRa module and wire antenna on a small breadboard](docs/images/board_on_small_breadboard.jpg) |

*Both boards before adding the buzzer and the button. The tape holds the stick, not the antenna
wire: tape around the base of the antennas cost us about 70 dB.*

### Wire the LoRa modules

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

### Wire the buzzer to the receiver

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

### Wire the button to the receiver

Place the button across the channel in the middle of the breadboard, with two legs on
each side. Connect one leg to pin 0 and the leg diagonal to it to the G pin. It needs
no resistor, because the board has one inside.

With all the legs on the same side of the channel, the two wires are always joined
and the button does nothing.

### Install the tools and MicroPython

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

### Put the programs on the boards

Do this once, and again after any change in `src/`:

1. Set the port of each board at the top of `main.py`.
2. Connect both boards, with their antennas.
3. Activate `.venv` and run:

       python main.py

From then on, each board starts its program when it gets power.

### Change the settings

| To change | Edit |
|---|---|
| Ports of the boards | `TRACKER_PORT` and `RECEIVER_PORT` in `main.py` |
| Tone and volume of the beep | `TONE_HZ` and `VOLUME` in `src/beeper.py` |
| Signal limits | `NEAR_DBM` and `FAR_DBM` in `src/find.py` **and** in `src/page.html` |
| Name of the Wi-Fi | `SSID` in `src/web.py` |

Run `python main.py` again after any change in `src/`.

## If something fails

| Problem | Try this |
|---|---|
| The LED does not flash | The LoRa did not answer, and the board starts again. Check its wires |
| The phone does not show the Wi-Fi | Unplug the receiver, plug it in again and wait 10 s |
| The page does not load | Open `http://192.168.4.1`. Turn mobile data off and try again |
| "No signal" next to the tracker | Check the power and the antenna of the tracker |
| The button does nothing | Place it across the middle channel of the breadboard |

To read the messages of the receiver, run `python -m mpremote connect COM7` with its
port. Press Ctrl+] to leave.

The `hardware-tests` branch checks the LED, the wires, the radio link and the signal
strength one by one.

## Limits

- **It does not know the direction.** The radio measures only how strong the signal is.
  To find the direction, walk and watch if the signal grows.
- **It does not give metres.** Walls, furniture and your body change the signal.
- **It reacts with a delay** of about 2 s, because of the mean.
- **The Wi-Fi is open.** Anyone nearby can join it and see the sonar.
- **The phone has no internet** through this Wi-Fi.

## Code

`main.py` is the only file you run on the computer. It copies the code of `src/` to the boards:

| Path | Purpose |
|---|---|
| `src/find.py` | On the receiver: sends `PING`, reads the RSSI and sets the beeps |
| `src/web.py` | On the receiver: creates the Wi-Fi and serves the sonar |
| `src/page.html` | The sonar: the eight designs and their selector |
| `src/beeper.py` | On the receiver: repeats the beep while the radio works |
| `src/button.py` | On the receiver: counts the clicks |
| `src/tracker.py` | On the tracker: answers `PONG` |
| `src/led.py` | On both boards: flashes the LED |
| `src/lora.py` | On both boards: everything that talks to the LoRa module |
| `src/autostart.py` | On both boards: runs the program at power-on and restarts it after an error |
| `pc/programs.py` | On the computer: chooses the program for each board |
| `pc/boards.py` | On the computer: finds the boards and copies the code over USB |
| `tests/` | Unit tests |

Two details of `src/web.py`:

- **The phone can open the page by itself** because the receiver also answers the DNS questions of the
  phone. Each name leads to the receiver, so the phone treats the network like the Wi-Fi
  of a hotel and opens its page.
- **The web server runs in its own thread.** The search keeps its rhythm of two pings per
  second while the phone loads the page.

### Tests

They run on the computer against a simulated board, without hardware:

    python -m pytest
