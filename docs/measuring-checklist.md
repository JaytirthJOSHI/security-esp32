# Measuring checklist: the metal box

Do this before ordering. Box known so far: metal, about 11 x 11 in (280 x 280 mm), indoors, with vent holes.

**Safety:** nothing plugged in, no battery connected, while you measure.

**Do not post photos that show an address, a serial number, a sensor ID or a code. This repo is public.**

The planned layout is in [box-layout.svg](box-layout.svg).

## 0. Must do before ordering

- [ ] **One night with the lid closed.** Started in the evening of 2026-12-29, not finished. So far: about -67 dBm, all six sensors heard. In the morning, check that Wi-Fi stayed up and every sensor came through. If Wi-Fi is bad, plan for an ESP32 with an external antenna.
- [ ] **Siren:** look at its screw terminals and its label. Red wire is on #1 or #2? ______ Volts ______ Amps ______
- [ ] **Print [board-1to1.pdf](board-1to1.pdf)** at "Actual size" and check that its two lines are exactly 100 mm. Then lay the real ESP32, radio and connectors on it, **with a USB cable plugged in**. The plug passes just above the radio.

## 1. The box

| Measure, inside, in mm | Real |
|---|---|
| Width | |
| Height | |
| Depth, back wall to closed lid | |
| Depth at the shallowest spot (lock, hinge, lid lip) | |
| Metal thickness | |

- [ ] Straight-on photo of the open box with a ruler in it
- [ ] Is the metal painted inside? If so, scrape a small bare ring where the antenna connectors go

## 2. Mounting the board

- [ ] Are there posts, clips or holes already? Position of each from the bottom-left inside corner, X and Y: ______
- [ ] Hole or screw size: ______
- [ ] Biggest flat clear area for the board: ______ x ______ mm (the target is 100 x 100, with its right edge near the right wall)
- [ ] Clearance above that area with the lid shut: ______ mm

The board needs about **45 mm**: 8 mm standoffs, then the ESP32 and radio standing on their sockets. The tallest single part is about 18 mm.

## 3. Battery

- [ ] Clear space on the bottom: ______ x ______ x ______ mm

| Size | Typical battery (W x D x H) |
|---|---|
| 7 Ah, recommended | 151 x 65 x 95 mm, 2.2 kg |
| 5 Ah, smallest sensible | 90 x 70 x 107 mm |

- [ ] Can it stand so it cannot tip onto the board? ______
- [ ] Vent holes: where, how many, what size? ______ They must stay open.

## 4. Holes and cables

- [ ] Existing cable holes: position and diameter: ______
- [ ] Adapter: 19 to 20 V **DC**, 2 A. Its two bare wires go into the DC IN screws, so the plug gets cut off. Measure which wire is + first: ______
- [ ] 345 MHz antenna: widest part of its nut ______ mm, total length ______ mm
- [ ] Free space to the **right** of the box, for that antenna: ______ mm
- [ ] Hole in the **right** wall: diameter ______ mm, its middle to the box floor ______ mm, its middle to the back wall ______ mm
- [ ] Knockout in the **left** wall, for the power cable: same three numbers: ______
- [ ] Big round knockout in the back, bottom right: diameter ______, middle to the right wall ______, middle to the box floor ______ mm
- [ ] What is the box mounted on: drywall, wood, brick or metal? ______
- [ ] Wi-Fi with the lid shut: about -67 dBm so far. The full night is **not finished**
- [ ] Wi-Fi with the battery in the box and the lid shut: ______ dBm (-70 or better is good)

## 5. The parts you already have

- [x] ESP32 board: 15 pins per side, which fits
- [ ] ESP32 board: the names printed next to the pins match sheet 3, on both sides: ______
- [ ] ESP32 board: gap between the two pin rows, centre to centre: ______ mm (25.4 expected)
- [ ] ESP32 board: length ______ width ______ mm (52 x 29 expected)
- [ ] CC1101 module: length ______ width ______ mm, and which edge has the screw-on connector: ______
- [ ] CC1101: how far the screw connector sticks out past the module's edge: ______ mm
- [ ] CC1101: the farthest sensor still comes through with the radio in the closed box: ______
- [x] Siren: Ademco, terminals GND, #2 and #1, two wires used. Looks like a WAVE-2, not confirmed by a label
- [ ] Siren label, on the case or the back: volts ______ amps ______ (6 to 12 V, 0.5 A expected)
- [x] Speaker label: 16 ohm, 3 W
- [ ] Speaker, with a multimeter: red to yellow ______ ohm (about 14 to 16 expected), black to red ______ (no connection expected)
