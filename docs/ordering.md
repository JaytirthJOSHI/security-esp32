# Order guide, draft 3.1

For the day you order. Work from top to bottom and stop if a step fails.

## Before you open JLCPCB

These two can make the board useless, and neither can be fixed after ordering:

- [ ] **ESP32.** The two pin rows are 25.4 mm apart, centre to centre, with 15 pins in each. With the antenna up, the corner pins read EN top left, D23 top right, VIN bottom left and 3V3 bottom right. The board has not been laid on a print yet, and neither has a plugged-in USB cable.
- [ ] **Box screw.** 4.2 mm thick or less, with a head of 8.2 mm or less.

Done:

- [x] Paper test in the box, 2026-12-30: the screw spot, the radio and the side hole line up. See [audit 6](audits/audit-6.md).
- [x] All 51 part kinds in stock at JLCPCB, checked again on 2026-12-30. The scarcest is the radio socket, C55160383, with 290 left. Two boards need 2.

These do not change the board, but settle them before you use it:

- [ ] The night with the lid closed. If Wi-Fi dropped, you need a 30-pin ESP32 DevKit with a plug-on antenna and the same pins.
- [ ] Which siren screw the red wire is on.
- [ ] An adapter of **19 to 20 V DC**, 2 A or more. The 24 V, 2 A one that was looked at must not be used.

## 1. Import into EasyEDA

The order has to go through EasyEDA, because the coupon asks for a project made there.

- [ ] In EasyEDA Pro, import `hardware/easyeda/alarm-easyeda.zip` as a KiCad project, as a **new** project, and save it online. Do not use the project from before 2026-12-30's fix.
- [ ] The board is 100 x 100 mm and says DRAFT 3.1. It has the owl, all labels, 7 screw terminals, the hole H7 near the left edge and copper on both sides.
- [ ] Run its rule check (DRC). The first import gave 20 messages. 19 of them are fixed in the file, but the new file has not been checked in EasyEDA yet.
- [ ] If "PCB and schematic netlist does not match" shows up, open "Import Changes" and look at the list. **Do not press Apply** before the difference is explained. Its cause is not known.
- [ ] Order from inside EasyEDA, so that the coupon counts.

`hardware/fab/alarm-gerbers.zip` can be uploaded to JLCPCB directly instead, but then the coupon may not work.

## 2. Board settings

| Setting | Choose |
|---|---|
| Size, layers, amount | 100 x 100 mm, 2 layers, 5 boards |
| Thickness, copper | 1.6 mm, 1 oz |
| Color | Your choice. Black or green with white print. Check if the color changes the price or build time |
| Surface finish | Lead-free HASL if the price is close, otherwise OSP |

## 3. Assembly

- [ ] Top side, 2 boards, "Confirm parts placement" on.
- [ ] Upload both `hardware/fab/jlcpcb-bom.csv` and `hardware/fab/jlcpcb-placement.csv`. Do not use the lists EasyEDA makes. If the parts sit beside their pads in the preview, stop: the two files then count from different corners.
- [ ] 51 kinds and 155 parts are found, and none is swapped for something else.

## 4. Check every direction

Put JLCPCB's preview next to [part-directions.png](part-directions.png).

- [ ] **Q205 and Q207 first.** Their rotation in the file is a guess. The big metal tab must cover the big pad.
- [ ] Then D104, C205, U341 and D101, which are new in draft 3.
- [ ] Then everything else with a red mark, and the screw terminals.

If one is wrong, turn it in the preview, or leave a note for JLCPCB with the part's name.

## 5. Pay

- [ ] The total is about 98 to 103 dollars with shipping, an estimate. If it is far off, find out why first.
- [ ] The coupon shows in the cart and covers it. It may only work once.

## When it arrives

Do not connect the battery first. Follow "First power-up" in [status.md](status.md).
