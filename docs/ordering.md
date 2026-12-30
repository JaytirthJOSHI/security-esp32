# Order guide, draft 3

For the day you order. Work from top to bottom and stop if a step fails.

## Before you open JLCPCB

- [ ] **Paper check.** Print [board-1to1.pdf](board-1to1.pdf) at "Actual size". Its two lines must be exactly 100 mm. Lay the real ESP32, radio and a plugged-in USB cable on it. No printer? Copy [paper-test.svg](paper-test.svg) by hand. Then cut it out, put its left hole (H7) on the screw spot in the box, and check that the radio's antenna goes through the side hole. **A board that does not fit cannot be fixed after ordering.**
- [ ] The box has a flat 100 x 100 mm spot, with about 49 mm of depth above it, 12 mm standoffs included.
- [ ] Look at the lid-closed test. If Wi-Fi dropped, you need an ESP32 with a plug-on antenna. The board stays the same if it is also a 30-pin DevKit with the same pins.

## 1. Import into EasyEDA

- [ ] Import `hardware/easyeda/alarm-easyeda.zip` into EasyEDA Pro as a KiCad project, and save it online. **Nobody has tried this import yet.**
- [ ] The board is 100 x 100 mm and says DRAFT 3.1. It has the owl, all labels, 7 screw terminals, the hole H7 near the left edge and copper on both sides.
- [ ] Rebuild the copper areas if it asks, then run its rule check (DRC). No unconnected wires, no shorts. The two halves of JP301 are joined on purpose.

If the import looks wrong, do not repair it by hand. `hardware/fab/alarm-gerbers.zip` can be uploaded to JLCPCB directly. The coupon may not work that way.

## 2. Board settings

| Setting | Choose |
|---|---|
| Size, layers, amount | 100 x 100 mm, 2 layers, 5 boards |
| Thickness, copper | 1.6 mm, 1 oz |
| Color | Your choice. Black or green with white print. Check if the color changes the price or build time |
| Surface finish | Lead-free HASL if the price is close, otherwise OSP |

## 3. Assembly

- [ ] Top side, 2 boards, "Confirm parts placement" on.
- [ ] Upload both `hardware/fab/jlcpcb-bom.csv` and `hardware/fab/jlcpcb-placement.csv`. Do not use the lists EasyEDA makes.
- [ ] 51 kinds and 155 parts are found, and none is swapped for something else.

## 4. Check every direction

Put JLCPCB's preview next to [part-directions.png](part-directions.png).

- [ ] **Q205 and Q207 first.** Their rotation in the file is a guess. The big metal tab must cover the big pad.
- [ ] Then D104, C205, U341 and D101, which are new in draft 3.
- [ ] Then everything else with a red mark, and the screw terminals.

If one is wrong, turn it in the preview, or leave a note for JLCPCB with the part's name.

## 5. Pay

- [ ] The total is near 98 dollars with shipping. If it is far off, find out why first.
- [ ] The coupon shows in the cart and covers it. It may only work once.

## When it arrives

Do not connect the battery first. Follow "First power-up" in [status.md](status.md).
