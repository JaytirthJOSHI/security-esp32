"""The artwork on the front: an owl on night watch, stripes beside the name, a note under the ESP32.

Ink only. It touches no copper. labels.py calls draw() and checks that no ink lands on bare metal or other printing.
Plain lines, circles and filled shapes only, so it survives the import into EasyEDA.
"""
import math
import pcbnew

mm = pcbnew.FromMM
P = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))

# Hidden by the ESP32 board. If you can see it, the battery is not being charged either.
NOTE = [(19.3, 59.4 + 1.9 * i, t, 1.0, 0) for i, t in enumerate(('IF YOU CAN', 'READ THIS,', 'PLUG THE ESP32', 'BACK IN'))]
WORDS = NOTE + [(61.1, 75.6, 'ON WATCH', 1.2, 0)]


def draw(b, layer):
    made = []

    def add(kind, width, fill=False):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(kind)
        s.SetLayer(layer)
        s.SetWidth(mm(width))
        s.SetFilled(fill)
        b.Add(s)
        made.append(s)
        return s

    def line(pts, w=0.25):
        for p, q in zip(pts, pts[1:]):
            s = add(pcbnew.SHAPE_T_SEGMENT, w)
            s.SetStart(P(*p))
            s.SetEnd(P(*q))

    def ring(x, y, r, w):
        s = add(pcbnew.SHAPE_T_CIRCLE, w)
        s.SetCenter(P(x, y))
        s.SetEnd(P(x + r, y))

    def dot(x, y, r):
        s = add(pcbnew.SHAPE_T_CIRCLE, 0, True)
        s.SetCenter(P(x, y))
        s.SetEnd(P(x + r, y))

    def solid(pts):
        s = add(pcbnew.SHAPE_T_POLY, 0, True)
        s.SetPolyPoints([P(*p) for p in pts])

    def curve(f, a, z, n, w=0.25):
        line([f(a + (z - a) * i / n) for i in range(n + 1)], w)

    cx = 61.1
    for m in (-1, 1):
        X = lambda d, m=m: cx + m * d
        # ear, head and body
        line([(X(0), 56.3), (X(2.2), 56.0), (X(4.7), 54.3), (X(4.9), 57.0)], 0.3)
        curve(lambda t, X=X: (X(4.9 + 0.65 * math.sin(math.pi * t)), 57.0 + 7.5 * t), 0, 1, 12, 0.3)
        curve(lambda t, X=X: (X(4.9 * math.cos(t)), 64.5 + 5.6 * math.sin(t)), 0, math.pi / 2, 14, 0.3)
        # eye: a thick ring with a dark pupil and a glint, and a wave around it
        ring(X(2.25), 58.9, 1.15, 0.8)
        ring(X(2.25), 58.9, 1.95, 0.2)
        dot(X(2.25) + 0.25, 58.65, 0.22)
        # wing, with feathers
        curve(lambda t, X=X: (X(4.6 - 1.35 * math.sin(math.pi * t)), 62.2 + 5.6 * t), 0, 1, 10)
        for y, d in ((63.6, 3.95), (65.0, 3.65), (66.4, 3.85)):
            line([(X(d), y), (X(d + 0.55), y + 0.5), (X(5.0 if y < 66 else 4.7), y)], 0.2)
        # feet
        for d in (1.0, 1.6, 2.2):
            line([(X(d), 70.3), (X(d), 71.5)], 0.35)
    solid([(cx - 0.55, 60.1), (cx + 0.55, 60.1), (cx, 61.5)])
    # chest: a keyhole in a shield
    line([(cx, 62.5), (cx + 1.0, 63.0), (cx + 2.2, 63.1), (cx + 2.1, 65.6), (cx + 1.3, 67.2), (cx, 68.4),
          (cx - 1.3, 67.2), (cx - 2.1, 65.6), (cx - 2.2, 63.1), (cx - 1.0, 63.0), (cx, 62.5)], 0.25)
    dot(cx, 64.7, 0.62)
    solid([(cx - 0.25, 64.9), (cx + 0.25, 64.9), (cx + 0.55, 66.7), (cx - 0.55, 66.7)])
    # the branch is a circuit trace
    line([(55.4, 72.9), (56.5, 71.8), (65.7, 71.8), (66.8, 72.9)], 0.45)
    ring(55.0, 73.3, 0.45, 0.25)
    ring(67.2, 73.3, 0.45, 0.25)
    # warning stripes on both sides of the name
    for x0, n in ((7.3, 3), (33.1, 3)):
        for i in range(n):
            x = x0 + 1.2 * i
            solid([(x, 93.3), (x + 0.6, 93.3), (x + 1.2, 91.9), (x + 0.6, 91.9)])
    return made
