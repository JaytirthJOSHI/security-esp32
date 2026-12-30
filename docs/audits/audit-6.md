# Audit 6: does the board fit the box?

2026-12-30. Checks the board against the owner's measurements of the metal box. All of them are estimates, so **this audit says what should fit, not what does.**

## The measurements

| What | Estimate |
|---|---|
| Box depth | 90 mm |
| Antenna hole in the right wall | 25 mm wide, middle 65 mm above the floor and 25 mm from the back wall |
| Screw spot | 110 mm from the right wall, 105 mm above the floor |
| The same spot, measured on a 100 x 100 mm paper | 10 mm from the left edge, 35 to 39 mm from the top |

The screw cannot move, but the board can. So the hole's place on the board decides where the antenna ends up.

## Found and changed

| Problem | Now |
|---|---|
| No hole on the board for the only usable screw | Added **H7**, 3.8 mm from the left edge and 38.1 mm from the top |
| At the spot marked on the paper (10, 37), a hole would cut the VSYS power track and leave under 3 mm to the parts | H7 is about 6 mm further left, in open space |
| H7 was first 3.7 mm wide. In the photo of the paper test the screw looks like a #8: about 4.2 mm thick, head about 8 mm. It would not have fitted, and its head would have come within a fraction of a millimetre of C121's live end | H7 is 4.3 mm. C121 moved up 0.55 mm and C116 down 1.3 mm. The head now stays about 0.8 mm from live metal |
| 8 mm standoffs put the radio low in the antenna hole | 12 mm |

## Does it fit?

| Check | By the box estimates | Result |
|---|---|---|
| Antenna, up and down | About 6 mm below the middle of the hole. An antenna 10 mm wide then has about 1 mm to spare | **Tight.** In the photo it looks nearly centred. Check it with the print |
| Antenna, front to back | Radio about 22 mm from the back wall, middle of the hole at 25 mm | Fits |
| Board to right wall | About 14 mm. The photo suggests about 5 mm | Fits either way |
| Board above the floor | About 43 mm | Fits |
| Depth | About 49 of 90 mm | Fits |

## Checked after the change

| Check | Result |
|---|---|
| Wiring against the hand-written list | 96 nets, 0 differences |
| KiCad rule check | 0 errors, 0 unconnected, 0 differences from the schematic. The same 9 harmless warnings |
| EasyEDA version | 0 differences. **The import is still not tested** |
| H7 in the Gerbers and drill file | Right place and size. Nearest copper 2.5 mm from the hole's edge, both sides |
| Parts list and placement files | Same parts. In the placement file only C116 and C121 changed |
| Power, fault and strobe simulations | Run on the first version of draft 3.1, all fine. The circuit has not changed since |
| Compared with draft 3, item by item | H7 is new. C121 and C116 moved, with the short tracks at C116. Some small ground holes near them moved. 3 part names moved, and the date line says DRAFT 3.1. Everything else is the same |

### The factory files alone

The wiring was rebuilt from the Gerber copper and drill files, with a newly written script, and compared with the hand-written list.

| Check | Result |
|---|---|
| Wiring | 96 nets, 452 pads, 439 plated holes. Nothing broken, nothing shorted. JP301's halves are joined on purpose |
| Smallest gap between different nets | 0.20 mm |
| Smallest hole, smallest gap between holes | 0.30 and 0.50 mm. The last one is right at JLCPCB's limit, as before |
| Thinnest ring around a hole | 0.13 mm, only at U401's cooling holes, as before |
| Copper to the board edge | 0.40 mm |

## Paper test in the real box, 2026-12-30

A hand-drawn sheet with the real screw and radio. The screw fits, the radio's pins are nearly on their marks, and the antenna goes through the side hole. The numbers printed on the radio, 1 and 2 at the top and 7 and 8 at the bottom, match the board. The paper sagged, so the exact height of the antenna in the hole is still not known. If it is off, turn the board slightly around the screw, or use a short SMA cable.

## Not solved

1. The screw's real thickness and head size. Both come from a photo.
2. A longer screw for the 12 mm spacer.
3. The ESP32 was not part of the paper test. Measure the gap between its pin rows, 25.4 mm expected.
