import pcbnew,sys,re; sys.path.insert(0,'../pcb'); from net import load
C,N=load('net.net'); mm=pcbnew.FromMM; pn={(r,p):n for n,l in N.items() if not n.startswith('unconn') for r,p in l}
b=pcbnew.LoadBoard('../../alarm.kicad_pcb'); ren={}
for f in b.GetFootprints():
    for p in f.Pads():
        n=pn.get((f.GetReference(),p.GetNumber())); o=p.GetNetname()
        if n: assert ren.setdefault(o,n)==n,(o,n)
        elif o: assert o.startswith('unconn'),o; p.SetNetCode(0)
assert len(set(ren.values()))==len(ren)-1 # JP301 joins two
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
V=lambda x,y:pcbnew.VECTOR2I(int(x),int(y))
# JP301: a plain track across it instead of a loose copper shape, which EasyEDA reports. Same copper, still cut the same way
j=b.FindFootprintByReference('JP301'); cu=[s for s in j.GraphicalItems() if s.GetLayer()==pcbnew.F_Cu]; assert len(cu)==1
j.Remove(cu[0]); q=[p for p in j.Pads()]; assert len(q)==2 and q[0].GetNetname()==q[1].GetNetname()!=''
t=pcbnew.PCB_TRACK(b); t.SetStart(q[0].GetPosition()); t.SetEnd(q[1].GetPosition()); t.SetWidth(mm(.6)); t.SetLayer(pcbnew.F_Cu); t.SetNet(q[0].GetNet()); b.Add(t)
# EasyEDA wants 10 mil between copper and a hole. The zip-tie holes had 9.9
for r in('H5','H6'):
    for p in b.FindFootprintByReference(r).Pads(): p.SetLocalClearance(mm(.35))
# U401's cooling pad: EasyEDA puts solder paste on every whole pad, 4 times too much here. So the four paste windows
# become the pads, and tracks make the big copper area under them
u=b.FindFootprintByReference('U401'); P=list(u.Pads()); big=[p for p in P if p.GetNumber()=='29' and p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu)]
win=[p for p in P if p.GetNumber()=='' and p.IsOnLayer(pcbnew.F_Paste)]; msk=[p for p in P if p.GetNumber()=='' and not p.IsOnLayer(pcbnew.F_Paste)]
assert (len(big),len(win),len(msk))==(1,4,1); q=big[0].GetBoundingBox(); gn=big[0].GetNet(); c=big[0].GetPosition(); assert abs(q.GetWidth()-mm(3.4))<9 and abs(q.GetHeight()-mm(9.7))<9
ls=pcbnew.LSET(); [ls.AddLayer(l) for l in(pcbnew.F_Cu,pcbnew.F_Paste,pcbnew.F_Mask)]
for p in win: p.SetNumber('29'); p.SetLayerSet(ls); p.SetNet(gn); p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for p in big+msk: u.Delete(p)
for i in range(-2,3):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(c.x+i*mm(.6),c.y-mm(4.35))); t.SetEnd(V(c.x+i*mm(.6),c.y+mm(4.35))); t.SetWidth(mm(1)); t.SetLayer(pcbnew.F_Cu); t.SetNet(gn); b.Add(t)
# EasyEDA measures the space between parts from the courtyard. KiCad has checked that already, with room to spare,
# so here the outline is the real size of the part: its body and its pads
box=lambda x:(x.GetLeft(),x.GetTop(),x.GetRight(),x.GetBottom()); h=mm(.025); todo=[]
for f in b.GetFootprints():
    assert f.GetOrientationDegrees()%90==0; gi=[s for s in f.GraphicalItems() if s.GetClass()=='PCB_SHAPE']
    B=[box(p.GetBoundingBox()) for p in f.Pads()]+[box(s.GetBoundingBox()) for s in gi if s.GetLayer()==pcbnew.F_Fab]
    todo.append((f,[s for s in gi if s.GetLayer() in(pcbnew.F_CrtYd,pcbnew.Cmts_User)],[k(x[n] for x in B) for n,k in enumerate((min,min,max,max))]))
for f,old,B in todo:
    for s in old: f.Delete(s)
    s=pcbnew.PCB_SHAPE(f,pcbnew.SHAPE_T_RECT); s.SetStart(V(B[0]+h,B[1]+h)); s.SetEnd(V(B[2]-h,B[3]-h)); s.SetWidth(mm(.05)); s.SetLayer(pcbnew.F_CrtYd); f.Add(s)
# KiCad crashes if it fills copper right after pads were deleted, so save and load first
pcbnew.SaveBoard('alarm.kicad_pcb',b); b=pcbnew.LoadBoard('alarm.kicad_pcb')
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard('alarm.kicad_pcb',b); print('nets renamed',sum(a!=c for a,c in ren.items()),'of',len(ren))
