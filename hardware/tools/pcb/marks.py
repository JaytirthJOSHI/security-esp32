"""Where pin 1, + and the stripe of each part belong, for the picture guide. python3 marks.py board.kicad_pcb out.json"""
import json, sys
import pcbnew
to = pcbnew.ToMM
out = []
for f in pcbnew.LoadBoard(sys.argv[1]).GetFootprints():
    r = f.GetReference()
    if not (r[0] in 'DQU' or r in ('C101', 'C104', 'C205') or (r[0] == 'J' and str(f.GetFPIDAsString()).find('TerminalBlock') >= 0)):
        continue
    pads = [dict(n=p.GetNumber(), x=to(p.GetPosition().x), y=to(p.GetPosition().y), w=to(p.GetBoundingBox().GetWidth()), h=to(p.GetBoundingBox().GetHeight())) for p in f.Pads() if p.GetNumber()]
    out.append(dict(ref=r, pads=pads))
json.dump(out, open(sys.argv[2], 'w'))
