# 3D-printed case

A base and a lid for the board on its own, outside the metal box. **Draft: never printed.** The battery does not go inside. Print it only after the real board, ESP32 and radio have been measured.

![Case](enclosure.png)

- **Files:** `enclosure-base.stl` (132 x 115 x 34 mm) and `enclosure-lid.stl` (115 x 115 x 23 mm), in mm. About 125 g together
- **Print:** PETG or ASA, not PLA. Both parts lie the right way up in the files: base on its back, lid with its outside face down. No supports should be needed, the widest bridge is 17 mm
- **Screws:** four M3 x 8 mm for the board, four M3 x 10 mm for the lid. They cut their own thread. The four side tabs take screws up to 4.5 mm thick
- **Openings:** one for each pair of wires, one for the USB cable and expansion wires, and a slot for the antenna. The radio drops in from above and the lid closes the slot
- **Lights:** the lid has tubes over CHARGE, STATUS and 5V

**Guessed, so measure first:** the space above the board is 24 mm. The ESP32 on its socket was taken as 17.5 mm high, the middle of the antenna connector as 8.4 mm above the board and 15.5 mm from its bottom edge, and the antenna as 11 mm thick or less.

**Heat has not been tested.** R212 and R225 get hot. Leave the vents open and check the temperature on the first long run. Mount the case with the DC IN side up.

To make it again: `python3 make_enclosure.py ../alarm.kicad_pcb .`
