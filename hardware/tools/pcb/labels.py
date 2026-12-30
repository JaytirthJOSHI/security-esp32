"""Print plain words on the board, and move every part number to a spot where it can be read.

Run inside KiCad's Python: python3 labels.py in.kicad_pcb out.kicad_pcb
"""
import os
import sys
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art

mm, to = pcbnew.FromMM, pcbnew.ToMM
SILK = pcbnew.F_SilkS
b = pcbnew.LoadBoard(sys.argv[1])

# x, y, words, letter height, turn. Positions follow pcb/fixed.py.
WORDS = [
    (14.46, 22.0, '-  DC IN  +', 1.2, 0), (30.4, 2.6, '19-20 V DC ONLY', 1.2, 0), (30.4, 4.6, 'NOT 24 V. NOT AC.', 1.2, 0),
    (15.5, 8.75, 'ZIP TIE', 0.8, 0),
    (45.3, 12.4, '- BATT +', 1.1, 0), (60.76, 12.3, '-  SIREN  +', 1.1, 0), (72.46, 12.3, '- STROBE +', 1.1, 0), (86.06, 12.3, '- SPEAKER +', 1.1, 0),
    (46.54, 87.9, 'TAMPER GND', 1.0, 0), (59.54, 87.9, 'IN1  GND', 1.0, 0),
    (74.4, 95.4, 'STATUS', 1.0, 0), (86.2, 95.4, '5V POWER', 1.0, 0),
    (3.6, 67.3, 'ESP32 ANTENNA END', 1.1, 90), (52.5, 67.3, 'ESP32 USB END', 1.0, 90),
    (82, 79.2, 'CC1101 RADIO', 1.1, 0), (82, 81, '3.3 V ONLY', 1.0, 0),
    (24, 89.2, 'JP301 WATCHDOG: CUT = OFF', 0.9, 0),
    (22, 92.6, 'ALARM RESCUE BOARD', 1.3, 0), (22, 94.7, 'DRAFT 3.1  2026-12-30', 0.9, 0),
    (22, 96.4, '12 V SEALED LEAD-ACID ONLY', 0.9, 0), (22, 98, '5 A FUSE IN THE BATTERY WIRE', 0.9, 0),
    (76.5, 66.0, 'VSYS IS NOT 12 V', 0.9, 0), (76.5, 67.6, '19 V WALL, 10-14 V BATT', 0.8, 0),
    (76.5, 63.6, 'JP302 JOINS GDO2-IO25', 0.8, 0),
]
for i, t in enumerate(('5V    3V3', 'SCL    SDA', 'IO25  IO15', 'MISO  SCK', 'GND  MOSI', 'GND   GND', 'VSYS VSYS')):
    WORDS.append((88.6, 56.5 + 2.54 * i, t, 0.85, 0))

WORDS += art.WORDS


def rect(o, grow=0.0):
    q = o.GetBoundingBox() if hasattr(o, 'GetBoundingBox') else o.BBox()
    return to(q.GetLeft()) - grow, to(q.GetTop()) - grow, to(q.GetRight()) + grow, to(q.GetBottom()) + grow


def ink(t, h, turn):
    """The printed letters only. KiCad's own box leaves room above and below them."""
    r, k = rect(t), 0.25 * h
    return (r[0] + k, r[1], r[2] - k, r[3]) if turn else (r[0], r[1] + k, r[2], r[3] - k)


def hit(a, boxes):
    return sum(max(0, min(a[2], c[2]) - max(a[0], c[0])) * max(0, min(a[3], c[3]) - max(a[1], c[1])) for c in boxes)


def set_text(t, h, x, y, turn):
    t.SetTextSize(pcbnew.VECTOR2I(mm(h * 0.95), mm(h)))
    t.SetTextThickness(mm(max(0.15, h * 0.16)))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(turn)
    t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))


# C101's own + sits right beside "- BATT +" and makes it read wrong. Move it to the capacitor's other side.
moved = 0
for g in b.FindFootprintByReference('C101').GraphicalItems():
    r = rect(g)
    if g.GetLayer() == SILK and r[0] > 39 and r[3] < 13.2 and r[2] - r[0] < 1.6:
        g.Move(pcbnew.VECTOR2I(mm(-7.7), mm(0.4)))
        moved += 1
assert moved == 2, moved

# anything printed may not sit on: bare metal, other printing, or the board edge
taken, bodies = [], {}
for f in b.GetFootprints():
    for p in f.Pads():
        taken.append(rect(p, 0.12))
    for g in f.GraphicalItems():
        if g.GetLayer() == SILK and g.GetClass() == 'PCB_SHAPE':
            r = rect(g, 0.08)
            rad, cx, cy = (r[2] - r[0]) / 2, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            if g.GetShape() == pcbnew.SHAPE_T_CIRCLE and rad > 1.5:     # a stack of strips, so the corners stay free
                for k in range(10):
                    y = -1 + (k + 0.5) / 5
                    half = rad * (1 - max(abs(y) - 0.1, 0) ** 2) ** 0.5
                    taken.append((cx - half, cy + (y - 0.1) * rad, cx + half, cy + (y + 0.1) * rad))
            else:
                taken.append(r)
    c = f.GetCourtyard(pcbnew.F_CrtYd)
    bodies[f.GetReference()] = rect(c) if c.OutlineCount() else rect(f)
