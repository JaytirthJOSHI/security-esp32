import pcbnew,sys,re; sys.path.insert(0,'../pcb'); from net import load
C,N=load('net.net'); mm=pcbnew.FromMM; pn={(r,p):n for n,l in N.items() if not n.startswith('unconn') for r,p in l}
b=pcbnew.LoadBoard('../full/alarm.kicad_pcb'); ren={}
for f in b.GetFootprints():
    for p in f.Pads():
        n=pn.get((f.GetReference(),p.GetNumber())); o=p.GetNetname()
        if n: assert ren.setdefault(o,n)==n,(o,n)
        elif o: assert o.startswith('unconn'),o; p.SetNetCode(0)
assert len(set(ren.values()))==len(ren)
new={}
for n in ren.values():
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n))
for f in b.GetFootprints():
    r=f.GetReference(); f.SetPath(pcbnew.KIID_PATH(C[r]['path']))
    for p in f.Pads():
        if p.GetNetCode(): p.SetNet(b.FindNet(ren[p.GetNetname()]))
for t in list(b.GetTracks()): t.SetNet(b.FindNet(ren[t.GetNetname()]))
for z in b.Zones():
    if not z.GetIsRuleArea(): z.SetNet(b.FindNet('GND')); z.SetLocalClearance(mm(.31))
for r,p in(('C401','2'),('J303','1')):
    for q in b.FindFootprintByReference(r).Pads():
        if q.GetNumber()==p: q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
b.RemoveUnusedNets(None) if hasattr(b,'RemoveUnusedNets') else None
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard('alarm.kicad_pcb',b); print('nets renamed',sum(a!=c for a,c in ren.items()),'of',len(ren))
