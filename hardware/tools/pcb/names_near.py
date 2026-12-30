"""Which printed part numbers sit closer to another part than to their own? Run: python3 names_near.py board.kicad_pcb"""
import sys
import pcbnew
to = pcbnew.ToMM
b = pcbnew.LoadBoard(sys.argv[1])
def box(q): return to(q.GetLeft()), to(q.GetTop()), to(q.GetRight()), to(q.GetBottom())
def gap(a, c): return (max(a[0]-c[2], c[0]-a[2], 0)**2 + max(a[1]-c[3], c[1]-a[3], 0)**2)**.5
body = {}
for f in b.GetFootprints():
    r = None
    for p in f.Pads():
        q = box(p.GetBoundingBox()); r = q if r is None else (min(r[0],q[0]),min(r[1],q[1]),max(r[2],q[2]),max(r[3],q[3]))
    body[f.GetReference()] = r
n = 0
for f in b.GetFootprints():
    t = f.Reference(); name = f.GetReference()
    if not t.IsVisible(): continue
    a = box(t.GetBoundingBox()); h = 0.2*(a[3]-a[1]) if t.GetTextAngleDegrees()==0 else 0
    a = (a[0], a[1]+h, a[2], a[3]-h)
    own = gap(a, body[name]); other = min((gap(a, r), k) for k, r in body.items() if k != name)
    if other[0] < own - 0.3: n += 1; print(name, 'own %.1f mm,' % own, other[1], '%.1f mm' % other[0])
print(n, 'names nearer to another part')
