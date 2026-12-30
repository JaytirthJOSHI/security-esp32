import sys,json; sys.path.insert(0,'../pcb'); from net import load
C,N=load('net.net'); o={}
for n,l in N.items():
    if n.startswith('Net-('): r,p=l[0]; o['N_%s_%s'%(r,p)]=(r,p)
json.dump(o,open('names.json','w')); print(len(o),'nets named')