for t in list(b.GetTracks()):
    if t.GetClass() == 'PCB_VIA' and not t.IsTented(SILK):
        taken.append(rect(t, 0.05))
for d in list(b.GetDrawings()):
    if d.GetClass() in ('PCB_TEXT', 'PCB_SHAPE') and d.GetLayer() == SILK:
        b.Delete(d)

def apart(a, c):
    return (max(a[0] - c[2], c[0] - a[2], 0) ** 2 + max(a[1] - c[3], c[1] - a[3], 0) ** 2) ** 0.5


# the solder pads of each part, to see which part a name seems to belong to
metal = {}
for f in b.GetFootprints():
    q = [rect(p) for p in f.Pads()]
    metal[f.GetReference()] = (min(r[0] for r in q), min(r[1] for r in q), max(r[2] for r in q), max(r[3] for r in q))

bad = []
pictures = [rect(s) for s in art.draw(b, SILK)]
for r in pictures:
    if hit(r, taken) > 0.001:
        bad.append(('artwork', [round(v, 1) for v in r]))
taken += [tuple(v + d for v, d in zip(r, (-.1, -.1, .1, .1))) for r in pictures]
for x, y, words, h, turn in WORDS:
    t = pcbnew.PCB_TEXT(b)
    t.SetText(words)
    t.SetLayer(SILK)
    set_text(t, h, x, y, turn)
    b.Add(t)
    r = ink(t, h, turn)
    if hit(r, taken) > 0.02 or r[0] < 0.4 or r[1] < 0.4 or r[2] > 99.6 or r[3] > 99.6:
        bad.append((words, round(hit(r, taken), 2), [round(v, 1) for v in r]))
    taken.append(tuple(v + d for v, d in zip(r, (-.1, -.1, .1, .1))))
print('words that touch something:', bad)

hidden = []
parts = sorted((f for f in b.GetFootprints()), key=lambda f: (f.GetReference() not in ('Q205', 'Q207'), f.GetReference()[:2] != 'TP', f.GetReference()[0] not in 'DQU', f.GetReference()))
for f in parts:
    t = f.Reference()
    name = f.GetReference()
    if name[0] == 'H':
        t.SetVisible(False)
        continue
    x0, y0, x1, y1 = bodies[name]
    near = lambda r: r[2] > x0 - 6 and r[0] < x1 + 6 and r[3] > y0 - 6 and r[1] < y1 + 6
    others = [r for n, r in bodies.items() if n != name and near(r)]
    close = [r for r in taken if near(r)]
    rivals = [r for n, r in metal.items() if n != name and near(r)]
    best = None
    for h in (0.8,):
        for turn in (0, 90):
            set_text(t, h, 0, 0, turn)
            r = ink(t, h, turn)
            w, v = (r[2] - r[0]) / 2, (r[3] - r[1]) / 2
            ox, oy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            spots = []
            for k in range(0, 13):
                for s in (-1, 1):
                    dx, dy = s * k * ((x1 - x0) / 2 + w) / 12, s * k * ((y1 - y0) / 2 + v) / 12
                    for gap in (0.1, 0.5, 1.0):
                        spots += [(cx + dx, y0 - v - gap), (cx + dx, y1 + v + gap), (x0 - w - gap, cy + dy), (x1 + w + gap, cy + dy)]
            spots.append((cx, cy))
            for x, y in spots:
                a = (x - w, y - v, x + w, y + v)
                if a[0] < 0.4 or a[1] < 0.4 or a[2] > 99.6 or a[3] > 99.6:
                    continue
                wrong = max(0, min(apart(a, metal[name]), apart(a, (x0, y0, x1, y1)) + 0.3) - min((apart(a, r) for r in rivals), default=9))
                cost = 50 * hit(a, close) + 4 * wrong + 1.5 * hit(a, others) + 0.1 * (abs(x - cx) + abs(y - cy)) + (0.1 if turn else 0) + (0.2 if h < 0.8 else 0)
                if best is None or cost < best[0]:
                    best = (cost, h, x - ox, y - oy, turn, hit(a, close) + (wrong > 1))
    _, h, x, y, turn, over = best
    set_text(t, h, x, y, turn)
    t.SetVisible(over < 0.02)
    if over < 0.02:
        taken.append(ink(t, h, turn))
    else:
        hidden.append(name)
print('part numbers hidden for lack of room:', len(hidden), ' '.join(sorted(hidden)))
pcbnew.SaveBoard(sys.argv[2], b)
