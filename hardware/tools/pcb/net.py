import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import re,sys
def parse(path):
    t=open(path).read(); tok=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+',t); st=[[]]
    for x in tok:
        if x=='(': st.append([])
        elif x==')': y=st.pop(); st[-1].append(y)
        else: st[-1].append(x.strip('"') if x[0]=='"' else x)
    return st[0][0]
def g(n,k): return [x for x in n[1:] if isinstance(x,list) and x and x[0]==k]
def load(path=(ROOT+'/out/net.net')):
    r=parse(path); C={}
    for c in g(g(r,'components')[0],'comp'):
        sp=g(c,'sheetpath')[0]; C[g(c,'ref')[0][1]]=dict(value=g(c,'value')[0][1],fp=g(c,'footprint')[0][1],path=g(sp,'tstamps')[0][1]+g(c,'tstamps')[0][1],fields={g(f,'name')[0][1]:(f[2] if len(f)>2 else '') for f in (g(g(c,'fields')[0],'field') if g(c,'fields') else [])})
    N={g(n,'name')[0][1]:[(g(x,'ref')[0][1],g(x,'pin')[0][1]) for x in g(n,'node')] for n in g(g(r,'nets')[0],'net')}
    return C,N
if __name__=='__main__':
    C,N=load(); print(len(C),len(N)); print(C['R101']); print([n for n in N if not n.startswith('unconn')])
