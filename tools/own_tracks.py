"""並んで走る別々の線路が、元データでは1本の同じ線になっている所を、OpenStreetMapの路線ごとの線路の位置に置きかえる。
python3 tools/own_tracks.py <日本の線路の pbf> [--write]   （そのあと tools/track_info.py を同じ地域でやり直す）
SPEC は (地域, 線の番号の並び, 路線のrelation, 通る駅の並び)。同じ線路を走る路線は、同じ形にそろえる。"""
import collections,heapq,json,math,os,re,sys
import osmium
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/'
SPEC=[('kanto',['kt-11332'],5195692,'大宮 赤羽 田端 東京 品川 横浜'),
 ('kanto',['kt-11302'],1972960,'品川 東京 田端 池袋 新宿 大崎 品川'),
 ('kanto',['kt-11312','kt-11311'],10363876,'東京 御茶ノ水 新宿 三鷹 立川 高尾'),
 ('kanto',['kt-11313'],10312043,'三鷹 新宿 御茶ノ水 錦糸町 千葉'),
 ('kanto',['kt-11314'],9475339,'東京 錦糸町 船橋 千葉'),
 ('kanto',['kt-11308'],9477155,'東京 品川 横浜 大船 久里浜'),
 ('kanto',['kt-11301'],12014185,'東京 品川 横浜 大船 小田原'),
 ('kanto',['kt-11321'],21361897,'大崎 新宿 池袋 赤羽 大宮'),
 ('kanto',['kt-11323'],5430106,'大宮 赤羽 上野 東京'),('tohoku',['tohoku'],5430106,'大宮 赤羽 上野 東京'),
 ('tohoku',['joban'],14330371,'取手 日暮里 上野'),
 ('kanto',['kt-28006'],443269,'和光市 小竹向原 池袋'),('kanto',['kt-28010'],5375678,'和光市 小竹向原 池袋'),
 ('kinki',['kk-32007'],11940316,'難波 岸里玉出'),('kinki',['kk-32001'],11930463,'難波 岸里玉出')]
