# Measuring checklist: the metal box

Do this before any PCB layout. Box known so far: metal, about 11 x 11 in (280 x 280 mm), indoors, with vent holes.

**Safety:** nothing plugged in, no battery connected, while you measure.

**Do not post photos that show an address, a serial number, a sensor ID or a code. This repo is public.**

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
- [ ] Biggest flat clear area for the board: ______ x ______ mm (the target is 100 x 100)
- [ ] Clearance above that area with the lid shut: ______ mm

The board needs about **45 mm**: 8 mm standoffs, then the ESP32 and radio standing on their sockets. The tallest single part is 16 mm.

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
- [ ] Does the adapter's cable or plug fit through one? A 5.5 mm plug needs a 12 mm hole: ______
- [ ] Two spots for antennas, on the top or side, at least 100 mm apart: ______
- [ ] What is outside those spots (wall, shelf, pipe)? ______
- [ ] Largest existing vent hole: ______ mm. A 6.5 mm hole takes an SMA connector with no drilling.

## 5. The parts you already have

- [ ] ESP32 board: name printed on it ______, pins **per side** ______ (19 fits, 15 does not)
- [ ] ESP32 board: gap between the two pin rows, centre to centre: ______ mm
- [ ] ESP32 board: is there a tiny round gold antenna socket, or only a zigzag printed antenna? ______
- [ ] ESP32 board: length ______ width ______ mm
- [ ] CC1101 module: length ______ width ______ mm, and which edge has the screw-on connector: ______
- [ ] CC1101 screw connector: a pin in the middle (male) or a hole (female)? ______
- [ ] Siren label: volts ______ amps ______, two wires or more? ______
- [ ] Speaker label: ohms ______ watts ______
