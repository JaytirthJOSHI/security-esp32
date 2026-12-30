<p align="center">
  <strong>Give your old Honeywell wireless sensors a new brain.</strong>
  <br><br>
  <img src="docs/images/board-draft-3.png" width="640" alt="Top view of the Alarm Rescue Board, draft 3: screw terminals for power, battery, siren, strobe and speaker, with sockets for an ESP32 and a CC1101 radio">
  <br>
  <em>Draft 3 of the board, a preview from the design files. Not made yet, that is the next step.</em>
</p>

# security-esp32

**Alarm Rescue Board:** one board in a locked metal box. It holds an ESP32 board and a CC1101 radio in sockets, listens to Honeywell 5800 wireless sensors at 345 MHz, drives a siren and a speaker, and keeps running from a 12 V battery when the power goes out.

**Status: schematic draft 2 and PCB layout draft 2. Nothing has been built or tested.** The layout is auto-routed, and heat and part positions still need checking against the real box and modules. Do not order it yet.

**Fix before ordering:**
- Q205 is too small if a battery is connected backwards or shorted while wall power is on. Until it is changed, unplug the adapter before touching the battery.
- D101 leaves almost no margin with a 24 V adapter. Plan on a 19 to 20 V adapter, 1.5 A or more.

To open the design in EasyEDA Pro, import `hardware/easyeda/alarm-easyeda.zip`. It is the same circuit on one page.

This is a hobby project, not a certified alarm. Do not use it for smoke, fire or carbon monoxide, and do not rely on it to call for help.

| Where | What |
|---|---|
| [docs/status.md](docs/status.md) | **Start here:** what is done, what blocks the order, what to audit next |
| [docs/schematic.pdf](docs/schematic.pdf) | All sheets, no KiCad needed |
| [docs/design-notes.md](docs/design-notes.md) | How it works, runtime table, antennas, what is unverified |
| [docs/cost.md](docs/cost.md) | What it costs and what to buy |
| [docs/measuring-checklist.md](docs/measuring-checklist.md) | What to measure before layout |
| [docs/audits/](docs/audits/) | Problems found so far |
| [hardware/](hardware/) | KiCad 9 project, open `alarm.kicad_pro` |
| [hardware/fab/bom.csv](hardware/fab/bom.csv) | Parts list with LCSC numbers |
| [hardware/fab/jlcpcb-bom.csv](hardware/fab/jlcpcb-bom.csv), [jlcpcb-placement.csv](hardware/fab/jlcpcb-placement.csv) | The two files to upload to JLCPCB |
| [hardware/sim/](hardware/sim/) | Battery fault simulation |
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
