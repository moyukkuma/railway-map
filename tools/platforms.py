"""駅ごとのホームの長さを、OpenStreetMapのホームの形から求めて src/platforms/<地域>.json に書く。{線の番号:{駅名:長さm}}
python3 tools/platforms.py <pbf[,pbf…]> <地域…>    build.py が駅に pl として入れる。
ホームに接する線路の名前が路線名と合うものを優先し、合うものがなければ、路線の線のすぐ近くのものを使う。"""
import collections,glob,json,math,os,re,sys
import numpy as np,osmium,shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString,MultiPoint
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from track_info import core,V
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/';K=111320
def ecef(x,y):
    x,y=np.radians(x),np.radians(y);return 6371000*np.c_[np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]
def load(pbfs):
    P=[];rel={}
    for f in pbfs:
        for r in osmium.FileProcessor(f,osmium.osm.RELATION):
            if r.tags.get('railway')=='platform':
                for m in r.members:
                    if m.type=='w': rel[m.ref]=1
        for w in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations():
            if w.is_way() and (w.tags.get('railway') in('platform','platform_edge') or w.id in rel):
                q=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
                if len(q)<2: continue
                c=math.cos(math.radians(q[0][1]));m=np.array([(x*c*K,y*K) for x,y in q]);h=MultiPoint(m).minimum_rotated_rectangle
                if h.geom_type=='Polygon': z=np.array(h.exterior.coords);L=max(np.hypot(*(z[1]-z[0])),np.hypot(*(z[2]-z[1])))
                else: L=h.length
                if q[0]!=q[-1]: L=max(L,float(np.hypot(*np.diff(m,axis=0).T).sum()) if len(q)<30 else L)   # 曲がった線は、線にそった長さ
                elif L>60: L=max(L,LineString(m).length/2-12)
                if 20<=L<=800: P.append((np.mean([x for x,_ in q]),np.mean([y for _,y in q]),L,LineString(q)))
    return P
def main(pbf,regions):
    pbfs=pbf.split(',');P=load(pbfs);print('ホーム',len(P))
    if not P: return
    X=np.array([(p[0],p[1]) for p in P]);T=cKDTree(ecef(X[:,0],X[:,1]))
    # ホームのふちの点と、そのすぐ横の線路
    ex,ey,ei=[],[],[]
    for i,p in enumerate(P):
        n=max(4,int(p[3].length*K//12))
        for t in np.linspace(0,1,n): q=p[3].interpolate(t,normalized=True);ex.append(q.x);ey.append(q.y);ei.append(i)
    E=cKDTree(ecef(np.array(ex),np.array(ey)));ei=np.array(ei);near=[collections.Counter() for _ in P]
    for f in pbfs:
        for w in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations():
            if not w.is_way() or w.tags.get('railway') not in V|{'construction'}: continue
            q=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
            if len(q)<2: continue
            a=[]
            for u,v in zip(q,q[1:]):
                d=math.hypot((u[0]-v[0])*math.cos(math.radians(u[1])),u[1]-v[1])*K;n=int(d//10)+1;a+=[(u[0]+(v[0]-u[0])*j/n,u[1]+(v[1]-u[1])*j/n) for j in range(n)]
            a=np.array(a);h=E.query_ball_point(ecef(a[:,0],a[:,1]),5.5);nm=(core(w.tags.get('name')),w.tags.get('highspeed')=='yes' or '新幹線' in (w.tags.get('name') or ''),w.tags['railway'])
            for x in h:
                for i in {int(ei[y]) for y in x}: near[i][nm]+=1
    os.makedirs(R+'platforms',exist_ok=True)
    for r in regions:
        O={};hit=al=0
        for f in sorted(glob.glob(R+f'regions/{r}.*.json')):
            for l in json.load(open(f)):
                if l['status'] in('abolished','planned','unbuilt'): continue
                nm=core(l['name']);hs=bool(l.get('hsr'));G=[LineString(p['coords']) for p in l['paths'] if p['status']!='abolished' and len(p['coords'])>1];o={}
                if not G: continue
                S=[s for b in l['branches'] for s in b['stations'] if s.get('status')!='abolished'];al+=len(S)
                if not S: continue
                Q=T.query_ball_point(ecef(np.array([s['ll'][0] for s in S]),np.array([s['ll'][1] for s in S])),450);gm=shapely.multilinestrings(G)
                for s,c in zip(S,Q):
                    best=[]
                    for i in c:
                        N=near[i];tot=sum(N.values());d=math.hypot((P[i][0]-s['ll'][0])*math.cos(math.radians(s['ll'][1])),P[i][1]-s['ll'][1])*K
                        if not tot or tot<P[i][2]/10*.25: continue
                        h=sum(v for k,v in N.items() if k[1])/tot
                        if hs!=(h>.5): continue
                        same=nm and any(k[0] and (k[0] in nm or nm in k[0]) for k in N)
                        g=P[i][3].distance(gm)*K
                        if same: best.append((0,P[i][2]))
                        elif d<260 and g<(60 if hs else 22): best.append((1,P[i][2]))
                    if best: k=min(b[0] for b in best);o[s['name']]=round(max(b[1] for b in best if b[0]==k));hit+=1
                if o: O[l['id']]=o
        json.dump(O,open(R+f'platforms/{r}.json','w'),ensure_ascii=False,separators=(',',':'),sort_keys=True);print(r,'駅',al,'分かった',hit,flush=True)
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
