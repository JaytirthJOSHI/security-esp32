import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# EasyEDA version only: one footprint name per (footprint, value), in both the schematic and the board
import re,sys,collections; sys.path.insert(0,(ROOT+'/pcb'))
import os; os.chdir((ROOT+'/eda'))
from net import load
C,_=load(); by=collections.defaultdict(set)
for c in C.values(): by[c['fp']].add((c['value'],c['fields'].get('LCSC') or ''))
def nm(r):
    c=C[r]; return c['fp'] if len(by[c['fp']])==1 else c['fp']+'__'+re.sub(r'[^A-Za-z0-9.]+','_',c['value']).strip('_')
names=collections.defaultdict(set)
for r,c in C.items(): names[nm(r)].add((c['fp'],c['value'],c['fields'].get('LCSC') or ''))
assert all(len(v)==1 for v in names.values()),[(k,v) for k,v in names.items() if len(v)>1]
t=open('alarm.kicad_pcb').read(); parts=re.split(r'(?=\n\t\(footprint ")',t); n=0
for i,p in enumerate(parts):
    m=re.match(r'\n\t\(footprint "([^"]+)"',p)
    if not m: continue
    r=re.search(r'\(property "Reference" "([^"]+)"',p).group(1); assert m.group(1)==C[r]['fp']; parts[i]=p.replace('"%s"'%m.group(1),'"%s"'%nm(r),1); n+=1
t=''.join(parts); assert t.count('(pad "" np_thru_hole')==7; t=t.replace('(pad "" np_thru_hole','(pad "1" np_thru_hole') # to match the pin in the schematic. KiCad drops it when it saves
cut=0; i=0
while True:
    i=t.find('(fp_text user',i)
    if i<0: break
    d=0;j=i;q=False
    while True:
        ch=t[j]
        if ch=='"' and t[j-1]!='\\': q=not q
        if not q: d+=(ch=='(')-(ch==')')
        j+=1
        if d==0: break
    if '"F.Fab"' in t[i:j]: t=t[:i].rstrip()+t[j:]; cut+=1
    else: i=j
print('hidden labels removed',cut); open('alarm.kicad_pcb','w').write(t)
t=open('alarm.kicad_sch').read(); parts=re.split(r'(?=\n\t\(symbol \(lib_id ")',t); k=0
for i,p in enumerate(parts):
    if not p.startswith('\n\t(symbol (lib_id'): continue
    r=re.search(r'\(property "Reference" "([^"]+)"',p).group(1)
    if r[0]=='#': continue
    parts[i],q=re.subn(r'\(property "Footprint" "[^"]*"',lambda m:'(property "Footprint" "%s"'%nm(r),p,count=1); k+=q
open('alarm.kicad_sch','w').write(''.join(parts)); print('footprint names',len(names),'board parts',n,'schematic parts',k)
