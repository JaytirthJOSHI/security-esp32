import pcbnew,sys,re; mm=pcbnew.FromMM; T=pcbnew.ToMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x),mm(y))
src,ses,out=sys.argv[1:4]
b=pcbnew.LoadBoard(src); print('ses',pcbnew.ImportSpecctraSES(b,ses))
def zone(net,layer,pts,pr,clr=.2,full=True):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(net)); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.25)); z.SetAssignedPriority(pr); z.SetZoneName(net)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if full else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.6))
    o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(mm(x),mm(y))
    b.Add(z)
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
F=pcbnew.F_Cu
zone('GND',F,R(.4,.4,99.6,99.6),0,.25,False)
exec(open('zones.py').read())
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out,b)
tr=[t for t in b.GetTracks()]; print('tracks',sum(t.GetClass()=='PCB_TRACK' for t in tr),'vias',sum(t.GetClass()=='PCB_VIA' for t in tr))
