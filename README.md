# security-esp32

**Alarm Rescue Board:** an ESP32-S3 board that replaces the main board in a Caddx NX-6 alarm panel and reuses the box, transformer, battery, wired zones, siren, keypads and Honeywell 5800 wireless sensors.

**Status: schematic draft 1. Nothing has been built or tested.** There is no PCB layout yet, because the real NX-6 board has to be measured first.

This is a hobby project, not a certified alarm. Do not use it for smoke, fire or carbon monoxide, and do not rely on it to call for help.

| Where | What |
|---|---|
| [docs/schematic.pdf](docs/schematic.pdf) | All 8 sheets, no KiCad needed |
| [docs/design-notes.md](docs/design-notes.md) | What each sheet does, and what is still unverified |
| [docs/audits/audit-1.md](docs/audits/audit-1.md) | Problems found so far |
| [docs/measuring-checklist.md](docs/measuring-checklist.md) | What to measure on the NX-6 before layout |
| [hardware/](hardware/) | KiCad 9 project, open `alarm.kicad_pro` |
| [hardware/fab/bom.csv](hardware/fab/bom.csv) | Parts list with LCSC numbers where known |
| [firmware/](firmware/) | Breadboard radio test for a classic ESP32 |

## Check the schematic

```
kicad-cli sch erc --severity-all --exit-code-violations hardware/alarm.kicad_sch
kicad-cli sch export pdf hardware/alarm.kicad_sch -o docs/schematic.pdf
```

## Breadboard radio test

Wiring is at the top of [firmware/breadboard-esp32.yaml](firmware/breadboard-esp32.yaml).

```
pip install esphome
esphome run firmware/breadboard-esp32.yaml
```
