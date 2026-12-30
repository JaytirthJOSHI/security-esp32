# Audit 4: full check, simulations, and draft 3

2026-12-30. A fresh check of draft 2 that did not trust earlier audits. The problems found were fixed in draft 3, together with the six changes the owner asked for. Audit 3 is in closed pull request 3.

**Nothing here was measured on a real board.** Simulations are only as good as their models.

## Big problems found in draft 2

| # | Problem | Now |
|---|---|---|
| 1 | **Q205 would burn.** Battery backwards while charging: 154 A and about 434 C in the simulation. Even a normal first battery connection without wall power gave 77 A. The part is rated for 27 A | **Fixed.** See below |
| 2 | **The fix planned in status.md would have damaged the charger.** With it, a reversed battery pulls two charger pins to about -12 V for a moment | **Not used.** D207, R226 and R227 added |
| 3 | **Q207 would burn too** if VSYS is ever shorted. The new expansion supply makes that possible | **Fixed.** Same big transistor as Q205, and the supply has its own fuse |
| 4 | **D101 had almost no margin** with a 24 V adapter | **Fixed.** P6KE24A, and a 19 to 20 V adapter only |
| 5 | **No words on the board.** Four identical screw terminals had no names and no + or - | **Fixed.** Every terminal, light, jumper and header pin is named |
| 6 | **The USB plug had no room.** It would have hit the radio | **Fixed.** The ESP32 moved up 8 mm and the radio down 4.5 mm |

### Q205, before and after

| Case | Draft 2 | Draft 3 | Limit of the part |
|---|---|---|---|
| Battery backwards while charging | 154 A, 434 C | 108 A at worst, 48 C | draft 2: 27 A. Draft 3: 115 A, 175 C |
| Battery connected first, no wall power | 78 A | 34 A | same |
| Charger pins, battery backwards | | under 8 mA | |

Changed parts: Q205 AOD4185, R214 and R215 10k, C205 47 uF, D207 SS54, R226 and R227 330 ohm. The 108 A is the worst of 12 combinations of wire length and transistor spread. **It is only 6 % under the limit**, so still unplug the adapter before you touch the battery.

## Power paths simulated

Run them: `power_paths.py`, `battery_fault.py`, `converters.py`, `extras.py` and `heat.py` in `hardware/sim/`.

| Case | Draft 3 result |
|---|---|
| Adapter plugged in, no battery | VIN peaks at 19.4 V, limit 30 V |
| Adapter pulled, everything on, good / old battery | VSYS never below 12.2 / 11.3 V. The ESP32 needs 6 V. **No reset** |
| Adapter pulled, no battery | Runs on for about 8 ms, then resets |
| Battery pulled while charging | Stays at 13.7 V |
| Battery flat | Off at 10.6 V, back on at 12.7 V, switches once |
| Siren wire shorted | ESP32 keeps running, battery gives 0.6 A |
| Expansion supply shorted, on battery | The fuse trips. The 5 V is gone for about 13 ms, so **the ESP32 resets**, then all is normal |
| Expansion supply shorted, on wall power | No reset |
| Adapter backwards | VIN -0.8 V. D101 and F101 take it. Runs on the battery |
| 5 V and 10.6 V converters, charger | Stable, 45 degrees of margin or more |
| Strobe through power-up, reset, a GPIO5 twitch, no ESP32 | Stays off |
| Siren, speaker and strobe together, 1.35 A of 2 A | Runs at 10.6 V, on wall power and on an old battery |
| Same, strobe with more than about 220 uF inside | **Fails on wall power.** The converter keeps restarting and the siren stops too |
| Watchdog against the reset button and USB | Only pulls down, like they do. 3 mA |

**Plugging in the adapter** gives F101 about 90 A for a few microseconds. Its data sheet gives 40 A as the most it can break. That is a different, longer event, but test it on the bench.

## Heat, estimated, air in the box at 45 C

| Part | When | Estimate | Limit |
|---|---|---|---|
| U121, 10.6 V converter | siren, speaker and strobe | 84 C | 125 C |
| D206, battery diode | same, on battery | 102 C | 125 C |
| D102, D103 | full load | 79 C | 125 C |
| U401, amplifier | full power | 74 C | 150 C |
| Load-test resistors | stuck on | 111 C | 200 C |

D206 is the hottest part. It only matters in an alarm during a power cut.

## Layout

| Check | Result |
|---|---|
| KiCad rule check | 0 errors, 0 unconnected, 0 differences from the schematic |
| Warnings | 9, all "footprint differs from library": changed on purpose (screw terminals, amplifier cooling holes, C101's printed +) |
| Wiring against a hand-written list | 96 nets, 0 differences |
| Voltage lost in the copper, full load | under 90 mV everywhere |
| Charger current error from the wiring | about 1 % |
| Coils to radio | 44 mm or more |
| Input capacitors to the converters | 1.7 mm |

## One ESP32, one radio, backups

**One ESP32 is enough.** Listening to sensors, driving a siren and running Wi-Fi uses a small part of it. A stronger one would not have stopped the 22-minute outage. The new watchdog, which sits outside the ESP32, is made for that.

**One radio is probably enough.** The sensors only send, and only for a moment. With 20 sensors checking in about once an hour, the air is busy about 0.1 % of the time (estimate). A second radio would not help against jamming, because it hears the same noise. Range matters more: this module is probably tuned for 433 MHz.

**What backs up what**

| If this fails | This takes over | Gap |
|---|---|---|
| Wall power | Battery, with no reset | Router and home server need their own battery |
| ESP32 freezes | Watchdog resets it 4 to 8 minutes after its last check-in | Firmware must check in and resume the alarm |
| Siren wire shorted | ESP32 keeps running | Siren silent. A second one can go on the strobe output |
| Main fuse, 5 V converter or the ESP32 board dies | **Nothing on this board** | The old speaker ESP32 in another room could notice and sound off |
| Radio dies | **Nothing** | Firmware should notice missing sensors |

## Still open

1. **Rotation of parts.** Not seen in JLCPCB's preview. Q205 and Q207 are a guess.
2. **Fit.** The ESP32, radio, terminals and a plugged-in USB cable were not laid on a 1:1 print.
3. **No charging without the ESP32 board.** Its 3.3 V turns the charger on.
4. **A battery under about 3.6 V is never charged.** Replace it.
5. **After a cutoff on battery alone** the board waits for wall power or 12.7 V.
6. **Low stock:** the radio socket, C55160383, had 295 left.
7. **Radio noise and range** can only be measured.
8. **Strobe and siren share one converter.** A strobe with big capacitors inside, or a shorted strobe wire, silences the siren until the strobe is switched off. Test both together before relying on them.
9. **Seven part numbers are not printed** because there was no room: C207, D203, Q203, R217, R219, R220, R221. JLCPCB does not need them.
