import pcbnew,math,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.FromMM; T=pcbnew.ToMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x),mm(y)); gn=b.FindNet('GND')
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetBoundingBox(); pads.append((T(q.GetLeft()),T(q.GetTop()),T(q.GetRight()),T(q.GetBottom()),p.GetNetname(),p))
def segd(x,y,t):
    a,e=t.GetStart(),t.GetEnd(); ax,ay,ex,ey=map(T,(a.x,a.y,e.x,e.y)); d=(ex-ax)**2+(ey-ay)**2; u=0 if d==0 else max(0,min(1,((x-ax)*(ex-ax)+(y-ay)*(ey-ay))/d))
    return math.hypot(x-ax-u*(ex-ax),y-ay-u*(ey-ay))
def tw(t): return T(t.GetWidth(pcbnew.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth())/2
KO=[(0,51,10.5,85)]+[(x-4.6,y-4.6,x+4.6,y+4.6) for x in(4,96) for y in(4,96)]+[(-.9,33.4,8.5,42.8)]
def free(x,y,r,layerF=False,own=None):
    if not(1.2<x<98.8 and 1.2<y<98.8) or any(a<x<c and q<y<d for a,q,c,d in KO): return False
    for x0,y0,x1,y1,n,p in pads:
        if own is not None and n=='GND': continue
        if layerF and not p.IsOnLayer(pcbnew.F_Cu): continue
        if math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))<r+(.22 if n!='GND' else .15): return False
    for t in b.GetTracks():
        if t.GetNetname()=='GND' and (own is not None or t.GetClass()!='PCB_VIA'): continue
        if layerF and t.GetClass()!='PCB_VIA' and t.GetLayer()!=pcbnew.F_Cu: continue
        if segd(x,y,t)<r+tw(t)+(.22 if t.GetNetname()!='GND' else .25): return False
    return True
vias=lambda:[(T(t.GetPosition().x),T(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']
PWR={'U111','U121','C111','C112','C121','C122','C115','C116','C125','C126','C127','C201','C204','D203','C105','C102','C410','C412','C413','C414','C415','C422','C423','Q202'}
add=0; miss=[]
for x0,y0,x1,y1,n,p in list(pads):
    r=p.GetParentFootprint().GetReference()
    if n!='GND' or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD or (r=='U401' and p.GetNumber()=='29'): continue
    px,py=T(p.GetPosition().x),T(p.GetPosition().y); want=2 if r in PWR and min(x1-x0,y1-y0)>1 else 1; lim=1.6 if r in PWR else 2.0
    have=sum(math.hypot(px-a,py-c)<lim+.3 for a,c in vias())
    cand=sorted((math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1)),x,y) for i in range(-32,33) for j in range(-32,33) for x,y in[(px+i*.1,py+j*.1)])
    for d,x,y in cand:
        if have>=want: break
        if d<.4 or d>2.4 or not free(x,y,.3): continue
        cx,cy=min(max(x,x0+.15),x1-.15),min(max(y,y0+.15),y1-.15); L=math.hypot(x-cx,y-cy)
        if not all(free(cx+(x-cx)*k/12,cy+(y-cy)*k/12,.2,True,1) for k in range(13)): continue
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.6)); v.SetNet(gn); b.Add(v)
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(cx,cy)); t.SetEnd(V(x,y)); t.SetWidth(mm(.4)); t.SetLayer(pcbnew.F_Cu); t.SetNet(gn); b.Add(t); have+=1; add+=1
    if have==0: miss.append((r,p.GetNumber()))
print('ground vias added',add,'pads with none close',miss)
m=.35; ko=[(.3,56.6,9.3,78),(.3,52,6,84)]+[(x-3.7,y-3.7,x+3.7,y+3.7) for x in(4,96) for y in(4,96)]+[(.3,33.8,8.1,42.4)]
def ps(r):
    s=pcbnew.SHAPE_POLY_SET(); s.NewOutline()
    for x,y in((r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])): s.Append(mm(x),mm(y))
    return s
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    z.SetLocalClearance(mm(.31)); o=ps((.4,.4,99.6,99.6))
    for a,q,c,d in ko: o.BooleanSubtract(ps((a-m if a>1 else -1,q-m if q>1 else -1,c+m if c<99 else 101,d+m if d<99 else 101)))
    assert o.OutlineCount()==1,o.OutlineCount(); c=o.Outline(0); pts=[(c.CPoint(i).x,c.CPoint(i).y) for i in range(c.PointCount())]; w=z.Outline(); w.RemoveAllContours(); w.NewOutline(); [w.Append(int(x),int(y)) for x,y in pts]
# joints that sit in a corner of the copper: solid instead of spokes
for r,p in(('C401','2'),('J303','1'),('J302','14'),('J301','14'),('C301','2')):
    for q in b.FindFootprintByReference(r).Pads():
        if q.GetNumber()==p: q.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
# the router leaves a few slivers under 0.2 mm
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and T(t.GetWidth())<.2: t.SetWidth(mm(.2))
fill=pcbnew.ZONE_FILLER(b); fill.Fill(b.Zones())
# a ground via that reaches only one of the copper areas is no use
def reach(t):
    return sum(z.HitTestFilledArea(l,t.GetPosition(),mm(.35)) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='GND' for l in(pcbnew.F_Cu,pcbnew.B_Cu) if z.IsOnLayer(l))
ends={(e.x,e.y) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK' for e in(t.GetStart(),t.GetEnd())}
lost=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and (t.GetPosition().x,t.GetPosition().y) not in ends and reach(t)<2]
for t in lost: b.Delete(t)
print('vias removed',len(lost)); fill.Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2],b)
print('saved',flush=True)
