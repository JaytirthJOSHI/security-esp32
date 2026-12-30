import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,uuid,re
sys.path.insert(0,ROOT)
import pins as P, os
os.chdir(ROOT)
U=1.27
HAND=('_THT','PinSocket','PinHeader','TerminalBlock','BarrelJack','Fuse_Bourns')
NS=uuid.UUID('6f1c2a52-0d3e-4c2c-9a39-1f2b7e5f0a11')
def uid(*a): return str(uuid.uuid5(NS,'/'.join(map(str,a))))
def q(s): return '"'+str(s).replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def ser(x,ind=1):
    if not isinstance(x,list): return x
    if all(not isinstance(y,list) for y in x): return '('+' '.join(x)+')'
    out='('+' '.join(y for y in x if not isinstance(y,list))
    for y in x:
        if isinstance(y,list): out+='\n'+'\t'*ind+ser(y,ind+1)
    return out+')'
import copy
def libsym(lid):
    l,s=lid.split(':'); L=P.lib(l); x=copy.deepcopy(L[s]); e=P.g(x,'extends')
    if e:
        par=e[0][1].strip('"'); b=copy.deepcopy(L[par])
        props={p[1]:p for p in P.g(x,'property')}
        nb=[]
        for y in b:
            if isinstance(y,list) and y[0]=='property' and y[1] in props: nb.append(props.pop(y[1]))
            else: nb.append(y)
        i=max(i for i,y in enumerate(nb) if isinstance(y,list) and y[0]=='property')
        nb[i+1:i+1]=list(props.values())
        for y in nb:
            if isinstance(y,list) and y[0]=='symbol': y[1]=y[1].replace('"'+par+'_','"'+s+'_')
        x=nb
    x[1]=q(lid)
    return x
