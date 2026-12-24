"""取り込みのときに落ちた線（範囲の外側の海の上・埋め立て地・国境ぎわ、dismantled と登録された廃線など）を探して、いちばん近い地域に書き足す。
python3 tools/add_gaps.py <pbfの置き場…> [--write]。地図の線から約1km以内にあるものは、すでにあるものとみなす。"""
import collections,glob,hashlib,json,math,os,re,sys
import osmium
from shapely import STRtree
from shapely.geometry import shape,Point,LineString,MultiLineString
from shapely.ops import linemerge
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/';W='--write' in sys.argv;DIR=[a for a in sys.argv[1:] if a[0]!='-']
C=json.load(open(R+'osm-countries.json'));BY=collections.defaultdict(list)
for i,c in C.items():
    if os.path.exists(f'{R}regions/{i}.osm.json'): BY[c['url'].split('/')[-1].replace('-latest.osm.pbf','')].append(i)
have=set()
def cells(c):
    for a,b in zip(c,c[1:]):
        n=max(1,int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/.008)+1)
        for i in range(n+1): yield int((a[0]+(b[0]-a[0])*i/n)//.01),int((a[1]+(b[1]-a[1])*i/n)//.01)
for f in glob.glob(R+'regions/*.json'):
    for l in json.load(open(f)):
        for p in l['paths']: have.update(cells(p['coords']))
V={'rail':'鉄道','light_rail':'ライトレール','subway':'地下鉄','tram':'路面電車','narrow_gauge':'狭軌の鉄道','monorail':'モノレール','funicular':'ケーブルカー'}
K={'construction':'construction','proposed':'planned','planned':'planned','disused':'abolished','abandoned':'abolished','razed':'abolished','dismantled':'abolished','removed':'abolished','demolished':'abolished','historic':'abolished'}
COL={'rail':'#4a5a68','light_rail':'#1d8a7a','subway':'#2f6fc0','tram':'#b0591d','narrow_gauge':'#7a5a3a','monorail':'#7a4fb0','funicular':'#8a6d1f'}
def kind(t):
    r=t.get('railway')
    if r in V: return r,'freight' if t.get('usage') in('freight','industrial','military') else 'active'
    for k,s in K.items():
        q=t.get(k+':railway')
        if r==k: q=q or t.get(k) or 'rail';return (q if q in V else 'rail'),s
        if q in V and r is None: return q,s
tot=0;NO=[]
for d in DIR:
  for f in sorted(glob.glob(d)):
    src=re.sub(r'^w-|^uk-|\.osm\.pbf$','',os.path.basename(f));rs=BY.get(src,[])
    if not rs: continue
    cl=[(shape(json.load(open(f'{R}clip/{r}.geojson'))) if os.path.exists(f'{R}clip/{r}.geojson') else None,r) for r in rs];G=collections.defaultdict(list)
    for o in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations():
        if not o.is_way(): continue
        t=dict(o.tags);k=kind(t)
        if not k or t.get('service') in('yard','siding','crossover') or t.get('usage')=='tourism' and t.get('railway')=='miniature': continue
        q=[[n.lon,n.lat] for n in o.nodes if n.location.valid()]
        if len(q)<2: continue
        m=q[len(q)//2];c=(int(m[0]//.01),int(m[1]//.01))
        if any((c[0]+i,c[1]+j) in have for i in(-1,0,1) for j in(-1,0,1)): continue
        r,dd=next(((r,0) for g,r in cl if g is None),None) or min(((r,g.distance(Point(m))) for g,r in cl),key=lambda x:x[1])
        km=sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1]) for a,b in zip(q,q[1:]))*111.3
        n='' if k[1]=='abolished' and (t.get('highway') or t.get('building')) else t.get('name:ja') or t.get('name') or ''
        if dd>(9 if src.startswith('far-east') else .45): NO.append((round(km,2),src,m,n,k));continue
        G[r,n,k[1],k[0]].append((q,km,t))
    for r in {k[0] for k in G}:
        F=f'{R}regions/{r}.osm.json';A=json.load(open(F));add=0;N=[]
        for (r_,n,s,ty),ws in G.items():
            if r_!=r: continue
            km=sum(w[1] for w in ws)
            if km<(.5 if n else 1): continue
            m=linemerge(MultiLineString([LineString(w[0]).simplify(.00003) for w in ws])) if len(ws)>1 else LineString(ws[0][0]).simplify(.00003)
            ps=[dict(status=s,coords=[[round(a,5),round(b,5)] for a,b in x.coords]) for x in getattr(m,'geoms',[m])];nm=C[r]['name'];t=ws[0][2]
            nn=n or f"名前の登録がない{'廃線' if s=='abolished' else '計画・建設中の線' if s in('planned','construction') else V[ty]}（{nm}）"
            old=next((l for l in A if (l.get('native')==n and n or l['name']==nn) and (l['status']=='abolished')==(s=='abolished')),None)
            if old: old['paths']+=ps
            else:
                l=dict(id=f"{r}-{hashlib.sha1(('gap|'+nn+'|'+s).encode()).hexdigest()[:8]}",name=nn,operator=t.get('operator','') if n else '',kind='rail',color=COL[ty],colorSource='custom',status=s,region=r,summary='OpenStreetMapに登録されている線をそのまま取り込んだものです。',paths=ps,branches=[],sources=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']])
                if n: l['native']=t.get('name');l.update({'en':t['name:en']} if t.get('name:en') else {})
                A.append(l)
            for p in ps: have.update(cells(p['coords']))
            add+=km;N.append((round(km,1),n or '(名なし)',s,[round(v,2) for v in ps[0]['coords'][0]]))
        if add:
            tot+=add;print(r,round(add,1),'km',sorted(N,reverse=True)[:8],flush=True)
            if W: json.dump(A,open(F,'w'),ensure_ascii=False,separators=(',',':'))
print('計',round(tot),'km');json.dump(NO,open('/tmp/gaps_no.json','w'),ensure_ascii=False)
print('どの地域からも遠い線:',sorted(NO,key=lambda x:-x[0])[:40])
