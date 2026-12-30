import pcbnew,math,sys
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM; P={}
for f in b.GetFootprints():
    for p in f.Pads(): P.setdefault((f.GetReference(),p.GetNumber()),[]).append((T(p.GetPosition().x),T(p.GetPosition().y),p.GetNetname(),p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD))
V=[(T(t.GetPosition().x),T(t.GetPosition().y),t.GetNetname()) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
d=lambda a,c:min(math.hypot(x[0]-y[0],x[1]-y[1]) for x in a for y in c)
def D(a,c): return round(d(P[a],P[c]),1)
print('input cap to chip: U111 VIN-C111 %s C112 %s | U121 VIN-C121 %s C122 %s'%(D(('U111','3'),('C111','1')),D(('U111','3'),('C112','1')),D(('U121','3'),('C121','1')),D(('U121','3'),('C122','1'))))
print('U111 gnd-C112 gnd',D(('U111','4'),('C112','2')),'U121',D(('U121','4'),('C122','2')))
print('charger: Q203.3-D203.1',D(('Q203','3'),('D203','1')),'D203-L201',D(('D203','1'),('L201','1')),'Q203.2-C201',D(('Q203','2'),('C201','1')),'C201gnd-D203gnd',D(('C201','2'),('D203','2')))
print('amp supply caps',[ (c,D(('U401',p),(c,'1'))) for p,c in(('28','C413'),('15','C415'),('28','C412'),('15','C414'))])
far=[]
for (r,n),l in P.items():
    for x,y,net,smd in l:
        if net=='GND' and smd:
            q=min(math.hypot(x-a,y-c) for a,c,m in V if m=='GND')
            if q>2.0: far.append((r,n,round(q,1)))
print('GND pads >2 mm from a ground via:',sorted(far,key=lambda t:-t[2]))
J=P[('J303','1')]
print('radio socket distance',{r:round(min(math.hypot(J[0][0]-x,J[0][1]-y) for (a,n),l in P.items() if a==r for x,y,_,_ in l)) for r in('L111','L121','L201','L202','Q203','U401','U111','U121')})
for n in('VBAT_P','VSYS','VIN','+5V','+10V6','CHG_CSP','VCHG','V5_RAW','SIREN_OUT'):
    print(n,'vias',sum(v[2]==n for v in V),end='; ')
print()
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().Seq():
        q=z.GetFilledPolysList(l); print(b.GetLayerName(l),z.GetNetname(),'pieces',q.OutlineCount(),[round(q.Outline(i).Area()/1e12) for i in range(q.OutlineCount())])