def tf(px,py,rot,mir):
    x,y=px/U,-py/U
    for _ in range((rot//90)%4): x,y=y,-x
    if mir=='y': x=-x
    if mir=='x': y=-y
    return x,y
class Sym: pass
class Sheet:
    def __init__(s,name,title,num,paper='A3'):
        s.name,s.title,s.num,s.paper=name,title,num,paper
        s.ox=s.oy=0;s.syms=[];s.wires=[];s.items=[];s.used={};s.pts=[];s.npwr=0
        s.id=uid('sheet',name)
    def place(s,lid,ref,val,x,y,rot=0,mir=None,fp='',lcsc='',mpn='',ds='',rp=None,vp=None,dnp=False,just=None,hideval=False):
        x+=s.ox;y+=s.oy
        rp=rp and (rp[0]+s.ox,rp[1]+s.oy);vp=vp and (vp[0]+s.ox,vp[1]+s.oy)
        o=Sym();o.__dict__.update(lid=lid,ref=ref,val=val,x=x,y=y,rot=rot,mir=mir,lcsc=lcsc,mpn=mpn,ds=ds,dnp=dnp,hideval=hideval)
        o.asm=''
        s.used[lid]=1
        l,n=lid.split(':'); o.p={}
        for num,nm,ty,at,u in P.pins(l,n):
            dx,dy=tf(float(at[0]),float(at[1]),rot,mir); o.p[num]=(round(x+dx,3),round(y+dy,3))
        o.nc=[num for num,nm,ty,at,u in P.pins(l,n) if ty=='no_connect']
        if not fp:
            f=[p[2].strip('"') for p in P.g(P.lib(l)[n],'property') if p[1]=='"Footprint"']; fp=f[0] if f else ''
        o.fp=fp
        ys=[v[1] for v in o.p.values()] or [y]; xs=[v[0] for v in o.p.values()] or [x]
        vert=len(set(xs))==1 and len(o.p)==2
        if rp is None:
            if vert: rp,vp=(x+2,y-1),(x+2,y+1); just=just or 'left'
            elif len(o.p)==2: rp,vp=(x,min(ys)-3),(x,max(ys)+3)
            else: rp,vp=(x+3,min(ys)-1.5),(x+3,min(ys)-0.2)
        o.rp,o.vp,o.just=rp,vp,just
        s.syms.append(o); s.pts+=[p for p in set(o.p.values())]
        return o
    def pwr(s,net,x,y,rot=0):
        lid={'GND':'power:GND','+3V3':'power:+3V3','VBUS':'power:VBUS','VSYS':'power:+12V','+10V6':'power:+12V','+5V':'power:+5V','FLAG':'power:PWR_FLAG'}[net]
        s.npwr+=1
        ref=('#FLG' if net=='FLAG' else '#PWR')+f'{s.num}{s.npwr:02d}'
        up={'GND':3.2}.get(net,-2.9)
        if rot==180: up=-up
        return s.place(lid,ref,net if net!='FLAG' else 'PWR_FLAG',x,y,rot,rp=(x,y+up),vp=(x,y+up),hideval=False)
    def wire(s,*pts):
        for a,b in zip(pts,pts[1:]):
            assert a[0]==b[0] or a[1]==b[1],(s.name,a,b)
            o=lambda p:(p[0]+s.ox,p[1]+s.oy)
            if a!=b: s.wires.append((o(a),o(b)))
    def label(s,n,x,y,rot=0,just=None):
        x+=s.ox;y+=s.oy;s.items.append(('label',n,x,y,rot)); s.pts.append((x,y))
    def glabel(s,n,x,y,rot=0,shape='bidirectional'):
        x+=s.ox;y+=s.oy;s.items.append(('glabel',n,x,y,rot,shape)); s.pts.append((x,y))
    def nc(s,x,y): s.items.append(('nc',x+s.ox,y+s.oy))
    def text(s,x,y,t,size=1.6,bold=False): s.items.append(('text',x+s.ox,y+s.oy,t,size,bold))
    def box(s,x1,y1,x2,y2,title=None):
        s.items.append(('box',x1+s.ox,y1+s.oy,x2+s.ox,y2+s.oy))
        if title: s.text(x1+1.5,y1+2.6,title,2.2,True)
    def tp(s,ref,net,x,y,rot=0): return s.place('Connector:TestPoint',ref,net,x,y,rot,fp='TestPoint:TestPoint_Pad_D1.5mm',rp=(x+1.5,y-3.5),vp=(x+1.5,y-2),just='left')
    def junctions(s):
        J=set(); cand=set(s.pts)|{p for w in s.wires for p in w}
        pinpts=[p for o in s.syms for p in set(o.p.values())]
        for p in cand:
            n=0
            for a,b in s.wires:
                if p in(a,b): n+=1
                elif (a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0])): n+=2
            n+=pinpts.count(p)
            if n>=3: J.add(p)
        return J
    def dump(s,root,rootid,npages,date):
        mm=lambda v:f'{v*U:.4f}'.rstrip('0').rstrip('.')
        o=['(kicad_sch','\t(version 20250114)','\t(generator "eeschema")','\t(generator_version "9.0")',f'\t(uuid "{s.id}")',f'\t(paper "{s.paper}")',
         f'\t(title_block (title {q(s.title)}) (date "{date}") (rev "draft 3") (company "Alarm Rescue Board") (comment 1 "Draft: not built or tested. See docs/design-notes.md for unverified items."))','\t(lib_symbols']
        for l in s.used: o.append('\t\t'+ser(libsym(l),3))
        o.append('\t)')
        for x,y in sorted(s.junctions()): o.append(f'\t(junction (at {mm(x)} {mm(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid(s.name,"j",x,y)}"))')
        W=[]
        for a,b in s.wires:
            on=[p for p in s.junctions() if (a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))]
            ch=[a]+sorted(on,key=lambda p:abs(p[0]-a[0])+abs(p[1]-a[1]))+[b]
            W+=[w for w in zip(ch,ch[1:]) if w not in W and w[::-1] not in W]
        for i,(a,b) in enumerate(W): o.append(f'\t(wire (pts (xy {mm(a[0])} {mm(a[1])}) (xy {mm(b[0])} {mm(b[1])})) (stroke (width 0) (type default)) (uuid "{uid(s.name,"w",i)}"))')
        for i,it in enumerate(s.items):
            u=uid(s.name,'i',i)
            if it[0]=='label': o.append(f'\t(label {q(it[1])} (at {mm(it[2])} {mm(it[3])} {it[4]}) (effects (font (size 1.27 1.27)) (justify {"right" if it[4]==180 else "left"} bottom)) (uuid "{u}"))')
            if it[0]=='glabel':
                j='right' if it[4] in(180,270) else 'left'
                o.append(f'\t(global_label {q(it[1])} (shape {it[5]}) (at {mm(it[2])} {mm(it[3])} {it[4]}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{u}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {mm(it[2])} {mm(it[3])} 0) (effects (font (size 1.27 1.27)) (hide yes))))')
            if it[0]=='nc': o.append(f'\t(no_connect (at {mm(it[1])} {mm(it[2])}) (uuid "{u}"))')
            if it[0]=='text': o.append(f'\t(text {q(it[3])} (exclude_from_sim no) (at {mm(it[1])} {mm(it[2])} 0) (effects (font (size {it[4]} {it[4]}){" (bold yes)" if it[5] else ""}) (justify left {"top" if not it[5] else "bottom"})) (uuid "{u}"))')
            if it[0]=='box': o.append(f'\t(rectangle (start {mm(it[1])} {mm(it[2])}) (end {mm(it[3])} {mm(it[4])}) (stroke (width 0.15) (type dash) (color 120 120 120 1)) (fill (type none)) (uuid "{u}"))')
        for c in s.syms:
            pw=c.ref.startswith('#'); u=uid(s.name,c.ref)
            fa=90 if c.rot%180 else 0
            def prop(n,v,pos,hide,just=None):
                j=just
                if j and c.rot==180: j='right'
                if j and c.rot==90: j={'left':'right','right':'left'}[j]
                if j and c.mir=='y': j={'left':'right','right':'left'}[j]
                js=f' (justify {j})' if j else ''
                return f'\t\t(property {q(n)} {q(v)} (at {mm(pos[0])} {mm(pos[1])} {fa}) (effects (font (size 1.27 1.27)){js}{" (hide yes)" if hide else ""}))'
            m=f' (mirror {c.mir})' if c.mir else ''
            o.append(f'\t(symbol (lib_id "{c.lid}") (at {mm(c.x)} {mm(c.y)} {c.rot}){m} (unit 1) (exclude_from_sim no) (in_bom {"no" if pw or "TestPoint" in c.lid or "SolderJumper" in c.lid or "MountingHole" in c.lid else "yes"}) (on_board yes) (dnp {"yes" if c.dnp else "no"}) (uuid "{u}")')
            o.append(prop('Reference',c.ref,c.rp,pw,c.just)); o.append(prop('Value',c.val,c.vp,c.hideval,c.just))
            o.append(prop('Footprint',c.fp,(c.x,c.y),True)); o.append(prop('Datasheet',c.ds or '~',(c.x,c.y),True)); o.append(prop('Description','',(c.x,c.y),True))
            if not pw: o.append(prop('LCSC',c.lcsc,(c.x,c.y),True)); o.append(prop('MPN',c.mpn,(c.x,c.y),True)); o.append(prop('Assembly','Through-hole' if any(t in c.fp for t in HAND) else 'Surface-mount',(c.x,c.y),True))
            for n in c.p: o.append(f'\t\t(pin "{n}" (uuid "{uid(s.name,c.ref,"p",n)}"))')
            o.append(f'\t\t(instances (project "alarm" (path "/{rootid}/{uid("sheetsym",s.name)}" (reference "{c.ref}") (unit 1)))))')
        o.append('\t(embedded_fonts no)\n)')
        return '\n'.join(o)+'\n'
