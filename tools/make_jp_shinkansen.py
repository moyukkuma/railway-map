"""建設中のリニア中央新幹線と北海道新幹線（札幌延伸）の線を、OpenStreetMapの建設中の線路から作る。
python3 tools/make_jp_shinkansen.py <日本の抜き出しpbf>。src/regions/{kanto,hokkaido}.osm.json に書き、もとの概略の線は *.jp.json から外す。"""
import osmium,json,math,sys,heapq,os
from shapely.geometry import LineString,Point
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/'
d=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.32
E={'chuo-shinkansen':{},'hokkaido-shinkansen-ext':{}}
for o in osmium.FileProcessor(sys.argv[1],osmium.osm.NODE|osmium.osm.WAY).with_locations():
    if o.is_node() or not o.tags: continue
    n=o.tags.get('name') or '';i='chuo-shinkansen' if '中央新幹線' in n or '山梨リニア' in n or o.tags.get('monorail')=='maglev' else 'hokkaido-shinkansen-ext' if '北海道新幹線' in n else None
    if not i or not(o.tags.get('railway') in('construction','proposed','rail') or o.tags.get('construction:railway')): continue
    q=[(round(p.lon,6),round(p.lat,6)) for p in o.nodes if p.location.valid()]
    for a,b in zip(q,q[1:]): E[i].setdefault(a,{})[b]=E[i].setdefault(b,{})[a]=d(a,b)
for i,reg in(('chuo-shinkansen','kanto'),('hokkaido-shinkansen-ext','hokkaido')):
    G=E[i];f=R+reg+'.jp.json';A=json.load(open(f));L=next((l for l in A if l['id']==i),None);g=R+reg+'.osm.json'
    if not L: L=next(l for l in json.load(open(g)) if l['id']==i)
    N=list(G);ends=[n for n in N if len(G[n])==1]
    for a in ends:   # つながっていない端どうしを結ぶ
        for b in N:
            if a!=b and b not in G[a] and d(a,b)<4: G[a][b]=G[b][a]=d(a,b)*3
    S=[s['ll'] for b in L['branches'] for s in b['stations']];s=min(N,key=lambda n:d(n,S[0]));e=min(N,key=lambda n:d(n,S[-1]));print(i,len(N),round(d(s,S[0]),1),round(d(e,S[-1]),1))
    D={s:0};B={};h=[(0,s)]
    while h:
        w,u=heapq.heappop(h)
        if u==e: break
        if w>D[u]: continue
        for v,k in G[u].items():
            if w+k<D.get(v,1e9): D[v]=w+k;B[v]=u;heapq.heappush(h,(D[v],v))
    if e not in D: print('つながらない',max(D.values()));continue
    p=[e]
    while p[-1]!=s: p.append(B[p[-1]])
    p=p[::-1];km=sum(map(d,p,p[1:]));l=LineString([S[0]]*(d(S[0],s)>.05)+p+[S[-1]]*(d(S[-1],e)>.05));print(' 長さ',round(km,1),'km')
    L['paths']=[dict(L['paths'][0],coords=[[round(x,5),round(y,5)] for x,y in l.simplify(.00005).coords])]
    for b in L['branches']:
        for t in b['stations']:
            c=l.interpolate(l.project(Point(t['ll'])));print('  ',t['name'],round(d(t['ll'],(c.x,c.y)),1),'km');t['ll']=[round(c.x,5),round(c.y,5)]
    L['summary']=L['summary'].replace('線は主な地点を結んだ概略です。','線はOpenStreetMapの建設中の線路をもとにしています。').replace('、線は駅を結んだ概略です。','す。線はOpenStreetMapの建設中の線路をもとにしています。').replace('トンネルです。線','トンネルです。線')
    if not any('openstreetmap' in x[1] for x in L['sources']): L['sources'].append(['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright'])
    O=[x for x in(json.load(open(g)) if os.path.exists(g) else []) if x['id']!=i]+[L];json.dump(O,open(g,'w'),ensure_ascii=False,separators=(',',':'))
    json.dump([x for x in A if x['id']!=i],open(f,'w'),ensure_ascii=False,separators=(',',':'))
