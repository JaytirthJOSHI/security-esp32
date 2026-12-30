# Audit 1: schematic, draft 1

2026-12-28. This is a self-check made while drawing, **not an independent review**. Someone else should still go through it before layout.

## Results

| Check | Result |
|---|---|
| ERC, all severities | 0 violations |
| Exported netlist against a separately written list of 113 intended nets | All match |
| Every footprint exists and has a pad for each used pin | 224 parts, all pass |
| ESP32-S3 module pins against Espressif's table | 40 of 40 match |

A clean ERC does not mean the circuit works.

## Open problems

**H1. High. Charger not checked against its datasheet.** Sheet 2, block C. The LT3652HV datasheet could not be downloaded, so its pins, float voltage, boost supply and timer setting are unconfirmed. A wrong float voltage damages the battery. *Fix:* check every pin and formula before ordering, then test with a bench supply before connecting a battery.

**H2. High. Unloaded transformer voltage is an estimate.** Sheet 1. The worst case works out to 29.4 V, and the surge diode D102 is only rated to stay off up to 30 V. *Fix:* measure it. If it is under about 27 V, a cheaper charger becomes possible.

**M1. Medium. No earth connection.** Sheet 1. Surge protection clamps between the board's own wires only, so it does little against a nearby lightning strike. *Fix:* check whether the NX-6 has an EARTH terminal in use, and add one if so.

**M2. Medium. Key switch can be bypassed.** Sheet 7. GPIO16 and 17 cannot supervise the wire, so shorting it reads as a turned key. *Fix:* keep the wires inside the box or move the switch to a zone.

**M3. Medium. Shorted siren wire on battery.** Sheets 2 and 6. The 5 A battery fuse may blow before the resettable siren fuse F601 trips, which kills the whole board during a power cut. *Fix:* test on the bench, then adjust the two fuses.

**M4. Medium. Transformer size.** Sheets 1 and 2. Siren, charging and electronics together may need a 40 VA transformer. *Fix:* read the label and measure the siren current.

**M5. Medium. Float voltage ignores temperature.** Sheet 2. Lead-acid wants a lower voltage when hot. 13.5 V is a safe middle for a heated house, not for a hot garage or attic.

**M6. Medium. Capacitor height.** Sheet 1. C101 and C102 are 31.5 mm tall. *Fix:* measure the door clearance.

**L1. Low. Many zones shorted to 12 V at once.** Sheet 5. Eight inputs together could push 36 mA into the 3.3 V rail. The running board uses more than that, but one held in reset may not.

**L2. Low. Buzzer click at power-up.** GPIO18 pulses high for about 60 microseconds (chip datasheet PDF p. 19). The siren and OUT2 pins, GPIO15 and 35, do not pulse high.

## Fixed during this audit

- **R225 changed from 10k to 4.7k.** The TL431 needs up to 0.7 mA in this grade and 1 mA in the basic one (TI SLVS543S p. 13 and 6). It was getting 0.8 mA at the cutoff point, too close. It now gets 1.7 mA.
- **TL431 changed to an exact TI part, TL431BIDBZR.** Other SOT-23 versions swap two pins.

## Audit list from the plan

| Item | Status |
|---|---|
| Every IC pin against its datasheet | Partly: ESP32-S3, TPS54360B, AP63203, TL431 done. **LT3652HV and USBLC6 not done** |
| Voltage and current margins | On paper only, using an estimated transformer voltage |
| Siren off when the ESP32 is off, in reset or blank | Yes on paper |
| Battery reversed, shorted, missing, flat | Worked through on paper |
| Zone shorted to 12 V | Yes on paper, one at a time (see L1) |
| USB with and without 12 V | Yes on paper |
| Decoupling, pull-ups, boot pins | Yes |

## Not checked

- Nothing was simulated, built or powered
- Regulator stability on real hardware, heat, radio interference
- Exact footprint dimensions
- Stock and price for every part
- The radio config was accepted by ESPHome and its decoder passed computer tests. It has **not** been compiled into firmware or run with a real sensor
