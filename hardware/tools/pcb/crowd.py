import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM; L=[]; cmpm=len(sys.argv)>2
for f in b.GetFootprints():
    if f.GetReference()[0]=='H': continue
    g=[]
    for s in f.GraphicalItems():
        q=s.GetBoundingBox(); w=(T(q.GetLeft()),T(q.GetTop()),T(q.GetRight()),T(q.GetBottom())); y=s.GetLayer()
        if s.GetClass()=='PCB_SHAPE' and y in(pcbnew.F_CrtYd,pcbnew.F_SilkS): g.append(w)
        if s.GetClass()=='PCB_TEXT' and y==pcbnew.F_Fab: g.append((w[0]-.25,w[1]-.25,w[2]+.25,w[3]+.25))
    L.append((f.GetReference(),g))
S={}
for i,(r,g) in enumerate(L):
    for q,h in L[i+1:]:
        m=min((max(max(x[0],y[0])-min(x[2],y[2]),max(x[1],y[1])-min(x[3],y[3])) for x in g for y in h),default=9)
        if m<.1: S[tuple(sorted((r,q)))]=round(m,3)
E14={tuple(sorted(x.split())) for x in 'R206 R207,C127 C126,D102 C127,TP401 C401,U121 R122,R205 R206,U111 R112,C116 C115,R208 R207,D401 J401,J201 C101,TP102 L121,L201 D203,D201 R201'.split(',')}
if cmpm: print('caught',len(set(S)&E14),'of 14, missed',E14-set(S),'extra',{k:v for k,v in S.items() if k not in E14})
else: print('too close:',len(S),S)
