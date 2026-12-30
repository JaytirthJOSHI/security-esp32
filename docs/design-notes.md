# Design notes, draft 3

How the board works, why the main parts were picked, and what is still unproven. Read next to [schematic.pdf](schematic.pdf).

## How power flows

```
Wall adapter (outside the box), 19 to 20 V DC, 2 A
   |
  VIN --> diode ----------------------------+--> VSYS --> 5 V ----> ESP32 board --> 3.3 V --> radio, inputs
   |                                        |        \-> 10.6 V --> siren, strobe, speaker amplifier
   +--> charger --> battery --> cutoff --> diode
```

The adapter is always at a higher voltage than the battery, so the battery rests on wall power. When wall power fails, current flows from the battery through its diode straight away. Nothing has to switch, so nothing should reset.

## Sheet by sheet

**1. Power.** Adapter input with a resettable fuse and a surge diode. Two small converters: 5.2 V for the ESP32 board, and 10.6 V for the siren and speaker. They are separate on purpose, so a fault on the siren wire cannot pull the ESP32 down. A green light, "5V POWER", sits straight on the 5 V: **dark means no power, lit but silent means frozen.**

**2. Battery.**
- **CN3768** charges at 0.48 A to 14.8 V, then holds 13.55 V. It keeps charging if the ESP32 has crashed, but **not if the ESP32 board is unplugged**, because that board makes the 3.3 V that turns the charger on.
- **Q205** connects the battery only if it is the right way round and above about 3.6 V.
- **Q207 and U202** disconnect a flat battery at 10.7 V and reconnect at 12.7 V.
- **After a cutoff the board restarts by itself when wall power returns.**
- **Load test:** the ESP32 stops the charger, puts a 50 ohm load on the battery, and watches the voltage. Near zero means missing. Below about 11.8 V means weak.

**3. ESP32, radio, inputs.** Sockets for a 30-pin ESP32 "DevKit V1" board (15 pins per side) and the CC1101 module. Lid tamper, one spare protected input and a status LED.

| Radio pin | This board and `breadboard-esp32.yaml` | The real box, and the 24 h test |
|---|---|---|
| SCK, MISO, MOSI | 18, 19, 23 | same |
| CSN | 27 | **5** |
| GDO0 | 26 | **4** |
| GDO2 | not connected (JP302 can join it to 25) | **21** |

So the program from the real box needs its pin numbers changed.

**4. Siren and speaker.** The siren gets power only while the ESP32 actively asks for it. The speaker amplifier (TAS5805M) takes digital sound from the ESP32, and ESPHome has a driver for it.

**5. Extras, new in draft 3.**
- **Automatic reset (TPL5010).** The ESP32 must pulse GPIO12 at least every 3 minutes. If it stops, it is reset 4 to 8 minutes after its last pulse. It only pulls the reset line down, like the reset button and the USB circuit, so they cannot fight. Cut JP301 to turn it off for bench work.
- **Strobe or second siren.** 10.6 V, up to 0.5 A, switched by GPIO5. **Low means on.** It stays off at start-up, in reset, and with no ESP32 board. It may have **at most 220 uF of capacitors inside**, or it can stop the siren too. Nothing will be connected to it for now.
- **Expansion header, 14 pins:** 3V3, 5V, I2C, SPI, GPIO15, GPIO25, three GND, and VSYS through its own 0.75 A fuse. **VSYS is not 12 V:** about 19 V on wall power, 10 to 14 V on battery. Whatever uses it needs its own converter rated for 25 V or more. Take at most 0.1 A from 3V3 and 0.5 A from 5V.

## Why these choices

| Choice | Why |
|---|---|
| CN3768 instead of LT3652HV | About 0.44 against about 10 dollars. With a DC adapter the input never passes 24 V, so the LT3652HV's higher rating is not needed. |
| 10.6 V for the siren | The siren is a 6 to 12 V part and the battery reaches 14.8 V. It is about 1 dB quieter than at 12 V. |
| 10.6 V for the speaker | 10.3 V peak into 16 ohm is 3.3 W. The supply sets this limit, so software cannot break the speaker. |
| Your own ESP32 board in a socket | Costs nothing and is easy to replace. |
| TPL5010 watchdog, outside the ESP32 | The real radio box once went dead for 22 minutes, probably after a power blip. Its built-in watchdog did not bring it back. The cause is not proven. |
| Screw terminal for wall power, no barrel jack | More room, and two zip-tie holes hold the cable. Cut the plug off the adapter, or use a barrel-to-screw adapter. |
| Second spare input dropped | Its pin, GPIO5, now runs the strobe. |
| AOD4185 for Q205 and Q207 | A small transistor would burn. See [audit 4](audits/audit-4.md). |

**LT3652HV, for the record.** Its pins have now been checked against the datasheet (p. 2, 7 and 8) and your values were right: 1.00M and 324k give about 13.5 V, and 0.2 ohm gives 0.5 A. It stays a fallback if the CN3768 disappoints.

## Antennas and box layout

