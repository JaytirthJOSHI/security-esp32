# Design notes, draft 1

What each sheet does, why the main parts were picked, and what is still unproven. Read next to [schematic.pdf](schematic.pdf).

## How power flows

```
16.5 VAC -> fuse, surge, rectifier -> VIN_RAW (18 to 30 V DC)
   VIN_RAW -> TPS54360B -> 14.3 V -> diode ----------------+-> +12V_SYS -> siren, keypad, AUX, buzzer
   VIN_RAW -> LT3652HV charger -> battery -> cutoff -> diode +            -> AP63203 -> 3.3 V -> ESP32-S3, radio
                                                              USB 5 V ------^
```

With wall power on, the 12 V rail sits at 13.9 V, just above the battery's 13.5 V, so the battery rests. When wall power fails the battery takes over with no switching.

## Sheet by sheet

**1. Power input.** Turns the transformer's AC into DC. A 5x20 mm fuse protects the wiring, a varistor and TVS diode absorb surges, and two large capacitors hold the voltage up between AC peaks. An unloaded 16.5 V transformer can reach about 30 V DC, so every part here is rated above that. `WALL_N` tells the ESP32 that wall power is present (low = present).

**2. Main supply, charger, cutoff.** Four jobs:
- **TPS54360B** steps 18 to 30 V down to 14.3 V at up to 3 A. It is a 60 V part, so transformer spikes have room.
- **LT3652HV** charges the battery at 0.5 A and floats it at 13.5 V. It backs off by itself if the siren loads the transformer.
- **Q202** connects the battery only if it is the right way round and not shorted.
- **Q204 and a TL431** disconnect a flat battery at 10.5 V so it is not ruined.

This is for 12 V lead-acid only. Never connect lithium.

**3. 3.3 V supply.** AP63203 fed by 12 V or USB, whichever is higher. USB can run the ESP32 and radio but can never feed the 12 V side.

**4. ESP32-S3.** WROOM-1U (external antenna), N16 version. It must be a version **without** PSRAM, because PSRAM takes GPIO35 to 37. Also USB-C, reset and boot buttons, serial pads.

**5. Zones.** Each zone is a divider: 3.3k on the board against the 3.3k resistor already at the sensor. That gives 1.65 V normal, 3.3 V open or cut, 0 V shorted. Shorting a zone to 12 V should not damage it.

**6. Outputs.** Siren and OUT2 are high-side switches. Pull-downs keep both off while the ESP32 is off, resetting or blank. Each has a resettable fuse.

**7. Radio and small I/O.** CC1101 module header for 345 MHz, I2C expansion header, key switch, box tamper, buzzer, status LED.

**8. Keypad port.** Fused 12 V plus one shared data line. Receive loads the line so lightly that it can listen beside a working NX-6.

## Changes from the plan

| Change | Why |
|---|---|
| Charger is LT3652HV | The cheaper chargers considered (CN3768, BQ24650) are rated for 28 to 30 V. The unloaded transformer can reach that. |
| GPIO36 turns the charger off for a moment | Otherwise a missing battery reads as a healthy 13.5 V |
| GPIO37 goes to the expansion header | It was free |
| Status LED must be WS2812B-**V6** | Ordinary WS2812B parts are out of spec at 3.3 V |
| 5 V on the expansion header works only with USB plugged in | Nothing else on the board makes 5 V |

## Things to know before using it

- **First start needs wall power.** So does restarting after a low-battery cutoff.
- **Listening beside a live NX-6:** connect only COM and DATA, leave the pull-up jumper open, and power this board from its own supply or USB. Never share one transformer between the two boards, because their rectifiers would short it.
- **Key switch:** shorting its two wires looks the same as turning the key. Keep those wires inside the box, or use a zone input.
- **Resettable fuses weaken with heat.** The 0.5 A ones hold about 0.35 A in a warm box, and the siren one about 2 A.

## What has been checked against a datasheet

| Part | Checked | Source |
|---|---|---|
| ESP32-S3-WROOM-1U-N16 | All 40 numbered pins, GPIO35-37 free, reset delay, power-up glitches | Module datasheet PDF p. 11 and 41, chip datasheet PDF p. 18-19 |
| TPS54360B | Pins, ratings, output voltage, 400 kHz setting, start and stop voltage, loop gain | TI SNVSB93 p. 3-5, 13-14, 28 |
| AP63203 | Pins, 32 V limit, capacitors, enable | Diodes DS41326 p. 1-4, 13 |
| TL431B | SOT-23 pinout, 0.7 mA minimum current | TI SLVS543S p. 4, 13 |

## Not verified

1. **LT3652HV, the whole charger.** Its datasheet could not be downloaded. Pins come from KiCad's library and values from memory. Check block C on sheet 2 against the datasheet before ordering.
2. **Other parts** (transistors, diodes, fuses, inductors, USB protection, LED) were picked from distributor listings, not full datasheets.
3. **Footprints exist and have the right pad numbers,** but have not been compared with the exact parts. The screw terminals and the siren fuse use stand-in footprints.
4. **Terminal order, transformer voltage, keypad pull-up, siren current and CC1101 pin order** all wait on [measuring-checklist.md](measuring-checklist.md).
5. **Radio range at 345 MHz.** CC1101 modules are tuned for other bands. The breadboard test decides this.
6. **Part numbers.** Blank LCSC cells in the BOM still need a part. Stock was not checked for every part, and LT3652HV was scarce and about $10.
