# Design scripts

The schematic, board and order files are made by these scripts. Working scripts, not polished ones.

Needs Docker, Python 3 and git. Do not run them while you have unsaved work open in KiCad.

| Step | Command | Status |
|---|---|---|
| Set up once | `sh setup.sh` | run on 2026-12-30 |
| Make the schematic in `out/` | `python3 gen/mksym.py && cp symbols/Alarm.kicad_sym out/ && bash run.sh` | re-run from a clean copy on 2026-12-30, all 5 sheets identical to the repo |
| Check wiring against the intended list | `python3 check.py` | 82 nets, 0 differences |
| Check footprints have the right pads | `python3 fpcheck.py` | 149 parts, clean |
| Make the JLCPCB files | see the top of `jlc/make_order_files.py` | re-run, identical to `hardware/fab/` |
| Place parts | `pcb/fixed.py` holds hand-placed parts, `pcb/sa.cpp` places the rest, `pcb/placement.txt` is the result used | |
| Make the board | `pcb/mkboard.py`, `route.sh`, `fin.py`, then `fix2.py` to `fix4.py` | the order used for draft 2. The fix scripts expect the board in a `full/` folder here, and some steps were one-off |
| Make the EasyEDA version | `gen/flat.py`, `eda/names.py`, `eda/pcb.py`, `pcb/uniq.py`, then `pcb/verify.py` | same caveat |

- `gen/parts.py` holds every part number. `gen/sheets.py` holds the circuit.
- `route.sh` needs [Freerouting](https://github.com/freerouting/freerouting) 2.6.0 saved as `pcb/fr/fr.jar`.
- If the circuit changes, change the intended net list in `check.py` by hand too. That is what makes it a real check.
