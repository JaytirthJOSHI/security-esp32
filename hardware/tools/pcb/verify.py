import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# final check of both boards against the original schematic: nets, values, part numbers
import sys,os; sys.path.insert(0,(ROOT+'/pcb')); os.chdir(ROOT); from net import parse,g,load
C,N=load(); a={frozenset(v) for k,v in N.items() if not k.startswith('unconn')}; bad=0
# in the EasyEDA version JP301 is one net, on purpose
J=[v for v in a if v&{('JP301','1'),('JP301','2')}]; assert len(J)==2; e=(a-set(J))|{J[0]|J[1]}
for fn in('../alarm.kicad_pcb','eda/alarm.kicad_pcb'):
    b=parse(fn); M={}; vd=[]
    for f in g(b,'footprint'):
        P={p[1]:p[2] for p in g(f,'property')}; r=P['Reference']; vd+= [r] if P['Value']!=C[r]['value'] or (P.get('LCSC') or '')!=(C[r]['fields'].get('LCSC') or '') else []
        for p in g(f,'pad'):
            n=g(p,'net')
            if n and n[0][-1] and not n[0][-1].startswith('unconn'): M.setdefault(n[0][-1],set()).add((r,p[1]))
    d=(e if fn[:3]=='eda' else a)^{frozenset(v) for v in M.values()}; print(fn,'parts',len(g(b,'footprint')),'nets',len(M),'net differences',len(d),'value differences',len(vd)); bad+=len(d)+len(vd)
C1,N1=load('eda/net.net'); d={frozenset(v) for k,v in N1.items() if not k.startswith('unconn')}^e; vd=[r for r in C if C1[r]['value']!=C[r]['value']]; print('EasyEDA schematic: net differences',len(d),'value differences',len(vd)); sys.exit(bool(bad or d or vd))
