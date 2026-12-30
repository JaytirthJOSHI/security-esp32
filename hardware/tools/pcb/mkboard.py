import pcbnew,sys,os; sys.path.insert(0,'.')
from net import load
C,N=load(); mm=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x),mm(y))
pl={l.split()[0]:[float(v) for v in l.split()[1:]] for l in open(sys.argv[1])}
out=sys.argv[2]; os.system('python3 mkpro.py %s.kicad_pro'%out)
b=pcbnew.NewBoard(out+'.kicad_pcb'); 
nets={}
for n in N:
    ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); nets[n]=ni
pn={(r,p):n for n,l in N.items() for r,p in l}
for r,c in C.items():
    lib,n=c['fp'].split(':'); f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/%s.pretty'%lib,n); f.SetFPID(pcbnew.LIB_ID(lib,n)); f.SetReference(r); f.SetValue(c['value'])
    f.SetPath(pcbnew.KIID_PATH(c['path']))
    for k in('LCSC','MPN','Assembly'):
        if c['fields'].get(k): f.SetField(k,c['fields'][k]); q=f.GetFieldByName(k); q.SetVisible(False)
    b.Add(f); x,y,a=pl[r]; f.SetPosition(V(x,y)); f.SetOrientationDegrees(a)
    for p in f.Pads():
        k=(r,p.GetNumber())
        if k in pn: p.SetNet(nets[pn[k]])
    if 'TerminalBlock' in n:
        for p in f.Pads(): p.SetDrillSize(V(1.4,1.4))
R=2
def seg(a,c):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
def arc(a,m,c):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_ARC); s.SetArcGeometry(V(*a),V(*m),V(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
k=R*(1-2**-.5)
seg((R,0),(100-R,0)); seg((100,R),(100,100-R)); seg((100-R,100),(R,100)); seg((0,100-R),(0,R))
arc((0,R),(k,k),(R,0)); arc((100-R,0),(100-k,k),(100,R)); arc((100,100-R),(100-k,100-k),(100-R,100)); arc((R,100),(k,100-k),(0,100-R))
def poly(z,pts):
    o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(mm(x),mm(y))
def rect(x0,y0,x1,y1): return[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def keep(pts,name,tracks=True):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls); z.SetZoneName(name)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True) if hasattr(z,'SetDoNotAllowCopperPour') else z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); poly(z,pts); b.Add(z)
keep(rect(0.3,56.6,9.3,78),'Wi-Fi antenna: no copper'); keep(rect(0.3,52,6,84),'Wi-Fi antenna edge')
for x in(4,96):
    for y in(4,96): keep(rect(x-3.7,y-3.7,x+3.7,y+3.7),'Screw head')
import math; keep([(3.8+4.3*math.cos(math.pi*k/12),38.1+4.3*math.sin(math.pi*k/12)) for k in range(24)],'Screw head')
def gnd(layer):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets['GND']); z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.6)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); poly(z,rect(.4,.4,99.6,99.6)); b.Add(z)
gnd(pcbnew.B_Cu)
if len(sys.argv)>3: gnd(pcbnew.F_Cu)
pcbnew.SaveBoard(out+'.kicad_pcb',b); 
b=pcbnew.LoadBoard(out+'.kicad_pcb')
print('class VSYS',b.FindNet('VSYS').GetNetClassName(),'+10V6',b.FindNet('+10V6').GetNetClassName(),'dsn',pcbnew.ExportSpecctraDSN(b,out+'.dsn'))
