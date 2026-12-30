# One-page schematic for EasyEDA: every named net gets a global label, no power flags, own power symbols
import sys,re; from sheets import *
import k
OUT=sys.argv[1]; sh=[s1(),s2(),s3(),s4(),s5()]; OFF=[(0,0),(330,0),(0,234),(330,234),(0,468)]
m=k.Sheet('alarm','Alarm Rescue Board',9,'A0'); R=uid('root'); m.id=R
for s,(dx,dy) in zip(sh,OFF):
    mv=lambda p:(p[0]+dx,p[1]+dy)
    for c in s.syms:
        if c.ref.startswith('#FLG'): continue
        c.x+=dx;c.y+=dy;c.rp=mv(c.rp);c.vp=mv(c.vp);c.p={n:mv(p) for n,p in c.p.items()}
        m.syms.append(c); m.used[c.lid]=1; m.pts+=list(set(c.p.values()))
    m.wires+=[(mv(a),mv(b)) for a,b in s.wires]
    for i in s.items:
        i=list(i)
        if i[0] in('label','glabel'): i[2]+=dx;i[3]+=dy;m.pts.append((i[2],i[3])); i=['glabel',i[1],i[2],i[3],i[4],i[5] if len(i)>5 else 'bidirectional']
        elif i[0]=='box': i[1]+=dx;i[3]+=dx;i[2]+=dy;i[4]+=dy
        else: i[1]+=dx;i[2]+=dy
        m.items.append(tuple(i))
# JP301 is joined on the board. EasyEDA calls two joined nets an error, so here it is one net, wired across
P={c.ref:c for c in m.syms}; m.wires.append((P['JP301'].p['1'],P['JP301'].p['2']))
# EasyEDA wants a pin for every pad, so the plain holes get one that goes nowhere
for c in m.syms:
    if c.lid=='Mechanical:MountingHole':
        c.lid='Mechanical:MountingHole_Pad'; m.used[c.lid]=1; (num,_,_,at,_),=k.P.pins('Mechanical','MountingHole_Pad'); dx,dy=k.tf(float(at[0]),float(at[1]),c.rot,c.mir)
        c.p={num:(round(c.x+dx,3),round(c.y+dy,3))}; m.items.append(('nc',*c.p[num]))
m.used.pop('Mechanical:MountingHole')
# names for nets that have none
if len(sys.argv)>2:
    import json
    P={c.ref:c for c in m.syms}
    for name,(ref,pin) in json.load(open(sys.argv[2])).items():
        x,y=P[ref].p[pin]; m.items.append(('glabel',name,x,y,0,'bidirectional')); m.pts.append((x,y))
t=m.dump(None,R,1,'2026-12-30').replace(f'(path "/{R}/{uid("sheetsym","alarm")}"',f'(path "/{R}"')
# own power symbols for VSYS and +10V6 (they borrowed the +12V drawing)
i=t.index('(symbol "power:+12V"'); d=0; j=i; q=False
while True:
    ch=t[j]
    if ch=='"' and t[j-1]!='\\': q=not q
    if not q: d+=(ch=='(')-(ch==')')
    j+=1
    if d==0: break
blk=t[i:j]; t=t[:i]+'\n\t\t'.join(blk.replace('+12V',n) for n in('VSYS','+10V6'))+t[j:]
def fix(mm): 
    b=mm.group(0); v=re.search(r'\(property "Value" "([^"]*)"',b).group(1); assert v in('VSYS','+10V6'),v; return b.replace('"power:+12V"','"power:%s"'%v)
t=re.sub(r'\(symbol \(lib_id "power:\+12V"\).*?\(property "Value" "[^"]*"',fix,t,flags=re.S); assert '+12V' not in re.sub(r'\(text .*','',t),[x for x in t.split('\n') if '+12V' in x][:3]
t=t.replace('\t(embedded_fonts no)\n)','\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)')
open(OUT+'/alarm.kicad_sch','w').write(t)
