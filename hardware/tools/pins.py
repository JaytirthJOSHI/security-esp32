import re,sys
def tok(s):
    return re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s)
def parse(s):
    st=[[]]
    for t in tok(s):
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0][0]
_c={}
def lib(n):
    if n not in _c: _c[n]={x[1].strip('"'):x for x in parse(open(f'symbols/{n}.kicad_sym').read()) if isinstance(x,list) and x[0]=='symbol'}
    return _c[n]
def g(x,k): return [y for y in x if isinstance(y,list) and y[0]==k]
def pins(l,s):
    L=lib(l);x=L[s];e=g(x,'extends')
    if e: x=L[e[0][1].strip('"')]
    r=[]
    for u in g(x,'symbol'):
        for p in g(u,'pin'):
            at=g(p,'at')[0]; r.append((g(p,'number')[0][1].strip('"'),g(p,'name')[0][1].strip('"'),p[1],at[1:],u[1].strip('"')[-3:]))
    return r
if __name__=='__main__':
    for a in sys.argv[1:]:
        l,s=a.split(':')
        if s not in lib(l): print(a,'MISSING',[k for k in lib(l) if s[:5] in k][:12]);continue
        fp=[p[2] for p in g(lib(l)[s],'property') if p[1]=='"Footprint"']
        print(a,fp);[print('   ',*p) for p in pins(l,s)]
