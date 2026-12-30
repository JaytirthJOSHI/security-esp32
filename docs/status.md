# Status and handoff

Last updated 2026-12-30. Start here if you are picking this project up.

## Where it stands

| Item | State |
|---|---|
| Schematic | Draft 3.1, 173 parts, 96 nets. KiCad rule check clean, wiring matches a hand-written list |
| PCB | Draft 3.1, 100 x 100 mm, 2 layers. 0 errors, 0 unconnected, 0 differences from the schematic |
| Power paths | All simulated, see [audit 4](audits/audit-4.md) |
| Heat | Estimated only. Hottest part about 102 C, limit 125 C |
| EasyEDA Pro version | `hardware/easyeda/alarm-easyeda.zip`, same wiring as the KiCad board. Imported into EasyEDA Pro on 2026-12-30, and its Gerber matched the KiCad board |
| JLCPCB order | **Ordered and paid by the owner on 2026-12-30:** 5 boards, 2 of them assembled, from the EasyEDA version. JLCPCB is reviewing the files. 10 dollars after the credit, see [cost.md](cost.md) |
| Alarm firmware | **Does not exist.** Only a breadboard radio test and a sensor decoder |
| Built or measured | **No** |

**Draft 3.1 is draft 3 plus one screw hole, H7,** for the screw spot in the box. To make room, C121 moved up 0.55 mm and C116 down 1.3 mm. The circuit and the parts are the same, so "draft 3" elsewhere in these docs still applies. See [audit 6](audits/audit-6.md). Follow the [order guide](ordering.md).

## Owner's decisions, 2026-12-30

- Dropping the second spare input and the barrel jack is fine.
- No strobe will be connected for now. The output stays on the board.
- The git history stays as it is.
- No new features before ordering. The meter, clock, temperature and bump sensors that were offered are left out.
- The design may be imported into EasyEDA. It does not have to be made there.
- The owner places the order, nobody else.

## What draft 3 changed

- Q205, D101 and the parts around them, so a wrong battery connection no longer burns the board
- A watchdog outside the ESP32 that resets it if it freezes
- A plain power light, and names on every terminal
- Wall power on screws with zip-tie holes, no barrel jack
- Room for a USB cable with everything plugged in
- A 14-pin expansion header with its own fuse
- A switched output for a strobe or second siren. The second spare input is gone

## Before ordering

The order was placed on 2026-12-30. Items 1 to 3 were not recorded as finished, so finish them before the board goes in the box. **Next:** look at JLCPCB's DFM result, D101, Q205 and Q207 first, before approving it.

1. **One night with the lid closed,** then check Wi-Fi and every sensor. **Running, not finished.** The lid has been closed since the evening of 2026-12-29. So far Wi-Fi is about -67 dBm and all six sensors are heard.
2. **Look at the siren's screws and label.** Notes disagree on whether red is on #1 or #2.
3. **Print [board-1to1.pdf](board-1to1.pdf)** at 100 %, check its 100 mm lines with a ruler, and lay the real ESP32, radio and connectors on it, with a USB cable plugged in.
4. **Check every part's rotation** in JLCPCB's preview against [part-directions.png](part-directions.png). The preview on 2026-12-30 showed D101 backwards and Q205 and Q207 0.8 mm off their pads. `hardware/fab/jlcpcb-placement.csv` is corrected, and a second preview the same day showed every part the right way round. Look again at the DFM result after ordering.
5. **Get a new quote.** Done, see [cost.md](cost.md).

## First power-up

Use a bench supply limited to 0.3 A, no battery, no ESP32 board. Check 5 V and 10.6 V first. Then test, in this order: ESP32 board, battery, siren, shorted siren wire, adapter pulled with everything on. If a strobe is ever added, also run it together with the siren on wall power for a minute.

## Known, smaller problems

- With the ESP32 board unplugged, the charger does not charge.
- A battery under about 3.6 V is never charged again. Replace it.
- A strobe with more than about 220 uF inside, or a shorted strobe wire, also stops the siren.
- A blank ESP32, or a program that does not pulse GPIO12, is reset about every 4 minutes. Cut JP301 for bench work.
- These sensors have no encryption, so a signal can be faked or jammed. That is a limit of the sensors, not of this board.
- JLCPCB guesses wrong parts if it only gets EasyEDA's export. Upload both files from `hardware/fab/`.
- The repo has no licence.

## Rules that do not change

- Sealed lead-acid battery only, never lithium. No mains voltage on the board.
- It must work without internet.
- Not a certified alarm. Not for smoke, fire or carbon monoxide.
- New battery and new parts. Do not design around old backup units.
- This repo is public. No address, names, sensor IDs, Wi-Fi details, codes, keys, order numbers or photos.
- No order is placed until the owner says so.

## Facts about the parts on hand

- 30-pin ESP32 "DevKit V1" board and a CC1101 module with a screw-on antenna, both in sockets.
- The real box uses other radio pins than this board: CSN 5, GDO0 4, GDO2 21. SCK 18, MISO 19 and MOSI 23 are the same.
- The antenna goes out through the hole in the right wall. Power comes in from the left.
- Box measurements so far are the owner's estimates, in the [measuring checklist](measuring-checklist.md). The board hangs from one screw through H7, plus stick-on standoffs. A paper test in the real box worked on 2026-12-30.
- The real box used to have its lid **open**. It has been closed since the evening of 2026-12-29, for the test above.
- **Not confirmed:** the ESP32's corner pins. With the antenna up they should read EN top left, D23 top right, VIN bottom left, 3V3 bottom right.

## Where things are

| Where | What |
|---|---|
| `hardware/alarm.kicad_pro` | The KiCad 9 project |
| `docs/ordering.md` | Step by step for the order |
| `docs/part-directions.png` | Which way every part must sit |
| `docs/board-1to1.pdf` | The board at real size, for the paper check |
| `hardware/fab/` | Parts list, the two JLCPCB upload files, and Gerbers as a backup |
| `hardware/sim/` | Simulations: power paths, battery faults, converters, strobe, heat |
| `hardware/tools/` | Scripts that make the schematic, board and order files |
| `docs/audits/` | Past audits |
