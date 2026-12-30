# Audit 2: schematic, draft 2

2026-12-30. This is a self-check made while drawing, **not an independent review**. Someone else should still go through it before layout.

## Results

| Check | Result |
|---|---|
| ERC, all severities | 0 violations |
| Exported netlist against a separately written list of 82 intended nets | All match |
| Every footprint exists and has a pad for each used pin | 149 parts, all pass |
| Every bought part has an LCSC number and was in stock at JLCPCB | 137 parts, 47 types |
| Decoder tests | All pass |
| Test sensor frames against rtl_433's own decoder | 4 of 4 accepted, same values |
| Breadboard firmware compiles in ESPHome 2026.12.2 | Yes. Not run on hardware |

A clean ERC does not mean the circuit works.

## Audit 1 items

| Item | Now |
|---|---|
| H1 Charger pins unchecked | **Closed.** LT3652HV pins were checked and are right. It is replaced by the CN3768, also checked |
| H2 Transformer voltage | **Gone.** A DC adapter replaces it |
| M1 No earth connection | **Changed.** The adapter is isolated and the wires stay short and inside. The antennas are the only things outside |
| M2 Key switch bypass | **Gone** |
| M3 Shorted siren wire on battery | **Fixed on paper.** The siren has its own converter that shuts itself down. Bench test needed |
| M4 Transformer size | **Gone** |
| M5 Charge voltage ignores temperature | **Still open.** See M1 below |
| M6 Capacitor height | **Fixed.** Tallest capacitor is 16 mm |
| L1, L2 | **Gone** with the zones and buzzer |

## Open problems

**H0. Critical, fixed. Radio socket was mirrored.** The first CC1101 footprint had its two pin columns swapped, so the radio would have been wired wrong and probably damaged. The wiring check cannot see this. *Fixed:* it now uses the pattern that matches the seller's pin drawing. *Before ordering:* hold the real radio over a 1:1 print of the board.

**H0b. Open. Resettable fuses F101 and F201** are 11.4 mm wide, but their footprint only leaves 7.7 mm. *Fix:* leave the extra room in the PCB layout.

**H1. Was high, now medium. ESP32 board.** Sheet 3. The board has 15 pins per side, so the first 19-pin sockets would not have fitted. They are now 15-pin sockets in the order shown in the seller's photo. *Fix:* compare the names printed on the real board with sheet 3, and measure the row gap.

**H2. Was high, now low. Wi-Fi antenna.** The ESP32 board has only a printed antenna. It was tested in the closed box and works, about -67 dBm at the latest reading. *Fix:* check again with the battery and board installed.

**H3. High. Adapter above 24 V.** Sheet 1. The charger is rated to 30 V and the surge diode starts near 26 V. A wrong adapter can destroy the board. *Fix:* use 18 to 24 V DC only, centre positive, and measure it before plugging in. There is no reverse-polarity protection apart from D101 and the fuse F101.

**M1. Medium. Charging ignores temperature.** Sheet 2. 14.8 V in a hot box makes the battery gas more. *Fix:* keep the vents open and the box in a room-temperature space.

**M2. Medium. Radio noise.** Sheets 1, 2 and 4. Four switching circuits share a small board with a sensitive receiver. *Fix:* keep 40 mm between them, use a full ground layer, and compare range with the breadboard test.

**M3. Medium. ESPHome may be deaf at 345 MHz.** It writes different FSCAL values from the ones that worked. *Fix:* test on the breadboard before writing the real firmware.

**M4. Medium. Main battery fuse is off the board.** F201 can only break 40 A. *Fix:* the 5 A blade fuse near the battery is required, not optional.

**M5. Medium. Load-test resistors get hot.** Sheet 2. Two resistors, 2.2 W each at worst if the firmware hangs with the test on. They survive it, but keep them off the board surface and away from wires.

**L1. Low. Missing battery is seen only during a test.** With the charger on, an empty terminal reads about 14 V.

**L2. Low. Speaker stops during a siren short.** They share the 10.6 V supply.

## Fixed during this audit

- **Both converters and the battery cutoff had an unjoined wire.** Each voltage divider crossed its feedback wire without a joint. ERC passed anyway. The netlist comparison caught it.
- **U202 pin order.** The part JLCPCB stocks has a different order from TI's, so the matching symbol is used.
- **Load resistor.** The 47 ohm part was out of stock. It is now two 100 ohm ones, which also run cooler.
- **Decoder.** Closed doors read as open, because `open()` looked at a bit that is always set. New tests failed first, then passed.

## Failure cases, worked through on paper

| Case | What happens |
|---|---|
| Wall power fails | Battery diode conducts at once, 5 V keeps running |
| ESP32 off, resetting, blank or unplugged | Siren off, amplifier off, load test off, charging on |
| Battery reversed | Q205 stays off, nothing is fed backwards |
| Battery terminals shorted while charging | Q205 turns off. The charger is limited to 0.48 A |
| Battery flat, then wall power returns | Board restarts from the adapter, battery charges |
| Input wire touches 12 V | Resistors limit it to a few milliamps |
| USB and 12 V both plugged in | D103 stops USB from feeding this board |

## Not checked

- Nothing was simulated, built or powered
- Converter stability, heat inside the closed box, radio range
- Exact footprint sizes
- Whether everything fits on 100 x 100 mm
