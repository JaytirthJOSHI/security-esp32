# Design scripts

The schematic, board and order files are made by these scripts. Working scripts, not polished ones.

Needs Docker, Python 3 and git. Do not run them while you have unsaved work open in KiCad.

| Step | Command | Status |
|---|---|---|
| Set up once | `sh setup.sh` | run on 2026-12-30 |
| Make the schematic in `out/` | `python3 gen/mksym.py && cp symbols/Alarm.kicad_sym out/ && bash run.sh` | re-run from a clean copy on 2026-12-30, all sheets identical to the repo |
| Check wiring against the intended list | `python3 check.py` | 96 nets, 0 differences |
| Check footprints have the right pads | `python3 fpcheck.py` | 173 parts, clean |
| Place parts | `pcb/fixed.py` holds hand-placed parts, `pcb/geom.py` and `pcb/sa.cpp` place the rest, `pcb/placement.txt` is the result used | |
| Make the bare board | in `pcb/`, inside the `kc` container: `python3 mkboard.py placement.txt alarm` | |
| Route it | `bash pcb/route.sh alarm 60 1` | the result used is saved as `pcb/alarm.ses`, so this can be skipped |
| Finish it | `sh finish.sh alarm` | about 1 minute. Ground copper, labels, rule check, PDF, all files in `hardware/fab/` |
| Make the real-size print | `sh print.sh` | writes `docs/board-1to1.pdf` |
| Make the Gerbers | `sh gerbers.sh` | writes `hardware/fab/alarm-gerbers.zip` |
| Make the direction picture | in `pcb/`, inside `kc`: `python3 marks.py ../../alarm.kicad_pcb ../out/marks.json`, then `node guide.js out/print-pads.svg out/print-ink.svg out/marks.json ../../docs/part-directions.png` | after `print.sh` |
| Make the EasyEDA version | `sh easyeda.sh` | about 1 minute. Ends by comparing all three versions: 0 differences. This version has JP301 as one net, part outlines at their real size and 0.1 mm more room around H5 and H6, to suit EasyEDA's rule check. U401's cooling pad is four pads on a copper area, because EasyEDA puts paste on every whole pad |

- `gen/parts.py` holds every part number. `gen/sheets.py` holds the circuit.
- `route.sh` needs [Freerouting](https://github.com/freerouting/freerouting) 2.6.0 saved as `pcb/fr/fr.jar`.
- If the circuit changes, change the intended net list in `check.py` by hand too. That is what makes it a real check.
