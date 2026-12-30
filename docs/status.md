# Status and handoff

Last updated 2026-12-30. Start here if you are picking this project up.

## Where it stands

| Item | State |
|---|---|
| Schematic | Draft 2, 149 parts, 82 nets, KiCad rule check clean |
| PCB | Draft 2, 100 x 100 mm, 2 layers. KiCad: 0 errors, 0 unconnected |
| EasyEDA Pro version | `hardware/easyeda/alarm-easyeda.zip`, imports. With the JLCPCB 2-layer rules, one netlist (label) error was left |
| JLCPCB quote | **86.11 dollars**, all 47 part kinds matched. See [cost.md](cost.md) |
| Alarm firmware | **Does not exist.** Only a breadboard radio test and a sensor decoder |
| Built, measured, heat checked | **No** |

**Do not order yet.** The blockers are below.

## Fix before ordering

1. **Q205, battery protection.** If the battery is connected backwards while the charger runs, a simulation puts about 127 A through Q205 for about 80 microseconds. It is rated for 27 A in short pulses. A shorted battery gives about 78 A. An independent audit found the same problem.
   - A bigger transistor alone does **not** lower the current.
   - Best option so far: a 40 V transistor in a larger package, R214 and R215 at 22k, and C205 cut from 470 to 47 uF. Over 27 A for about 20 microseconds, with a small fraction of the heat.
   - Still to check: the new part's own pulse limits, whether the charger is stable with a smaller C205, and the extra standby drain from 22k resistors.
   - Run it yourself: `python3 hardware/sim/battery_fault.py`
2. **D101, adapter surge protection.** Almost no margin with a 24 V adapter. Plan: P6KE24A in the same footprint, and a **19 to 20 V, 1.5 A** adapter. Do not buy a 24 V one.
3. **Part rotation.** JLCPCB's preview showed 22 parts turned wrong. `hardware/fab/jlcpcb-placement.csv` has the correction, but nobody has looked at it in the preview yet. Check pin 1 on every chip, diode and capacitor, and LEDs D202 and D340.
4. **Heat.** Not checked for the charger, the converters or the amplifier.
5. **Fit.** Print the board at 1:1 and lay the ESP32, the radio and the connectors on it.

After any circuit change the order files, the EasyEDA zip and the quote are all out of date.

## Known, smaller problems

- With the ESP32 board unplugged, the charger does not charge. The note on sheet 2 and audit 2 say otherwise and are wrong.
- These sensors have no encryption, so a signal can be faked or jammed. That is a limit of the sensors, not of this board.
- JLCPCB guesses wrong parts if it only gets EasyEDA's export. Upload both files from `hardware/fab/`.
- Silkscreen labels overlap in places.
- The repo has no licence.

## What the next audit should cover

1. **Every power path, simulated:** adapter plugged in and pulled, battery in, out, backwards, shorted and flat, siren wire shorted, and the switch from wall power to battery under full load.
2. **Both converters and the charger** against their datasheets, including stability and heat.
3. **Every pin** of the ESP32 board, radio, amplifier and charger against the datasheets, and ESP32 pins that matter at power-up.
4. **The layout itself,** not just the rule check: high-current loops, copper width, ground path, amplifier heat pad, radio distance from the coils.
5. **The order files:** part number, value, footprint, rotation and stock for all 47 kinds.
6. **Firmware plan:** sensor supervision, tamper, battery test, what happens after a crash or a power cut.

A simulation is only as good as its models. It cannot replace the first power-up on a current-limited supply.

## Room for new features

The credit is 130 dollars and the quote is 86.11, so about **43 dollars** is left. Keep about 10 of that for the fixes above and price changes. Each part kind JLCPCB does not keep loaded adds about 3 dollars on top of its price.

Decide features **after** the audit, and before the layout is redone, so it is only redone once.

## Rules that do not change

- Sealed lead-acid battery only, never lithium. No mains voltage on the board.
- It must work without internet.
- Not a certified alarm. Not for smoke, fire or carbon monoxide.
- New battery and new parts. Do not design around old backup units.
- This repo is public. No address, names, sensor IDs, Wi-Fi details, codes, keys, order numbers or photos.
- No order is placed until the owner says so.

## Facts about the parts on hand

- 30-pin ESP32 "DevKit V1" board and a CC1101 module with a screw-on antenna, both in sockets.
- The antenna goes out through the hole in the right wall. Power comes in from the left.
- Wi-Fi was tested inside the closed box and stayed connected.
- **Not confirmed:** the ESP32's corner pins. With the antenna up they should read EN top left, D23 top right, VIN bottom left, 3V3 bottom right.

## Where things are

| Where | What |
|---|---|
| `hardware/alarm.kicad_pro` | The KiCad 9 project |
| `hardware/fab/` | Parts list and the two JLCPCB upload files |
| `hardware/sim/` | Battery fault simulation |
| `hardware/tools/` | Scripts that make the schematic, board and order files |
| `docs/audits/` | Past audits |
