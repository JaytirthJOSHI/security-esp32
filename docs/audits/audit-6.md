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
| No hole on the board for the only usable screw | Added **H7**, 3.7 mm, 4.5 mm from the left edge and 38.2 mm from the top. No track had to move |
| At the spot marked on the paper (10, 37), a hole would cut the VSYS power track and leave under 3 mm to the parts | H7 is 5.5 mm further left, in open space, with 4 mm to the nearest part |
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
| H7 in the Gerbers and drill file | Right place and size. Nearest copper 2.2 mm from the hole's edge, both sides |
| Parts list and placement files | Same as before |
| Power, fault and strobe simulations | Run again, all fine |
| Compared with draft 3, item by item | H7 is new. Of the small ground holes, 3 are gone (2 beside H7, 1 of the spare ones at C125) and 2 moved by less than 1 mm. 2 part names moved, and the date line says DRAFT 3.1. Everything else is the same |

### The factory files alone

The wiring was rebuilt from the Gerber copper and drill files, with a newly written script, and compared with the hand-written list.

| Check | Result |
|---|---|
| Wiring | 96 nets, 452 pads, 437 plated holes. Nothing broken, nothing shorted. JP301's halves are joined on purpose |
| Smallest gap between different nets | 0.20 mm |
| Smallest hole, smallest gap between holes | 0.30 and 0.50 mm. The last one is right at JLCPCB's limit, as before |
| Thinnest ring around a hole | 0.13 mm, only at U401's cooling holes, as before |
| Copper to the board edge | 0.40 mm |

## Not solved

1. **The paper check with H7 on the real screw spot.** It decides whether the antenna clears the hole. Do it before ordering. Without a printer, copy [paper-test.svg](../paper-test.svg) by hand. A hand drawing is only good to about 1 mm, so less than 2 mm of space around the antenna counts as not settled.
2. The screw: its thickness, its length and what it holds on to.
3. The opening behind the bottom left corner, where a stick-on standoff may not hold.
