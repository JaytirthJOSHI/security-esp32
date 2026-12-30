# 1) amplifier cooling holes: 0.2 -> 0.3 mm drill
for p in b.FindFootprintByReference('U401').Pads():
    if p.GetNumber()=='29' and p.GetDrillSize().x and p.GetDrillSize().x<mm(.3):
        p.SetDrillSize(V(.3,.3)); s=p.GetSize(); p.SetSize(V(max(T(s.x),.56),max(T(s.y),.56)))
# 2) smaller part labels, kept on the board
for f in b.GetFootprints():
    r=f.Reference(); r.SetTextSize(V(.8,.8)); r.SetTextThickness(mm(.12))
    if f.GetReference()[0]=='H': r.SetVisible(False)
# 3) ground stitching vias on a 5 mm grid wherever there is clear room
import math
gn=b.FindNet('GND'); objs=[]
for f in b.GetFootprints():
    for p in f.Pads():
        q=p.GetBoundingBox(); objs.append((T(q.GetLeft()),T(q.GetTop()),T(q.GetRight()),T(q.GetBottom()),.35))
def free(x,y,r=.3):
    for x0,y0,x1,y1,c in objs:
        if math.hypot(max(x0-x,0,x-x1),max(y0-y,0,y-y1))<r+c: return False
    for t in b.GetTracks():
        a,e=t.GetStart(),t.GetEnd(); ax,ay,ex,ey=map(T,(a.x,a.y,e.x,e.y)); d=(ex-ax)**2+(ey-ay)**2; u=0 if d==0 else max(0,min(1,((x-ax)*(ex-ax)+(y-ay)*(ey-ay))/d))
        w=T(t.GetWidth(pcbnew.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth())/2
        if math.hypot(x-ax-u*(ex-ax),y-ay-u*(ey-ay))<r+w+.3: return False
    return True
new=0
for i in range(0,49):
    for j in range(0,49):
        x,y=2+2*i,2+2*j
        if (x<10.5 and 51<y<85) or (x<9.1 and 33.6<y<42.8) or ((x<8.6 or x>91.4) and (y<8.6 or y>91.4)): continue
        near=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and math.hypot(T(t.GetPosition().x)-x,T(t.GetPosition().y)-y)<4.5]
        if near or not free(x,y): continue
        v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetDrill(mm(.3)); v.SetWidth(mm(.6)); v.SetNet(gn); b.Add(v); new+=1
print('stitching vias',new)
