<p align="center">
  <strong>Give your old Honeywell wireless sensors a new brain.</strong>
  <br><br>
  <img src="docs/images/board-draft-3.png" width="640" alt="Top view of the Alarm Rescue Board, draft 3.1: screw terminals for power, battery, siren, strobe and speaker, with sockets for an ESP32 and a CC1101 radio">
  <br>
  <em>Draft 3.1 of the board, a preview from the design files. Not made yet, that is the next step.</em>
</p>

# security-esp32

**Alarm Rescue Board:** one board in a locked metal box. It holds an ESP32 board and a CC1101 radio in sockets, listens to Honeywell 5800 wireless sensors at 345 MHz, drives a siren, a strobe and a speaker, resets itself if it freezes, and keeps running from a 12 V battery when the power goes out.

**Status: draft 3.1. Nothing has been built or tested.** Every power path was simulated and the rule checks are clean, but that does not replace a real test.

**Before ordering,** follow the [order guide](docs/ordering.md):
- Do the three checks at the top of the [measuring checklist](docs/measuring-checklist.md): one night with the lid closed, the siren's screws and label, and a 1:1 paper print with the real parts on it.
- Look at every part's rotation in JLCPCB's preview.

Use a **19 to 20 V DC, 2 A** adapter, never 24 V. Unplug it before you touch the battery.

To open the design in EasyEDA Pro, import `hardware/easyeda/alarm-easyeda.zip`. It is the same circuit on one page.

This is a hobby project, not a certified alarm. Do not use it for smoke, fire or carbon monoxide, and do not rely on it to call for help.

| Where | What |
|---|---|
| [docs/status.md](docs/status.md) | **Start here:** what is done, what blocks the order, what to audit next |
| [docs/schematic.pdf](docs/schematic.pdf) | All sheets, no KiCad needed |
| [docs/ordering.md](docs/ordering.md) | Step by step for the order |
| [docs/part-directions.png](docs/part-directions.png) | Which way every part must sit, to compare with JLCPCB's preview |
| [docs/board-1to1.pdf](docs/board-1to1.pdf) | The board at real size. Print at 100 % and lay the real parts on it |
| [docs/design-notes.md](docs/design-notes.md) | How it works, runtime table, antennas, what is unverified |
| [docs/cost.md](docs/cost.md) | What it costs and what to buy |
| [docs/measuring-checklist.md](docs/measuring-checklist.md) | What to check and measure before ordering |
| [docs/audits/](docs/audits/) | Problems found so far |
| [hardware/](hardware/) | KiCad 9 project, open `alarm.kicad_pro` |
| [hardware/fab/bom.csv](hardware/fab/bom.csv) | Parts list with LCSC numbers |
| [hardware/fab/jlcpcb-bom.csv](hardware/fab/jlcpcb-bom.csv), [jlcpcb-placement.csv](hardware/fab/jlcpcb-placement.csv) | The two files to upload to JLCPCB |
| [hardware/fab/alarm-gerbers.zip](hardware/fab/alarm-gerbers.zip) | Board files for a direct upload, if the EasyEDA import fails |
| [hardware/bracket/](hardware/bracket/) | 3D-printed bracket that holds the board in the box. Draft, never printed |
| [hardware/enclosure/](hardware/enclosure/) | 3D-printed case for the board on its own. Draft, never printed |
| [hardware/sim/](hardware/sim/) | Simulations of the power paths, battery faults, converters, strobe and heat |
| [hardware/tools/](hardware/tools/) | Scripts that make the design |
| [firmware/](firmware/) | Breadboard radio test and sensor decoder |

## Check the schematic

```
kicad-cli sch erc --severity-all --exit-code-violations hardware/alarm.kicad_sch
kicad-cli sch export pdf hardware/alarm.kicad_sch -o docs/schematic.pdf
```

## Test the decoder

```
g++ -std=c++17 -Wall -Wextra -o /tmp/t firmware/test/test_honeywell_345.cpp && /tmp/t
```

## Breadboard radio test

Wiring is at the top of [firmware/breadboard-esp32.yaml](firmware/breadboard-esp32.yaml).

```
pip install esphome
esphome run firmware/breadboard-esp32.yaml
```
