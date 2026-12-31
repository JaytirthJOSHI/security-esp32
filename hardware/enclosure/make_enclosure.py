"""Make the two-part case for the board: enclosure-base.stl and enclosure-lid.stl.

    pip install manifold3d==4.0.0 trimesh numpy shapely matplotlib
    python3 make_enclosure.py ../alarm.kicad_pcb OUT_DIR

Sizes in mm. x and y are counted from the board's top left corner, y downwards, as in KiCad.
z = 0 is the back of the case. The lid is written the way it is printed: outside face down.
"""
import json, os, re, sys
import numpy as np, trimesh
from manifold3d import CrossSection, Manifold
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

FLOOR, WALL, GAP, LID = 2.5, 2.5, 1.5, 2.5
LIFT, BOARD, ROOM = 6, 1.6, 24              # under the board, the board, free height above it
TOP = FLOOR + LIFT + BOARD                  # upper face of the board
RIM = TOP + ROOM
ANTENNA_Y, ANTENNA_Z, ANTENNA_W = 84.5, TOP + 8.4, 13
CORNERS = [(-3.5, -3.5), (103.5, -3.5), (-3.5, 103.5), (103.5, 103.5)]
TABS = [(-10, 15), (-10, 85), (110, 15), (110, 60)]
TERMINALS = {'J101': (9.7, 19.2, 0), 'J201': (39.7, 49.2, 0), 'J401': (56.0, 65.5, 0), 'J403': (67.7, 77.2, 0),
             'J402': (81.3, 90.8, 0), 'J304': (41.8, 51.3, 100), 'J305': (54.8, 64.3, 100)}
LIGHTS = [(38.25, 49.3), (75.5, 97.4), (87.2, 97.4)]
PEGS = [(3.8, 38.1), (57, 66)]              # hold the board up between the corners
LABELS = [('DC IN 19-20V', 14.5, 3, 90), ('BATTERY', 44.5, 3, 90), ('SIREN', 60.8, 3, 90), ('STROBE', 72.5, 3, 90), ('SPEAKER', 86, 1.5, 90),
          ('TAMPER', 46.5, 97, -90), ('IN 1', 59.5, 97, -90), ('STATUS', 75.5, 93, -90), ('5V', 87.2, 93, -90),
          ('CHARGE', 42.5, 49.3, 0), ('ON WATCH', 20, 90, None)]
HERE = os.path.dirname(os.path.abspath(__file__))

def box(x0, y0, x1, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, 100 - y1, z0])

def rod(x, y, r, z0, z1):
    return Manifold.cylinder(z1 - z0, r, r, 72).translate([x, 100 - y, z0])

def slab(grow, r, z0, z1):
    """Rounded square, `grow` larger than the board on every side."""
    c = CrossSection.square([100 + 2 * (grow - r)] * 2).translate([r - grow] * 2).offset(r, quality=72)
    return Manifold.extrude(c, z1 - z0).translate([0, 0, z0])

def slot(x, y0, y1, w, z0, z1):
    return rod(x, y0 + w / 2, w / 2, z0, z1) + rod(x, y1 - w / 2, w / 2, z0, z1) + box(x - w / 2, y0 + w / 2, x + w / 2, y1 - w / 2, z0, z1)

