"""Make JLCPCB's parts list and placement file, and our own parts list, from the finished board.

Run inside KiCad's Python: python3 make_order_files.py alarm.kicad_pcb netlist.net OUT_DIR
"""
import csv, collections, os, re, sys
import pcbnew
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pcb'))
from net import load

# JLCPCB counts rotation differently from KiCad for these. Read off its previews on 2026-12-30, and the result was seen there too.
# D_DO-15 (D101) must NOT be turned: with 180 the preview showed its stripe on the GND side.
TURN = [(('SOT-23', 'TSOT-23', 'TO-252'), 180), (('SOIC-8', 'TSSOP-28'), 270), (('PinSocket', 'PinHeader'), 90)]
# JLCPCB places these by the middle of the pads. KiCad's own middle point is 0.84 mm nearer the tab.
MIDDLE = ('TO-252',)
key = lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r)))
board, netlist, out = sys.argv[1:4]
parts, _ = load(netlist)
mm = pcbnew.ToMM
pos = {}
for f in pcbnew.LoadBoard(board).GetFootprints():
    pads = list(f.Pads())
    x, y = mm(f.GetPosition().x), mm(f.GetPosition().y)
    if any(p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD for p in pads if p.GetNumber() != '29'):
        xs = [mm(p.GetPosition().x) for p in pads]
        ys = [mm(p.GetPosition().y) for p in pads]
        x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if f.GetFPIDAsString().split(':')[-1].startswith(MIDDLE):
        boxes = [p.GetBoundingBox() for p in pads]
        x = mm(min(q.GetLeft() for q in boxes) + max(q.GetRight() for q in boxes)) / 2
        y = mm(min(q.GetTop() for q in boxes) + max(q.GetBottom() for q in boxes)) / 2
    pos[f.GetReference()] = (round(x, 3), round(-y, 3), 'Top' if f.GetLayer() == pcbnew.F_Cu else 'Bottom', round(f.GetOrientationDegrees()) % 360)
groups, left_out = collections.defaultdict(list), []
for ref, c in parts.items():
    code = c['fields'].get('LCSC') or ''
    if re.fullmatch(r'C\d+', code):
        groups[(code, c['fp'].split(':')[1], c['fields'].get('MPN') or c['value'])].append(ref)
    else:
        left_out.append(ref)
with open(os.path.join(out, 'jlcpcb-bom.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for (code, fp, mpn), refs in sorted(groups.items(), key=lambda t: key(min(t[1], key=key))):
        w.writerow([mpn, ','.join(sorted(refs, key=key)), fp, code])
with open(os.path.join(out, 'jlcpcb-placement.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    fps = {r: k[1] for k, v in groups.items() for r in v}
    for r in sorted(fps, key=key):
        turn = next((a for names, a in TURN if fps[r].startswith(names)), 0)
        x, y, side, rot = pos[r]
        w.writerow([r, f'{x}mm', f'{y}mm', side, (rot + turn) % 360])
ours = collections.defaultdict(list)
for ref, c in parts.items():
    if c['fields'].get('LCSC'):
        ours[(c['value'], c['fields'].get('MPN', ''), c['fields']['LCSC'], c['fields'].get('Assembly', ''), c['fp'])].append(ref)
with open(os.path.join(out, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n', quoting=csv.QUOTE_ALL)
    w.writerow(['Refs', 'Qty', 'Value', 'MPN', 'LCSC', 'Assembly', 'Footprint'])
    for k, refs in sorted(ours.items(), key=lambda t: key(min(t[1], key=key))):
        w.writerow([','.join(sorted(refs, key=key)), len(refs), *k])
print(len(groups), 'kinds,', len(fps), 'parts, left out:', ' '.join(sorted(left_out, key=key)))
