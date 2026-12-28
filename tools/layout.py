"""駅の線路とホームの並び、渡り線の場所を、OpenStreetMapから読んで src/layout/<地域>.json に書く。tools/crossings.py が data/geo に入れる。
python3 tools/layout.py <pbf[,pbf…]> <地域…>（公開用の docs/data を先に作っておく）
値は {線の番号:{y:{駅名:[並び,向き]}, w:[[経度,緯度,種類]…]}}。
並び：向き（北から時計回りの度）を見て左から、t 線路・p ホーム（例 ptptp）。種類：1 左の線路から右へ、2 右から左へ（どちら向きに見ても同じ）"""
import collections,glob,json,math,os,sys
import numpy as np,osmium,shapely
from shapely import STRtree
import re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from track_info import V,core as _core,lay
core=lambda n:re.sub(r'\(.*?\)','',_core(n))
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));M=111320
def read(pbfs):
    T=[];P=[]
    for pbf in pbfs:
        for w in osmium.FileProcessor(pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
            if not w.is_way(): continue
            t=w.tags;r=t.get('railway')
            pf=r=='platform' or t.get('public_transport')=='platform' and t.get('bus')!='yes' and t.get('highway')!='bus_stop' or r=='platform_edge'
            if not pf and r not in V: continue
            q=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
            if len(q)<2 or len(q)!=len(w.nodes): continue
            lv=t.get('level')
            if pf: P.append((q,lay(t.get('layer')) or 0,lv));continue
            T.append(dict(q=q,n=[n.ref for n in w.nodes],nm=core(t.get('name')),sv=t.get('service'),l=lay(t.get('layer')) or 0,lv=t.get('level'),h=t.get('highspeed')=='yes',tn=t.get('tunnel') not in(None,'no')))
    return T,P
def hd(a,b): return math.atan2((b[0]-a[0])*math.cos(math.radians(a[1])),b[1]-a[1])
def ds(a,b): return math.hypot((b[0]-a[0])*math.cos(math.radians(a[1])),b[1]-a[1])*M
def dif(a,b): return abs((a-b+math.pi)%(2*math.pi)-math.pi)
def switches(T):
    """本線から本線へ、短い側線を通って移れる所"""
    main={};adj=collections.defaultdict(list);E={}
    for i,t in enumerate(T):
        for j,n in enumerate(t['n']):
            if not t['sv']:
                a,b=(t['q'][j-1],t['q'][j]) if j else (t['q'][0],t['q'][1]);main.setdefault(n,(i,hd(a,b),t['q'][j]))
        if t['sv'] in('crossover','siding','yard'):
            for (n,a),(m,b) in zip(zip(t['n'],t['q']),zip(t['n'][1:],t['q'][1:])): adj[n].append((m,a,b,t['sv']));adj[m].append((n,b,a,t['sv']))
    o={}
    for n in [x for x in adj if x in main]:
        i,h,p=main[n]
        for m,a,b,sv in adj[n]:
            L=ds(a,b);u=hd(a,b);k=m;x=b;xo=sv=='crossover';seen={n}
            while k not in main and L<170 and k not in seen:
                seen.add(k);nx=min(((dif(u,hd(c,d)),m2,c,d,s) for m2,c,d,s in adj[k] if m2 not in seen),default=None,key=lambda z:z[0])
                if not nx or nx[0]>.5: break
                L+=ds(nx[2],nx[3]);u=hd(nx[2],nx[3]);k=nx[1];x=nx[3];xo|=nx[4]=='crossover'
            if k not in main or k==n or L>170 or L<14: continue
            j,h2,_=main[k]
            if min(dif(h,h2),dif(h,h2+math.pi))>.26: continue
            if dif(h,hd(p,x))>math.pi/2: h+=math.pi
            v=hd(p,x);D=ds(p,x);side=D*math.sin(v-h);go=D*math.cos(v-h)
            if not 2.2<abs(side)<(16 if xo else 7) or go<12: continue
            key=(min(n,k),max(n,k))
            if key not in o: o[key]=((p[0]+x[0])/2,(p[1]+x[1])/2,h%math.pi,1 if side>0 else 2,T[i]['nm'],T[j]['nm'],D)
    return list(o.values())
# 登録の名前だけでは分けられない駅（調べて書いたもの）。日比谷線の北千住は、東武と同じ名前で登録された3階のホーム
OVER={('東京メトロ日比谷線','北千住'):['tptpt',14]}
def main(pbf,regions):
    T,P=read(pbf.split(','));S=switches(T);print('線',len(T),'ホーム',len(P),'渡り線',len(S))
    G=[shapely.linestrings(t['q']) for t in T];tt=STRtree(G);PG=[shapely.linestrings(q) for q,*_ in P];pt=STRtree(PG);st=STRtree(shapely.points([(s[0],s[1]) for s in S])) if S else None
    I=json.load(open(R+'/docs/data/index.json'));C=json.load(open(R+'/docs/data/cat.json'));k0=0
    for r in regions:
        O={};cnt=collections.Counter()
        for ci,c in enumerate(I['catalogs']):
            if c['region']!=r or 'geo' not in c: continue
            GG={};DD={}
            for l in C[ci]:
                x=l[4]
                if x not in GG: g=f"{R}/docs/data/geo/{c['key']}.{x}.json";GG[x]=json.load(open(g))['lines'] if os.path.exists(g) else {};DD[x]=json.load(open(f"{R}/docs/data/detail/{c['key']}.{x}.json"))
                ps=[p for p in GG[x].get(l[0],[]) if p['s'] in('active','hsr','freight','suspended') and len(p['c'])>1 and p.get('m',0)>.2]
                if not ps: continue
                nm=core(l[1]);hs=bool(l[6]) if len(l)>6 else False;o={}
                same=lambda n:bool(n) and bool(nm) and (n in nm or nm in n)
                LG=[shapely.linestrings(p['c']) for p in ps]
                # 渡り線
                W=[]
                if st is not None:
                    for g,p in zip(LG,ps):
                        for q in st.query(g,predicate='dwithin',distance=1.4e-4):
                            s=S[q]
                            if (s[4] or s[5]) and not(same(s[4]) or same(s[5])): continue
                            if (s[4] and s[5]) and not(same(s[4]) and same(s[5])): continue
                            at=g.project(shapely.Point(s[0],s[1]));a=g.interpolate(max(0,at-3e-4));b=g.interpolate(at+3e-4);z=g.interpolate(at)
                            if ds((z.x,z.y),s)>9 or min(dif(hd((a.x,a.y),(b.x,b.y)),s[2]),dif(hd((a.x,a.y),(b.x,b.y)),s[2]+math.pi))>.3: continue
                            W.append([round(s[0],5),round(s[1],5),s[3]])
                W=[list(v) for v in sorted({tuple(v) for v in W})]
                if W: o['w']=W;cnt['渡り線']+=len(W)
                Y={}
                for b in DD[x][l[0]]['branches']:
                    for s in b['stations']:
                        if s.get('status')=='abolished' or not s.get('ll') or s['name'] in Y: continue
                        cnt['駅']+=1;pp=shapely.Point(s['ll']);d,g=min(((g.distance(pp),k) for k,g in enumerate(LG)));g=LG[g]
                        if d>.003: continue
                        v=OVER.get((l[1],s['name'])) or section(g,g.project(pp),T,P,G,tt,PG,pt,same,hs,c['key'].endswith('.jp'))
                        if v: Y[s['name']]=v;cnt['並び']+=1;cnt[v[0]]+=1
                if Y: o['y']=Y
                if o: O[l[0]]=o
        json.dump(O,open(f'{R}/src/layout/{r}.json','w'),ensure_ascii=False,separators=(',',':'),sort_keys=True);print(r,len(O),cnt.most_common(16),flush=True)
def section(g,at,T,P,G,tt,PG,pt,same,hs,strict=False):
    """駅の前後120mを20mごとに横に切り、いちばん多い並びを選ぶ"""
    noname=[0];vote=collections.Counter();c0=g.interpolate(at);k=math.cos(math.radians(c0.y));a=g.interpolate(max(0,at-5e-4));b=g.interpolate(at+5e-4)
    if (a.x,a.y)==(b.x,b.y): return None
    h=hd((a.x,a.y),(b.x,b.y))
    if h<0: h+=math.pi
    if h>=math.pi: h-=math.pi
    f=(math.sin(h)/k/M,math.cos(h)/M);n=(math.cos(h)/k/M,-math.sin(h)/M)   # 前と右
    for j in range(-6,7):
        o=g.interpolate(max(0,at+j*20/M))
        # 線の上の点から横へ切る。中心のずれは、線そのものの位置で直す
        o=(o.x,o.y);cut=shapely.linestrings([(o[0]-n[0]*70,o[1]-n[1]*70),(o[0]+n[0]*70,o[1]+n[1]*70)]);lat=lambda p:((p.x-o[0])*k*math.cos(h)-(p.y-o[1])*math.sin(h))*M
        X=[]
        for i in tt.query(cut,predicate='intersects'):
            z=G[i].intersection(cut)
            for p in getattr(z,'geoms',[z]):
                if p.geom_type!='Point': continue
                q=G[i];u=q.project(p);e=q.interpolate(max(0,u-1e-4));w=q.interpolate(u+1e-4)
                if (e.x,e.y)==(w.x,w.y): continue
                t=hd((e.x,e.y),(w.x,w.y))
                if min(dif(t,h),dif(t,h+math.pi))<.3: X.append((lat(p),i))
        if not X: continue
        X.sort()
        # 上下に重なった駅：同じ名前の線路が2つ以上の階にあり、横の間が線路1本分より近いときは、線路の多い階だけを数える
        O=[x for x in X if same(T[x[1]]['nm']) and T[x[1]]['h']==hs] or X;g0=lambda x:(T[x[1]]['l'],T[x[1]]['lv']);GR=collections.defaultdict(list)
        for x in O:
            if abs(x[0])<45: GR[g0(x)].append(x[0])
        if len(GR)>1:
            L0={gk[0] for gk in GR}
            if len(L0)>1 and any(ga[0]!=gb[0] and abs(u-w)<3.4 for ga,va in GR.items() for gb,vb in GR.items() if len(va)>1 and len(vb)>1 for u in va for w in vb):
                cn=collections.Counter()
                for gk,v in GR.items(): cn[gk[0]]+=len(v)
                if O is X: pick=T[min(X,key=lambda x:abs(x[0]))[1]]['l']
                else: pick=max(cn,key=lambda l:(cn[l],-abs(l)))
                X=[x for x in X if T[x[1]]['l']==pick]
        Q=[]
        for x in X:
            if Q and x[0]-Q[-1][0]<1.6: continue
            Q.append(x)
        X=Q;own=[i for i,x in enumerate(X) if same(T[x[1]]['nm']) and T[x[1]]['h']==hs] or [i for i,x in enumerate(X) if same(T[x[1]]['nm'])]
        seed=min(own or range(len(X)),key=lambda i:abs(X[i][0]))
        if abs(X[seed][0])>(45 if own else 12): continue
        s=T[X[seed][1]];ok=lambda i:(lambda t:t['tn']==s['tn'] and t['sv']!='yard' and t['sv']!='spur' and (same(t['nm']) or not t['nm'] or (not own and t['nm']==s['nm'])) and (t['h']==s['h'] or not t['nm']))(T[X[i][1]])
        lo=hi=seed
        while lo and X[lo][0]-X[lo-1][0]<18 and ok(lo-1): lo-=1
        while hi+1<len(X) and X[hi+1][0]-X[hi][0]<18 and ok(hi+1): hi+=1
        pl=[];PL=[];sl,slv=s['l'],s['lv']
        for i in pt.query(cut,predicate='intersects'):
            z=PG[i].intersection(cut);v=[lat(p) for p in getattr(z,'geoms',[z]) if p.geom_type=='Point']
            if v: pl.append((min(v),max(v)) if P[i][0][0]==P[i][0][-1] else (min(v)-.1,max(v)+.1));PL.append((pl[-1],P[i][1],P[i][2]))
        # ホームも、上下に重なっているときは線路と同じ階のものだけにする
        if any(a[1]!=b[1] and a[0][0]<b[0][1]-2 and b[0][0]<a[0][1]-2 for a in PL for b in PL):
            if slv and any(p[2]==slv for p in PL): pl=[p[0] for p in PL if p[2]==slv]
            else: b0=min(abs(p[1]-sl) for p in PL);pl=[p[0] for p in PL if abs(p[1]-sl)==b0]
        between=lambda a,b:any(u>a-.8 and w<b+.8 and w>a and u<b for u,w in pl)
        while True:
            Z=X[lo:hi+1];q=[between(Z[0][0]-7,Z[0][0])]+[between(a[0],b[0]) for a,b in zip(Z,Z[1:])]+[between(Z[-1][0],Z[-1][0]+7)]
            # ホームに面していない外がわの側線は数えない
            if len(Z)>1 and not q[0] and not q[1] and T[Z[0][1]]['sv']: lo+=1;continue
            if len(Z)>1 and not q[-1] and not q[-2] and T[Z[-1][1]]['sv']: hi-=1;continue
            break
        if any(q) and not own: noname[0]+=1
        if any(q): vote[''.join(('p' if q[i] else '')+'t' for i in range(len(Z)))+('p' if q[-1] else '')]+=1
    if not vote: return None
    # 同じくらい多いときは、ホームと線路の多いほう（ホームの中ほど）
    b=max(vote.values());v=max((v for v,c in vote.items() if c>=b*.75),key=len)
    # 日本の線は名前で見分けられるので、名前の合う線路がなくて5線以上なら、となりの会社の線路まで数えている
    if strict and noname[0]>sum(vote.values())/2 and v.count('t')>4: return None
    return [v,round(math.degrees(h))] if v.count('t')<=12 else None
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