A closed metal box weakens both radios. The box already has a hole in the right wall, about 25 mm across (owner's estimate).

![Box layout](box-layout.svg)

**345 MHz (sensors).** The radio plugs into the right edge of the board with its screw connector pointing right. The antenna from the 24 h test screws on from outside, through the side hole. No drilling, cable or adapter.

- Owner's estimates, 2026-12-30: the middle of the hole is about 65 mm above the box floor and 25 mm from the back wall. The board's bottom edge then sits about **50 mm** above the box floor.
- Use **12 mm standoffs**, not 8 mm. The radio then ends up about 22 mm from the back wall, near the middle of the hole, and there is more room for the wires behind the board. The box is metal, so the board must never touch the back wall.
- With the real radio on a 100 x 100 mm sheet of paper in the box, its connector points out through the hole. The owner measured the first pin 11 mm from the bottom edge and 28 to 29 mm from the right edge. On the board, the pin nearest that corner is at 11.7 and 28.5 mm. The radio itself has not been laid on the real 1:1 print yet.
- The board hangs from the box's screw spot through **H7**, a 4.3 mm hole 3.8 mm from the left edge and 38.1 mm from the top. It takes a screw up to 4.2 mm thick (#8) with a head up to 8.2 mm wide. There is then about 0.8 mm between the head and the nearest live metal, so do not use a bigger head or a metal washer wider than that. A thin nylon washer up to 8 mm is a good idea.
- One screw does not hold the board alone: screwing the antenna on would twist it. Put standoffs at the **top right and bottom right** corners, where a photo shows flat metal, and at the top left if it clears the raised bump. **Not at the bottom left:** there is an opening behind it.
- The screw spot is a raised bump. The spacer on the screw is 12 mm minus the height of the bump, so that the board sits level.
- If the antenna sits too high or too low in the hole: the board can turn a little around the screw before the standoffs are fixed. One degree moves the antenna about 1.7 mm.
- Hold the radio's connector still while screwing the antenna on, and support the radio so its socket does not carry the load.
- Leave the right side of the box free. Turn the antenna upright if it has a hinge.
- **Fallback:** keep the radio where it is and use a short SMA extension cable, SMA male to SMA female bulkhead, 10 to 15 cm. Plain SMA, **not RP-SMA**. The side hole is far wider than the bulkhead's thread, so it needs a big washer or a small plate on both sides.

**Power cable.** It comes in through the knockout in the **left** wall, away from the antenna, because the adapter's cable can carry noise. It runs over the battery to the top left of the board, where the power parts are. Fit a rubber grommet so the metal edge cannot cut it. The battery stands about 18 mm off the left wall to leave room.

**2.4 GHz (Wi-Fi).** **Not proven.** The ESP32 board has only a printed antenna. A test with the lid closed has been running since the evening of 2026-12-29. So far Wi-Fi is about -67 dBm and all six sensors are heard. **The full night is not finished yet.** Around -70 dBm or better is fine.

Keep the ESP32 facing forward, with no copper, wires or battery in front of or behind its antenna end. Check the signal again once the battery and board are in. If it drops below about -75 dBm:

1. Use an ESP32 board with a 32U or 32UE module and its own antenna, about 8 dollars.
2. Or punch out the big round knockout in the back, bottom right. In draft 3 the ESP32's antenna end sits just above it, so it helps less than before.

Take the board and battery out before punching or drilling, because metal chips cause shorts.

## Power budget

Estimates from datasheets. Measure the real board before trusting them.

| Load | From the battery at 12 V |
|---|---|
| Idle: ESP32 with Wi-Fi, radio listening | 0.08 A likely, 0.12 A careful |
| Siren, 0.5 A at 10.6 V | about 0.55 A more |
| Speaker at full power | about 0.37 A more |
| Strobe or second siren, 0.5 A at 10.6 V | about 0.55 A more |
| Everything on, without / with the strobe | about 1.05 / 1.6 A |

On wall power with the battery charging and everything on: about 1.4 A at 19 V. Anything on the expansion header comes on top. So get a **2 A** adapter.

## How long the battery lasts

Hours. "Old" means a worn battery with about 60 % left.

| Battery | Idle, new | Idle, old | Siren only, new / old | Siren and speaker, new / old |
|---|---|---|---|---|
| 2.3 Ah | 18 to 27 | 12 to 17 | 2.4 / 1.5 | 1.3 / 0.8 |
| 5 Ah | 40 to 59 | 25 to 38 | 6.0 / 3.8 | 3.6 / 2.2 |
| **7 Ah** | **55 to 83** | **35 to 52** | **8.8 / 5.5** | **5.3 / 3.4** |

With the strobe on as well, a 7 Ah battery lasts about 3 hours new and 2 hours old.

The goal is 24 h idle plus 10 minutes of siren. That takes about 3 Ah. **Get a 7 Ah battery:** it still passes when worn. A 5 Ah one only just passes when worn, and 2.3 Ah fails.

A flat 7 Ah battery takes about 18 hours to charge.

## Battery safety

- 12 V sealed lead-acid only. Never lithium.
- **Never connect an old alarm transformer.** Those give AC. This board needs 19 to 20 V **DC**. Not 24 V.
- Put a 5 A blade fuse in the red battery wire, close to the battery.
- Cover both terminals. A bare tab touching the metal box can start a fire.
- Leave the vent holes open. These batteries can give off hydrogen, above all if overcharged.
- 14.8 V and 13.55 V suit a battery near room temperature. The charger does not adjust for heat.

## For the firmware, later

- **Check in on GPIO12** at least every 3 minutes, but only when the main loop **and** the radio are both really working. For example: the loop just ran, and the radio just answered a register read with the right value. **Never pulse it from a plain timer or interrupt.** Those can keep running when the rest has frozen, and then a half-frozen program never gets reset. A long update must also keep pulsing or finish in under 4 minutes.
- **A reset turns the siren and strobe off.** Save the alarm state (armed, sounding, since when) and resume after a restart.
- GPIO12 must be low at start-up. The board has a resistor for that. Do not turn on the pin's pull-up.
- Strobe: GPIO5 **low** is on. Switch the siren on first, then the strobe.
- Set up the radio again if it stops answering. Do not rely on a reset only.
- Report how often and why the board restarted.
- Radio pins: CSN 27, GDO0 26. See the table above.
- Wall power is ON only above 16 V on VIN. On battery, diode leakage can leave up to the battery voltage there.
- Doors: use `reed_open()`, bit 0x20. Bit 0x80 stays set on a closed door. Motion sensors: 80 is motion, 00 is clear.
- Test the battery about once a week. Every charger restart runs one 14.8 V top-up.
- GPIO36 and 39 can glitch for a moment, so ignore very short changes on IN1 and TAMPER.
- The amplifier's I2C address is 0x2C. ESPHome's default is 0x2D.
- **Radio deaf at 345 MHz:** the working driver needed FSCAL3 to FSCAL0 (0x23 to 0x26) set to `E9 2A 00 1F`. ESPHome 2026.12 always writes `A9 0A 20 0D` and has no setting for it. Test ESPHome on the breadboard first. If it is deaf, its CC1101 component needs a small patch.

## Wiring the siren and speaker

| Wire | Goes to |
|---|---|
| Siren black, its GND terminal | Siren - on this board |
| Siren red | Siren + on this board. **Which siren screw it is on is not certain, see below** |
| Siren's other screw | Empty. Probably a second sound |
| Speaker red | Speaker + (screw 1) |
| Speaker yellow | Speaker - (screw 2) |
| Speaker black | **Nothing.** In the photo it goes to the speaker's metal frame. Check with a multimeter, then cover the end with tape |

- **#1 or #2? Unverified.** Earlier notes here say red is on #2. The house notes say red is on #1 (steady) and #2 (warble) is empty. Look at the screws before wiring.
- **Neither speaker wire may touch ground, the metal box or the black wire.** The amplifier drives both of them.
- Disconnect the siren from the old alarm completely before wiring it to this board.

## Checked against a datasheet

| Part | Checked |
|---|---|
| CN3768 | All 8 pins, voltages, current formula, inductor and capacitor rules, 30 V limit |
| AP63200 | All 6 pins, 32 V limit, output values, 2 ms and 16 ms fault timing |
| TAS5805M | All 28 pins and the pad, supply range, address resistor, capacitors, bead filter |
| TPL5010 | All 6 pins, timing resistor table, reset length, open-drain output |
| AOD4185 | Pin order, 40 V, 115 A pulse, heat in a short pulse |
| P6KE24A | 20.5 V working, 33.2 V clamp |
| CJ431 | Pin order: 1 reference, 2 cathode, 3 anode. **TI's TL431 has 1 and 2 swapped.** |
| AO3401A | Voltage and gate limits |
| ESP32 chip | Which pins float or pull at reset |

## Not verified

1. **Your ESP32 board.** The sockets follow the seller's photo of the 30-pin board, 15 pins per side. A 38-pin board does not fit. Compare the names printed on the real board with sheet 3. The gap between the rows should be 25.4 mm, worked out from the photo, and must be measured. The 24 mm in the seller's picture is between the mounting holes, not the pins.
2. **Siren voltage and current.** It looks like an Ademco WAVE-2: 6 to 12 V DC, 0.5 A at most. That is from its looks, not its label.
3. **Shorted siren wire.** On paper the converter protects itself and the ESP32 keeps running. Test it on the bench.
4. **Footprints** exist and have the right pads, and the screw terminals, resettable fuses and sockets match the makers' drawings. Not checked with the real parts in hand.
5. **Other small parts** (diodes, transistors, inductors, capacitors) were picked from JLCPCB listings.
6. **Radio range.** The CC1101 chip covers 300 to 348 MHz, but the seller rates this module for 387 to 464 MHz, so it is probably tuned for 433 MHz. It received 345 MHz sensors in the 24 h test, but with less range than a 345 MHz module could have. Check the farthest sensor with the radio in the closed box.
7. **Radio noise** from the converters, a few centimetres from a 345 MHz receiver. Layout matters here.
8. **The power and runtime tables.** Nothing was measured.

## Ideas for later, not on this board

- **Keep the old speaker ESP32 in another room.** It can sound its own siren if this box goes silent while armed.
- **Give the router and the small home server their own battery,** so phone alerts still work in a power cut.
