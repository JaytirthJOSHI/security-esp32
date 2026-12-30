import pcbnew,math
b=pcbnew.LoadBoard('../full/alarm.kicad_pcb'); T=pcbnew.ToMM; F=pcbnew.ZONE_CONNECTION_FULL; n=0
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and math.hypot(T(t.GetPosition().x)-28,T(t.GetPosition().y)-58)<.05: b.Delete(t); n+=1
for r,p in(('J302','14'),('J301','14'),('C205','2')):
    for q in b.FindFootprintByReference(r).Pads():
        if q.GetNumber()==p: q.SetLocalZoneConnection(F); n+=1
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard('../full/new.kicad_pcb',b); print('changed',n,flush=True)
