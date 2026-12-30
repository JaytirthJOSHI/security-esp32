# Audit 5: last check of draft 3 before ordering

2026-12-30. This one checks the files that go to the factory. The circuit, the copper and the place of every part are the same as in audit 4.

**Nothing here was measured on a real board.**

## Found and fixed

| Problem | Now |
|---|---|
| No Gerber files in the repo, so everything depended on an EasyEDA import nobody has tried | Added `hardware/fab/alarm-gerbers.zip` as a backup |
| "Q207" was printed under Q205, and 16 more names sat closer to another part than to their own. Those two are the ones to check by eye | Q205 has its name beside it. Q207 has no room for one, the picture guide shows both |
| Small letters drawn 0.13 mm thin, which may print badly | 0.15 mm or more |
| No easy way to check part directions in JLCPCB's preview | [part-directions.png](../part-directions.png) |

## Checked

| Check | Result |
|---|---|
| Wiring rebuilt from the Gerber copper and drill files alone, against the design | 96 nets, 452 pads, 440 plated holes. Nothing broken, nothing shorted. JP301's halves are joined on purpose |
| Smallest gap between different nets, from the Gerbers | 0.20 mm |
| Narrowest track, smallest hole, smallest gap between holes | 0.20, 0.30 and 0.50 mm. The last one is right at JLCPCB's limit |
| Thinnest ring around a hole | 0.13 mm, only at U401's cooling holes. All of them are ground, inside a ground pad |
| KiCad rule check | 0 errors, 0 unconnected, 0 differences from the schematic. The same 9 harmless warnings |
| EasyEDA version against the design | 0 differences. **The import itself is not tested** |
| Direction of every diode, light, transistor, chip and round capacitor on the board | All right |
| Part numbers, live | All 51 kinds in stock. Lowest: radio socket C55160383 with 295, fuse C970091 with 470, charger C133398 with 954 |
| Supply voltages with every part at its worst tolerance | 5.10 to 5.39 V and 10.28 to 10.88 V. Fine |
| All simulations and the sensor decoder test, run again | Same results as audit 4 |

## Not solved

1. **The rotation of Q205 and Q207 in the placement file is still a guess.** No source for JLCPCB's own drawing could be reached. Check the preview.
2. The EasyEDA import, the paper check and the price are still open. See [ordering.md](../ordering.md).
3. Eight names are not printed for lack of room: Q207, R216, R219, R220, R222, R401, R405, R406.

## New look

Printed ink only: an owl on watch with a lock on its chest, stripes beside the name, and a note under the ESP32 that shows when it is unplugged. `hardware/tools/pcb/art.py` draws it.
