"""相鉄・JR直通線（羽沢横浜国大〜鶴見〜武蔵小杉〜大崎）を、OpenStreetMapの線路をたどって作る。相鉄新横浜線に混ざっていたJRの区間は外す。
python3 tools/sotetsu_jr.py <日本のpbf>　走る線路：直通線→東海道貨物線→品鶴線（横須賀線の線路）→大崎支線"""
import heapq,json,math,os,sys
import osmium
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/'
OK=('相鉄・JR直通線','東海道貨物線','東海道本線（品鶴線）','大崎支線（蛇窪支線）','東海道本線 (貨物線)');MID=('相鉄新横浜線','山手貨物線')
VIA=[(139.586102,35.481206),(139.6756,35.5080),(139.6638,35.5735),(139.7213,35.6015),(139.7283,35.6197)]
dist=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111320
G={};P={}
for w in osmium.FileProcessor(sys.argv[1],osmium.osm.NODE|osmium.osm.WAY).with_locations():
    if not w.is_way() or w.tags.get('railway')!='rail': continue
    n=[(x.ref,(x.lon,x.lat)) for x in w.nodes if x.location.valid()]
    if len(n)<2 or not(139.55<n[0][1][0]<139.75 and 35.46<n[0][1][1]<35.63): continue
    m=w.tags.get('name') or '';f=1 if m in OK else 1.6 if m in MID else 3 if not m else 12
    if w.tags.get('service'): f=max(f,4)
    for (a,p),(b,q) in zip(n,n[1:]):
        d=dist(p,q);P[a]=p;P[b]=q;G.setdefault(a,[]).append((b,d*f,d,m));G.setdefault(b,[]).append((a,d*f,d,m))
def near(v,good): return min((k for k in G if not good or any(e[3] in good for e in G[k])),key=lambda k:dist(P[k],v))
S=[near(v,('相鉄新横浜線','相鉄・JR直通線') if i==0 else ('大崎支線（蛇窪支線）','山手貨物線') if i==4 else OK) for i,v in enumerate(VIA)]
def go(a,b):
    D={(a,None):0};F={};Q=[(0,0,a,None)];c=0
    while Q:
        d,_,u,pv=heapq.heappop(Q)
        if u==b or dist(P[u],P[b])<15:   # となりの線路に着いてもよい
            o=[u];k=(u,pv)
            while k in F: k=F[k];o.append(k[0])
            return o[::-1]
        if d>D.get((u,pv),1e18): continue
        for v,w,_,m in G[u]:
            if pv is not None:   # 折り返しや急な曲がりはしない
                x,y,z=P[pv],P[u],P[v];k=math.cos(math.radians(y[1]));t=math.atan2(z[1]-y[1],(z[0]-y[0])*k)-math.atan2(y[1]-x[1],(y[0]-x[0])*k)
                if abs(math.atan2(math.sin(t),math.cos(t)))>.7: continue
            n=d+w
            if n<D.get((v,u),1e18): D[(v,u)]=n;F[(v,u)]=(u,pv);c+=1;heapq.heappush(Q,(n,c,v,u))
path=go(S[0],S[-1]) or sys.exit(('つながらない',[P[k] for k in S]));C=[[round(x,5) for x in P[k]] for k in path];L=0;by={}
for a,b in zip(path,path[1:]):
    e=next(e for e in G[a] if e[0]==b);L+=e[2];by[e[3]]=by.get(e[3],0)+e[2]
print('長さ',round(L/1000,2),'km',{k:round(v) for k,v in by.items()},[round(min(dist(P[k],v) for k in path)) for v in VIA])
o=[C[0]]
for i in range(1,len(C)-1):
    if dist(o[-1],C[i])>12: o.append(C[i])
o.append(C[-1])
if '--write' in sys.argv:
    f=R+'kanto.osm.json';d=[l for l in json.load(open(f)) if l['id']!='sotetsu-jr']
    st=lambda n,ll,**k:{'name':n,'ll':ll,'status':'active','rank':2,**k}
    d.append({'id':'sotetsu-jr','name':'相鉄・JR直通線','operator':'JR東日本','kind':'rail','color':'#00B48D','colorSource':'parent','status':'active',
     'summary':'羽沢横浜国大〜大崎。相鉄線の電車が都心へ直通するための経路で、2019年11月30日に開業しました。羽沢横浜国大から東海道貨物線を通って鶴見へ出て、横須賀線の線路（品鶴線）と大崎支線を走り、大崎から埼京線に入ります。鶴見には止まりません。',
     'paths':[{'status':'active','coords':o}],
     'branches':[{'title':'相鉄・JR直通線','stations':[st('羽沢横浜国大',[139.586102,35.481206],opened='2019年11月30日'),st('武蔵小杉',[139.6638,35.5735]),st('西大井',[139.721729,35.601616]),st('大崎',[139.728439,35.619772])]}],
     'sources':[['OpenStreetMap contributors（ODbL）','https://www.openstreetmap.org/copyright']]})
    json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    f=R+'kanto.jp.json';d=json.load(open(f))
    for l in d:
        if l['id']=='kt-29003': l['paths']=[p for p in l['paths'] if max(c[0] for c in p['coords'])<139.62];print('相鉄新横浜線の線',len(l['paths']))
    json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
