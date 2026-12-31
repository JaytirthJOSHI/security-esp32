"""Make the bracket that holds the board 12 mm off the back wall of the metal box.

    pip install manifold3d==4.0.0 trimesh numpy
    python3 make_bracket.py ../alarm.kicad_pcb mounting-bracket.stl

Sizes in mm. x and y are counted from the board's top left corner, y downwards, as in KiCad.
z = 0 is the box wall, z = 12 is the underside of the board. The STL is not mirrored.
"""
import math, re, sys
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection

LIFT, PLATE = 12, 3                  # board above the wall, thickness of the frame
POST, PILOT, PILOT_FLOOR = 7.6, 2.7, 1.5   # M3 screws cut their own thread in the pilot hole
BEAM_LOW, BEAM_HIGH = 5, 9           # the beam that crosses the bump behind the box screw
BUMP, BUMP_R = (3.8, 41.6), 14.5     # from a photo: bump about 23 mm wide, centre just below the screw
BUMP2, BUMP2_R = (4, -10.5), 14.5    # the next bump up, it reaches under the board's top left corner

def holes(path):
    t, out = open(path).read(), {}
    for b in t.split('\n\t(footprint ')[1:]:
        ref = re.search(r'"Reference" "([^"]+)"', b)[1]
        if re.fullmatch(r'H\d', ref):
            x, y = re.search(r'\n\t\t\(at ([\d.]+) ([\d.]+)', b).groups()
            out[ref] = (float(x), float(y), float(re.search(r'\(drill ([\d.]+)', b)[1]))
    return out

def box(x0, y0, x1, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, 100 - y1, z0])

def rod(x, y, r, z0, z1, r2=None):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, 96).translate([x, 100 - y, z0])

def build(H):
    x7, y7, _ = H['H7']
    ring = rod(*BUMP, BUMP_R + 5, 0, PLATE) ^ box(-2.2, 0, 100, 100, 0, PLATE)
    m = (box(-2.2, 0, 10, 100, 0, PLATE) + box(90, 0, 100, 100, 0, PLATE) + box(-2.2, 0, 100, 10, 0, PLATE)
         + box(-2.2, 90, 100, 100, 0, PLATE) + box(-2.2, 61, 100, 70, 0, PLATE) + ring)
    m -= rod(*BUMP, BUMP_R, -1, 20) + rod(*BUMP2, BUMP2_R, -1, 20)
    # beam over the bump, with sloped undersides so that little of it hangs free while printing
    y0, y1 = BUMP[1] - BUMP_R - 5, BUMP[1] + BUMP_R + 5
    side = [(y0, 0), (y0, BEAM_HIGH - 3), (y0 + 3, BEAM_HIGH), (y1 - 3, BEAM_HIGH), (y1, BEAM_HIGH - 3), (y1, 0),
            (y1 - 5, 0), (y1 - 5, 2), (y1 - 7, BEAM_LOW), (y0 + 7, BEAM_LOW), (y0 + 5, 2), (y0 + 5, 0)]
    beam = Manifold.extrude(CrossSection([[(100 - y, z) for y, z in side][::-1]]), 12)
    if beam.volume() <= 0:
        beam = Manifold.extrude(CrossSection([[(100 - y, z) for y, z in side]]), 12)
    beam = beam.transform(np.array([[0, 0, 1, x7 - 6], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    m += beam + rod(x7, y7, 5, BEAM_HIGH - 1, LIFT)
    for h in ('H2', 'H3', 'H4'):
        x, y, _ = H[h]
        m += rod(x, y, POST / 2, 0, LIFT)
        m -= rod(x, y, PILOT / 2, PILOT_FLOOR, LIFT + 1)
    m -= rod(x7, y7, 4.6 / 2, -1, LIFT + 1)
    return m

if __name__ == '__main__':
    g = build(holes(sys.argv[1])).to_mesh()
    t = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert t.is_watertight and t.body_count == 1
    t.export(sys.argv[2])
    print('size', t.extents.round(1), 'volume cm3', round(t.volume / 1000, 1), 'grams PETG, solid', round(t.volume * 1.27e-3))
