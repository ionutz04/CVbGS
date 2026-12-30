# Container selector

Firmware of the proof of concept, for an Arduino Uno and two MG995 servo motors. It drives the plate to the four compartments one after the other, without end. It does not take commands yet.

| Pin | Motor |
|---|---|
| 9 | servo 1, turns the plate |
| 10 | servo 2, tilts the plate |

Supply the motors from their own 5 to 6 V source (at least 3 A), not from the 5 V pin of the board, and connect both grounds.

| Compartment | Servo 1 | Servo 2 |
|---|---|---|
| 1 | 15° | 170° |
| 2 | 15° | 10° |
| 3 | 105° | 170° |
| 4 | 105° | 10° |

The plate is level at 90° of servo 2. It goes back to level before it turns.

## Programs

Needs [PlatformIO](https://platformio.org). The serial monitor runs at 9600 baud.

| Command | What it does |
|---|---|
| `pio run -t upload` | the cycle through all four compartments |
| `pio run -e calibration -t upload` | servo 2 goes to the angle typed in the serial monitor: finds the level |
| `pio run -e turn_sweep -t upload` | servo 1 goes from 0° to 180° and back in steps of 15°, with the plate tilted. Take the separators out first |

After taking a servo horn off, check the angles again and change them at the top of `src/main.cpp`.
