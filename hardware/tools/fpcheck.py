import sys,re;sys.path.insert(0,'.');import pins as P,subprocess,json
n=P.parse(open('out/net.net').read());fps={}
for c in P.g(P.g(n,'components')[0],'comp'):
    ref=P.g(c,'ref')[0][1].strip('"');f=P.g(c,'footprint');fps[ref]=f[0][1].strip('"') if f else ''
pins={}
for x in P.g(P.g(n,'nets')[0],'net'):
    for y in P.g(x,'node'): pins.setdefault(P.g(y,'ref')[0][1].strip('"'),set()).add(P.g(y,'pin')[0][1].strip('"'))
uf=sorted(set(fps.values()));pads={}
for f in uf:
    if not f: print('NO FP',[r for r in fps if not fps[r]]);continue
    l,nm=f.split(':');r=subprocess.run(['docker','exec','kc','cat',f'/usr/share/kicad/footprints/{l}.pretty/{nm}.kicad_mod'],capture_output=True,text=True)
    if r.returncode: print('MISSING',f,[k for k in fps if fps[k]==f]);continue
    pads[f]=set(re.findall(r'\(pad "([^"]*)"',r.stdout))
for r,f in fps.items():
    if f in pads and pins.get(r,set())-pads[f]: print('PAD MISMATCH',r,f,pins[r]-pads[f],sorted(pads[f])[:20])
print(len(fps),'parts',len(uf),'footprints checked')
