# Audit 3: schematic draft 2, second look

2026-12-30. Done from the raw files and datasheets in a new session, without relying on audits 1 and 2. It is still an AI review. **A person who knows power electronics should look at sheet 2 before any money is spent.**

## Verdict

**Do not order yet.** The wiring matches the design, but three things need changing first (H1 to H3), and layout still waits on [the measurements](../measuring-checklist.md).

## New problems

**H1. High. A reversed battery is only blocked if wall power is off.** Sheet 2, Q205. Audit 2 says "Battery reversed: Q205 stays off". That is true only when the battery goes in first. With wall power on and no battery fitted, the charger holds Q205 **on**, and J201 sits at about 14.8 V. That is the normal situation when swapping an old battery. In simulation:

| Connected while the charger runs | Peak current through Q205 | Above 27 A for |
|---|---|---|
| Battery the right way round | 17 A | never |
| Battery reversed | about 190 A | 65 µs |
| Terminals shorted | about 106 A | 75 µs |

Q205 (AO3401A) is rated for 27 A pulses, so it may fail, and a failed one no longer protects anything. The simulation uses a simple transistor model: trust "far above the rating", not the exact number. After the pulse Q205 also has about 27 V across it, against a 30 V limit.
*Fix:* a stronger 40 V P-channel transistor for Q205, simulated again with its real model. Until then: **unplug the adapter before touching the battery.**

**H2. High. A 24 V adapter leaves almost no margin.** Sheet 1. D101 is specified to stay off only up to 23.1 V, which is less than the adapter. It starts to conduct between 25.7 and 28.4 V, and a 24 V adapter that is 5 % high gives 25.2 V. In a real surge it lets through up to 37.5 V, but the charger chip's limit is 33 V and Q201 and Q203 are rated for 30 V.
*Fix:* use a 19 to 20 V laptop-type adapter, 1.5 A or more, and change D101 to a P6KE24A (stays off to 20.5 V, clamps at 33.2 V). The 16 V "wall power is on" threshold still works. **Do not buy the 24 V adapter listed in [cost.md](../cost.md).**

**H3. High. No alarm firmware exists.** The repo has a radio test and a sensor decoder. Nothing arms, disarms, sounds the siren, tests the battery or notices a sensor that has gone silent.

**M1. Medium. No charging without the ESP32 board.** Sheets 2 and 3. Audit 2 says charging stays on with the ESP32 unplugged. It does not: R203 pulls CHG_EN up to +3V3, and the only source of +3V3 is the ESP32 board. A blank or crashed ESP32 is fine, a missing or dead one is not.
*Fix:* accept it and correct the note on sheet 2, or feed the pull-up from the board's own supply through a divider.

**M2. Medium. A sensor ID may be public.** Draft 1 on `main` contains a five-digit sensor ID in the breadboard file and the decoder test. PR 2 replaces it with a made-up one, but Git history keeps the old one. These sensors have no encryption, so a known ID makes a fake "closed" message easier.
*Fix:* if it belongs to a real sensor, stop using that sensor or rewrite the history.

**M3. Medium. The sensors can be faked or jammed.** This is how the 5800 series works and no board can fix it. *Fix:* the firmware should warn when a sensor misses its check-ins and when the 345 MHz band is blocked. The README should say so.

**L1. Low. No licence.** Nobody may legally reuse the design until there is one.

## The "ESPHome may be deaf" worry

Partly explained, from the ESPHome 2026.12.3 source and the CC1101 datasheet. Of the four registers in the design notes, the chip works out FSCAL2, FSCAL1 and the low half of FSCAL3 by itself on every calibration, and ESPHome has that switched on. ESPHome also logs an error if the radio fails to lock. Only two settings really differ:

| Register | Working test | ESPHome |
|---|---|---|
| FSCAL3, top two bits | 3 | 2 |
| FSCAL0 | 0x1F | 0x0D, the chip's reset value |

So a patch, if one is needed, is two values. Only the breadboard test can settle it.

## Checked and fine

| Check | Result |
|---|---|
| ERC, all severities | 0 violations |
| Every net read by hand against pin functions | Matches the design notes, apart from the items above |
| Battery cutoff 10.7 V, reconnect 12.7 V | Recalculated, correct |
| Charger current 0.48 A, float 13.55 V | Match the datasheet |
| Both converters: voltage, 32 V limit, 2 ms and 16 ms short-circuit timing | Match the datasheet |
| Amplifier address 0x2C with 4.7k | Matches the datasheet |
| Siren off by default | Yes, by R401 and R404 |
| Parts list against LCSC | 53 lines and 137 parts, quantities match |
| JLCPCB stock, 10 parts spot-checked | All in stock. Fewest: R30-250 fuse, 475 |
| Decoder tests with memory checks on | All pass |
| Breadboard firmware | Compiles in ESPHome 2026.12.3. Not run on hardware |
| Passwords or keys in Git history | None found |

## Not checked

- Nothing was built or powered
- Footprint sizes against the real parts
- Whether everything fits on 100 x 100 mm
- Heat, radio noise and converter stability
- Prices, shipping and what the 130 dollar credit covers
