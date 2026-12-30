# Mounting bracket

Holds the board 12 mm off the back wall of the metal box. **Draft: never printed, never tried in the box.** Its shape around the wall's bumps comes from a photo. Print it only after the real board fits.

![Bracket](bracket.png)

- **File:** `mounting-bracket.stl`, in mm, 102 x 100 x 12 mm, about 21 g
- **Print:** PETG or ASA, not PLA. Flat side down, 4 walls, 40 % fill. Supports only under the small beam, if your printer cannot bridge 24 mm
- **Board to bracket:** three M3 x 8 mm screws, top right and both bottom corners. They cut their own thread. Heads 7 mm wide or less
- **Bracket to box:** the box screw goes through hole H7 and the beam. It needs to be about 20 mm long, so the short one from the paper test does not reach. Do it up gently, it can bend the board. Add double-sided foam tape on the right side of the frame, against the wall
- **No post at the top left:** the wall has a bump there. The box screw holds that side
- **Bumps up to 5 mm high fit.** Measure yours first

To make it again: `python3 make_bracket.py ../alarm.kicad_pcb mounting-bracket.stl`. It reads the holes from the board file.
