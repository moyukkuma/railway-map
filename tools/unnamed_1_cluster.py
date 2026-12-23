import sys,json,math,io,contextlib,pickle;sys.path.insert(0,'/home/claude/repo/tools');import localize
from shapely.geometry import LineString,MultiLineString,Point
from shapely.ops import unary_union
import os;os.chdir('/home/claude/repo')
G0=sys.argv[1] if len(sys.argv)>1 else '';UK=bool(G0);OUTF=f'/tmp/un/{G0}.pkl' if UK else '/tmp/un/out.pkl'   # 引数 uk か、irl,vn,ph のような地域の並び。なしは中国
CN=('eng sct wls nir'.split() if G0=='uk' else G0.split(',')) if UK else 'bj tj he sx nw nm ln jl hl sh js zj ah fj jx sd ha hb hn gd gx hi cq sc gz yn xz sn gs qh nx xj'.split()
km=lambda c:sum(math.hypot((p[0]-q[0])*math.cos(math.radians(p[1])),p[1]-q[1])*111.32 for p,q in zip(c,c[1:]))
D={}
for r in CN:
    with contextlib.redirect_stdout(io.StringIO()): D[r]=localize.apply('.',r,json.load(open(f'src/regions/{r}.osm.json')))
S=[(s['name'],s['ll'],s['status'],L['name'],r) for r in CN for L in D[r] if '地下鉄' not in L['name'] and '地鉄' not in L['name'] and '路面' not in L['name'] and 'トラム' not in L['name'] for b in L['branches'] for s in b['stations']]
H=[]
for r in CN:
    for L in D[r]:
        if '登録がない' in L['name'] or any(w in L['name'] for w in('地下鉄','地鉄','短い','短絡線','工場・','メトロ','ハイスピード','トラム','路面電車','高速線','客運専線','客専','都市間','連絡線','専用線','車庫','観光','小さな','そのほか','市内','トロッコ',*(() if r=='id' else ('軌道',)),'モノレール','リニア')): continue
        P=[p['coords'] for p in L['paths'] if p['status'] in('active','freight','abolished') and not p.get('approx')]
        if P: H.append((L['name'].replace('（廃止区間）',''),MultiLineString(P),sum(map(km,P)),r,L['status']))
from shapely.strtree import STRtree
T=STRtree([h[1] for h in H])
near=lambda p:min(S,key=lambda s:math.hypot((s[1][0]-p[0])*.85,s[1][1]-p[1]))
out=[]
for r in CN:
    P=[p['coords'] for L in D[r] if '登録がない廃線' in L['name'] for p in L['paths']]
    if not P: continue
    u=unary_union([LineString(c).buffer(.012) for c in P])
    for g in(u.geoms if hasattr(u,'geoms') else [u]):
        m=[c for c in P if g.contains(LineString(c))];k=sum(map(km,m))
        x=[p for c in m for p in(c[0],c[-1])];a,b=max(((p,q) for p in x for q in x),key=lambda z:math.dist(*z));span=km([a,b])
        G=MultiLineString(m);smp=[q for c in m for q in [LineString(c).interpolate(t,normalized=True) for t in([.5] if km(c)<1 else [.1,.3,.5,.7,.9])]]
        cand=[]
        for i in T.query(G.buffer(.05)):
            n,h,hk,hr,st=H[i];da=h.distance(Point(a))*100;db=h.distance(Point(b))*100;fr=sum(h.distance(q)<.04 for q in smp)/len(smp);cand.append((da,db,fr,n,hr))
        best=sorted([c for c in cand if c[0]<1.6 and c[1]<1.6 and c[2]>.7],key=lambda c:(c[4]!=r,c[0]+c[1]))
        one=sorted([c for c in cand if min(c[0],c[1])<1.6],key=lambda c:min(c[0],c[1]))
        na,nb=near(a),near(b)
        out.append(dict(r=r,km=round(k,1),span=round(span,1),a=[round(v,3) for v in a],b=[round(v,3) for v in b],na=(na[0],round(math.dist(na[1],a)*100,1)),nb=(nb[0],round(math.dist(nb[1],b)*100,1)),host=best[0][3] if best else None,one=one[0][3] if one else None,paths=[[round(v,5) for v in c[len(c)//2]] for c in m],n=len(m)))
pickle.dump(out,open(OUTF,'wb'))