def text(words, x, y, turn, high=3.3):
    p = TextPath((0, 0), words, size=10, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    k = high / 7.3
    c = CrossSection.even_odd([q[:-1] * k for q in p.to_polygons()]).offset(0.08)
    a, b, d, e = c.bounds()
    if turn is None:
        return c.translate([x - (a + d) / 2, 100 - y - (b + e) / 2])
    if turn == 90:       # reads upwards, ends at y
        return c.rotate(90).translate([x + high / 2, 100 - y - d])
    if turn == -90:      # reads upwards, starts at y
        return c.rotate(90).translate([x + high / 2, 100 - y])
    return c.translate([x, 100 - y - high / 2])

def outline(z0, z1):
    m = slab(GAP + WALL, 5, z0, z1)
    for x, y in CORNERS:
        m += rod(x, y, 4.2, z0, z1)
    return m

def base(H):
    m = outline(0, RIM)
    m -= slab(GAP, 2.5, FLOOR, RIM + 1) - sum((rod(x, y, 4.2, 0, RIM + 2) for x, y in CORNERS), Manifold())
    for x, y in CORNERS:
        m -= rod(x, y, 2.7 / 2, RIM - 12, RIM + 1)
    for h in ('H1', 'H2', 'H3', 'H4'):
        m += rod(*H[h], 3.8, 0, FLOOR + LIFT)
        m -= rod(*H[h], 2.7 / 2, 1, FLOOR + LIFT + 1)
    for p in PEGS:
        m += rod(*p, 2.5, 0, FLOOR + LIFT - 0.2)
    for x, y in TABS:
        side = box(min(x, 50 + 53 * (1 if x > 50 else -1)), y - 6, max(x, 50 + 53 * (1 if x > 50 else -1)), y + 6, 0, 4)
        m += (side + rod(x, y, 6, 0, 4)) - rod(x, y, 2.3, -1, 5)
    for x0, x1, edge in TERMINALS.values():       # wires go straight into the screw terminals
        m -= box(x0, edge - 6, x1, edge + 6, TOP + 0.3, TOP + 9.5) ^ box(-20, -20, 120, 120, 0, 99) if edge else box(x0, -6, x1, -0.5, TOP + 0.3, TOP + 9.5)
    m -= box(100.5, 56.5, 106, 73.5, TOP + 8.7, TOP + 20)                                  # USB cable, expansion wires
    m -= box(100.5, ANTENNA_Y - ANTENNA_W / 2, 106, ANTENNA_Y + ANTENNA_W / 2, ANTENNA_Z, RIM + 1)      # antenna drops in
    m -= Manifold.cylinder(6, ANTENNA_W / 2, ANTENNA_W / 2, 72).rotate([0, 90, 0]).translate([100.5, 100 - ANTENNA_Y, ANTENNA_Z])
    for y in range(20, 53, 6):                    # air for the hot resistors and the amplifier
        m -= box(100.5, y, 106, y + 2.6, TOP + 3, TOP + 20)
    return m

def lid():
    m = outline(RIM, RIM + LID)
    m += slab(GAP - 0.3, 2.2, RIM - 3, RIM + 0.1) - slab(GAP - 1.9, 1.5, RIM - 4, RIM + 0.2) - sum((rod(x, y, 4.6, RIM - 5, RIM) for x, y in CORNERS), Manifold())
    w = ANTENNA_W / 2 - 0.3
    m += box(101.5 + 0.1, ANTENNA_Y - w, 104, ANTENNA_Y + w, ANTENNA_Z + 7, RIM + 0.1)     # closes the slot above the antenna
    m += box(99.7, ANTENNA_Y - w, 101.7, ANTENNA_Y + w, RIM - 3, RIM + 0.1)
    for x, y in CORNERS:
        m -= rod(x, y, 1.7, RIM - 1, RIM + LID + 1)
    for x, y in LIGHTS:
        m += rod(x, y, 2.6, TOP + 3.5, RIM + 0.1)
        m -= rod(x, y, 1.5, 0, RIM + LID + 1)
    for i in range(6):
        for y0, y1 in ((27, 40.5), (43.5, 57)):
            m -= slot(67 + 5.5 * i, y0, y1, 2.6, RIM - 1, RIM + LID + 1)
    owl = CrossSection.even_odd([[(20 + (x - 61) * 2.1, 100 - (62 + (y - 64.2) * 2.1)) for x, y in r] for r in json.load(open(HERE + '/owl.json'))]).offset(0.12)
    cut = owl
    for l in LABELS:
        cut += text(*l)
    return m - Manifold.extrude(cut, 5).translate([0, 0, RIM + LID - 0.6])

def save(m, path, flip=False):
    if flip:
        m = m.rotate([180, 0, 0]).translate([0, 100, RIM + LID])
    g = m.to_mesh()
    t = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts)
    assert t.is_watertight and t.body_count == 1, (path, t.is_watertight, t.body_count)
    t.export(path)
    print(os.path.basename(path), t.extents.round(1), round(t.volume / 1000, 1), 'cm3,', round(t.volume * 1.27e-3), 'g if solid PETG')

if __name__ == '__main__':
    H = {}
    for b in open(sys.argv[1]).read().split('\n\t(footprint ')[1:]:
        ref = re.search(r'"Reference" "([^"]+)"', b)[1]
        if re.fullmatch(r'H\d', ref):
            H[ref] = tuple(float(v) for v in re.search(r'\n\t\t\(at ([\d.]+) ([\d.]+)', b).groups())
    save(base(H), os.path.join(sys.argv[2], 'enclosure-base.stl'))
    save(lid(), os.path.join(sys.argv[2], 'enclosure-lid.stl'), flip=True)
