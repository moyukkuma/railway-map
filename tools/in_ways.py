"""インドの線の表（src/in-lines.txt）の駅の記号をたどり、6地域をまとめた線路の上の道を求める"""
import json,math,re,sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from shapely.geometry import LineString
import os;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
d=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])
def load(): 
    P=json.load(open(R+'in-stations.json'));T=[]
    for l in open(R+'in-lines.txt'):
        if l[0]=='#' or not l.strip(): continue
        a=l.rstrip('\n').split('|');W=[]
        for s in a[1].split(';'):
            q=[]
            c=s.split()
            for i,k in enumerate(c):
                o=k.endswith('?');k=k.strip('?')
                if k in P: q.append((k,tuple(P[k]),o))
            z=[]
            for i,(k,p,o) in enumerate(q):
                if o and 0<i<len(q)-1:
                    u=next((x for x in q[i-1::-1] if not x[2]),q[0])[1];w=next((x for x in q[i+1:] if not x[2]),q[-1])[1]
                    if d(u,p)+d(p,w)>1.35*d(u,w)+.15: continue
                z.append((k,p))
            if len(z)>1: W.append(z)
        T.append((a[0],W,a[2],a[3] if len(a)>3 else None))
    return T
def graph(RS='inn inc ine ini ins inw',SKIP='Freight Corridor|High.speed|RRTS|Metro|Monorail|Silver Line|Harbour Line|^Line |Toy|登録がない地下鉄|路面電車',join=.02,F=None):
    ID={};N=[];E={};ends=[]
    def nid(p):
        if p not in ID: ID[p]=len(N);N.append(p)
        return ID[p]
    for r in RS.split():
        for L in json.load(open(R+f'regions/{r}.osm.json')):
            if L['status'] in('abolished','planned') or L['kind'] not in('rail','narrow_gauge') and '鉄道' not in L['name'] or L.get('route') or re.search(SKIP,L['name']): continue
            if F and not F(L): continue
            for p in L['paths']:
                c=[tuple(p['coords'][0])]
                for a,b in zip(p['coords'],p['coords'][1:]):
                    n=max(1,int(d(a,b)/.01));c+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n)]+[tuple(b)]
                k=[nid(q) for q in c];ends+=[k[0],k[-1]]
                f=1 if p['status']=='active' else 1.3
                for a,b in zip(k,k[1:]):
                    if a!=b: w=d(N[a],N[b])*f+1e-9;E[(a,b)]=min(w,E.get((a,b),9))
    A=np.array(N);K=cKDTree(A)
    for a in set(ends):
        for b in K.query_ball_point(A[a],join):
            if b!=a and (a,b) not in E and (b,a) not in E: w=d(N[a],N[b]);E[(a,b)]=w*4+(.0005 if w<.004 else .003)
    i=np.array(list(E));v=np.array(list(E.values()));G=csr_matrix((v,(i[:,0],i[:,1])),shape=(len(N),len(N)))
    print('節点',len(N),'辺',len(E));return A,K,G
def ways(T=None,A=None,K=None,G=None):
    if T is None: T=load();A,K,G=graph()
    out=[]
    for n,W,_,_ in T:
        for z in W:
            r=[]
            P=[]
            for k,p in z:
                dd,i=K.query(p);P.append(i)
                if dd>.03: print('  遠い点',n,k,round(dd*111),'km')
            for (k1,p1),(k2,p2),a,b in zip(z,z[1:],P,P[1:]):
                s=d(p1,p2)
                D,B=dijkstra(G,directed=False,indices=a,return_predecessors=True,limit=s*2.6+.4)
                if not np.isfinite(D[b]): print('  つながらない',n,k1,k2,round(s*111));r and out.append((n,r));r=[];continue
                q=[b]
                while q[-1]!=a: q.append(B[q[-1]])
                q=[tuple(A[x]) for x in q[::-1]]
                if D[b]>s*1.6+.1: print('  遠回り',n,k1,k2,round(s*111),round(D[b]*111))
                r+=q[1:] if r else q
            if len(r)>1: out.append((n,r))
    return T,[[n,[[round(x,4),round(y,4)] for x,y in LineString(r).simplify(.0008).coords]] for n,r in out]
if __name__=='__main__':
    T,o=ways();json.dump(o,open('/tmp/inw.json','w'));print(len(T),len(o),sum(LineString(c).length for _,c in o)*108)