D=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1]))*111320,(a[1]-b[1])*111320)
def load(pbf,ids):
    rel={}
    for r in osmium.FileProcessor(pbf,osmium.osm.RELATION):
        if r.id in ids: rel[r.id]=[m.ref for m in r.members if m.type=='w' and 'platform' not in m.role]
    own={w for v in rel.values() for w in v};W={}
    for w in osmium.FileProcessor(pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
        if w.is_way() and w.tags.get('railway') in('rail','subway') and (w.id in own or 'service' not in w.tags): W[w.id]=[(n.ref,(n.lon,n.lat)) for n in w.nodes if n.location.valid()]
    return rel,W
def path(G,P,a,b):
    d={a:0};pre={};q=[(0,a)]
    while q:
        c,u=heapq.heappop(q)
        if u==b: break
        if c>d[u]: continue
        for v,w in G[u]:
            if u in pre:   # 折り返さない
                p,x,y=P[pre[u]],P[u],P[v]
                if (x[0]-p[0])*(y[0]-x[0])*.66+(x[1]-p[1])*(y[1]-x[1])<0: continue
            if c+w<d.get(v,1e18): d[v]=c+w;pre[v]=u;heapq.heappush(q,(c+w,v))
    if b not in d: return None
    o=[b]
    while o[-1]!=a: o.append(pre[o[-1]])
    return o[::-1]
def thin(p,tol=1.5):
    """tol m までのずれで点をへらす"""
    keep={0,len(p)-1};S=[(0,len(p)-1)]
    while S:
        i,j=S.pop();m=0;k=None
        for t in range(i+1,j):
            e=off(p[t],p[i],p[j])[0]
            if e>m: m,k=e,t
        if m>tol: keep.add(k);S+=[(i,k),(k,j)]
    return [p[i] for i in sorted(keep)]
def off(q,a,b):
    c=math.cos(math.radians(q[1]))*111320;bx,by=(b[0]-a[0])*c,(b[1]-a[1])*111320;x,y=(q[0]-a[0])*c,(q[1]-a[1])*111320;L=bx*bx+by*by;t=max(0,min(1,(x*bx+y*by)/L)) if L else 0
    return math.hypot(x-t*bx,y-t*by),t
def near(c,q):
    m=(1e9,0);s=0
    for a,b in zip(c,c[1:]):
        L=D(a,b)
        if min(D(q,a),D(q,b))<L+max(m[0],1): e,t=off(q,a,b);m=min(m,(e,s+t*L))
        s+=L
    return m,s
if __name__=='__main__':
    rel,W=load(sys.argv[1],{s[2] for s in SPEC});F={r:json.load(open(R+r+'.jp.json')) for r in {s[0] for s in SPEC}};n5=lambda q:[round(v,5) for v in q]
    P={r:p for w in W.values() for r,p in w};cell=collections.defaultdict(list)
    EX={'東京':[139.7665,35.6813]}   # その路線の駅の一覧にない駅
    for reg,ids,rid,names in SPEC:
        own=set(rel[rid]);G=collections.defaultdict(list);O=set()
        for i,w in W.items():
            for (a,p),(b,q) in zip(w,w[1:]): d=D(p,q)*(1 if i in own else 12);G[a].append((b,d));G[b].append((a,d))
            if i in own: O|={r for r,_ in w}
        L=[next(l for l in F[reg] if l['id']==i) for i in ids];ll={}
        for b in L[0]['branches']:
            for s in b['stations']: ll.setdefault(s['name'],s['ll'])
        N=names.split();[ll.setdefault(k,v) for k,v in EX.items()];V=[min(O,key=lambda r:D(P[r],ll[n])) for n in N];ring=N[0]==N[-1];c=[]
        for a,b in zip(V,V[1:]):
            p=path(G,P,a,b)
            if not p: sys.exit(f'道がない {names}')
            c+=p[1 if c else 0:]
        c=thin([P[r] for r in c]);turn=0
        for a,b,e in zip(c,c[1:],c[2:]):
            k=math.cos(math.radians(b[1]));h=math.atan2(e[1]-b[1],(e[0]-b[0])*k)-math.atan2(b[1]-a[1],(b[0]-a[0])*k);turn=max(turn,abs(math.degrees(math.atan2(math.sin(h),math.cos(h)))))
        def put(t):
            for a,b in zip(c,c[1:]):
                d=D(a,b)
                if t<=d: return n5([a[0]+(b[0]-a[0])*t/d,a[1]+(b[1]-a[1])*t/d])
                t-=d
            return n5(c[-1])
        for l in L:
            _,T=near(c,c[0]);far=[];st=[s for b in l['branches'] for s in b['stations']]
            for s in st:
                (e,t),_=near(c,s['ll'])
                if e>80 and 50<t<T-50 and e<600: far.append(f"{s['name']} {e:.0f}m")
            out=[];ends=[n5(c[0]),n5(c[-1])];lost=0
            for p in l['paths']:
                if p['status']!='active': out.append(p);continue
                q=p['coords'];M=[near(c,x)[0] for x in q];on=[e<250 and (ring or 40<t<T-40) for e,t in M];at=[e<250 for e,_ in M];run=[]
                def flush(run,pv,nx):
                    # 切った所は、新しい線の端につなぐ
                    if pv is not None: run.insert(0,min([*ends,put(M[pv][1])],key=lambda e:D(e,run[0])))
                    if nx is not None: run.append(min([*ends,put(M[nx][1])],key=lambda e:D(e,run[-1])))
                    run=[x for i,x in enumerate(run) if not i or x!=run[i-1]]
                    tip=run[-1] if pv is not None and nx is None else run[0] if pv is None and nx is not None else None
                    if tip and len(run)==2 and D(*run)<900 and not any(tip in(o['coords'][0],o['coords'][-1]) for o in l['paths'] if o is not p): return   # 端の駅の先に出ていた切れはし
                    if len(run)>1: out.append({**p,'coords':run})
                if not any(on) and not all(at): out.append(p);continue
                i=0
                while i<len(q):
                    if on[i]: i+=1;continue
                    j=i
                    while j<len(q) and not on[j]: j+=1
                    r=[list(x) for x in q[i:j]]
                    if not all(at[i:j]): 
                        # 端の近くの点は、端そのものに置きかえる
                        r=[x for x,a in zip(r,at[i:j]) if not a];a0=at[i] or i>0;b0=at[j-1] or j<len(q);flush(r,(i if at[i] else i-1) if a0 else None,(j-1 if at[j-1] else j) if b0 else None)
                    i=j
            l['paths']=out+[{'status':'active','coords':[n5(x) for x in c]}]
            print(l['name'],names,f'{T/1000:.1f}km {len(c)}点 いちばんきつい角{turn:.0f}°','残り',len(out),'離れた駅',far,flush=True)
    if '--write' in sys.argv:
        for r in F: json.dump(F[r],open(R+r+'.jp.json','w'),ensure_ascii=False,separators=(',',':'))
