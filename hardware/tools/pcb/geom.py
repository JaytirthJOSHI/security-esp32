import pcbnew,sys; sys.path.insert(0,'.')
from net import load; from fixed import F,REG,P
C,N=load(); T=pcbnew.ToMM; pn={}
for n,l in N.items():
    for r,p in l: pn[(r,p)]=n
ids={n:i for i,n in enumerate(N)}; o=open('geom.txt','w'); miss=[r for r in F if r not in C]; print('unknown refs',miss)
lines=[]
for r,c in C.items():
    lib,n=c['fp'].split(':'); f=pcbnew.FootprintLoad('/usr/share/kicad/footprints/%s.pretty'%lib,n); b=f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    bb=[T(b.GetLeft()),T(b.GetTop()),T(b.GetRight()),T(b.GetBottom())]
    if 'MF-RG300' in n: bb=[-3.3,-1.1,8.4,2.3]
    if r[0]=='H': bb=[-4,-4,4,4] if r in('H1','H2','H3','H4') else [-2.6,-2.6,2.6,2.6]
    pads=[(T(p.GetPosition().x),T(p.GetPosition().y),ids[pn[(r,p.GetNumber())]]) for p in f.Pads() if (r,p.GetNumber()) in pn]
    fx=F.get(r); g=REG.get(r,P)
    lines.append(' '.join(map(str,[r,int(fx is not None),*(fx or (0,0,0)),*bb,*g,len(pads)]+[v for p in pads for v in p])))
o.write('%d %d %d\n'%(len(lines),len(ids),ids['GND'])+'\n'.join(lines)+'\n'); print(len(lines),'parts',sum(r not in F for r in C),'to place')
