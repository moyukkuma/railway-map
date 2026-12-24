#!/usr/bin/env python3
"""OpenStreetMap の国別データ(.osm.pbf)から、鉄道だけを取り出して src/regions/<地域>.osm.json を作る。
使い方: python3 tools/osm2src.py south-korea-latest.osm.pbf --id kr --name 韓国
データは https://download.geofabrik.de/ などから。必要なもの: pip install osmium shapely
現役線のほか、OSMに登録されている建設中・計画・廃線も取り込む。出力は ODbL 1.0 の対象。"""
import argparse,collections,hashlib,json,math,os,re,sys
import osmium
from shapely.geometry import LineString,MultiLineString,Point,shape
from shapely.prepared import prep
from shapely.ops import linemerge
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('pbf');ap.add_argument('--id',required=True,help='地域id（英小文字。例: kr）');ap.add_argument('--name',required=True,help='画面に出す名前（例: 韓国）')
ap.add_argument('--area-stations',action='store_true',help='点でなく建物や敷地の形で登録されている駅も取り込む');ap.add_argument('--lang',default='ja',help='優先する言語（既定: ja。無ければ現地名）');ap.add_argument('--area',help='この wikidata 番号か名前の行政区域の中だけを取り込む（例: Q15174）');ap.add_argument('--routes',action='store_true',help='地下鉄・ライトレール・路面電車を運転系統（route リレーション）ごとの路線にし、停車順を使う');ap.add_argument('--spurs',action='store_true',help='引込線・専用線（service=spur）も貨物線として取り込む');ap.add_argument('--trunk-only',action='store_true',help='幹線と高速鉄道だけにする')
ap.add_argument('--split-operator',action='store_true',help='同じ名前の線を運営会社ごとに分ける（アメリカ・カナダの Subdivision など）');A=ap.parse_args()
import json as _j
for _r in _j.load(open('src/config.json'))['regions']:      # 記号の取りちがえ（湖南省 hn にホンジュラスなど）で上書きしない
    if _r['id']==A.id and _r['name']!=A.name: raise SystemExit(f"記号 {A.id} は「{_r['name']}」が使っています")
if not re.fullmatch('[a-z][a-z0-9-]*',A.id): sys.exit('--id は英小文字・数字・ハイフンで指定してください')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# src/clip/<id>.geojson があれば、その範囲だけを取り込む（切り出しデータに混ざる隣の国を除くため）
_c=f'{ROOT}/src/clip/{A.id}.geojson';CLIP=prep(shape(json.load(open(_c)))) if os.path.exists(_c) else None
if A.area:   # 行政区域の形をデータの中から取り出して使う（localize.py も使うので src/clip に残す）
    from shapely import wkb
    from shapely.ops import unary_union
    fab=osmium.geom.WKBFactory();best=None
    fp=osmium.FileProcessor(A.pbf).with_areas(osmium.filter.TagFilter(('boundary','administrative')))
    for o in fp:
        if o.is_area() and o.tags.get('boundary')=='administrative' and (o.tags.get('wikidata')==A.area or A.area in(o.tags.get('name',''),o.tags.get('name:zh',''))):
            g=wkb.loads(fab.create_multipolygon(o),hex=True);print('範囲:',o.tags.get('name'),o.tags.get('admin_level'),[round(v,2) for v in g.bounds])
            if best is None or g.area>best.area: best=g
    if best is None: print('行政区域が見つからないので、切り出しデータの全体を使います:',A.area)
    else:
        best=best.simplify(.0005).buffer(.0005,join_style=2).simplify(.0002);CLIP=prep(best);os.makedirs(ROOT+'/src/clip',exist_ok=True)
        from shapely.geometry import mapping
        json.dump(mapping(best),open(_c,'w'),separators=(',',':'))
def inside(x,y): return CLIP is None or CLIP.contains(Point(x,y))
RAIL={'rail':'鉄道','light_rail':'ライトレール','subway':'地下鉄','tram':'路面電車','narrow_gauge':'狭軌の鉄道','monorail':'モノレール','funicular':'ケーブルカー'}
SPUR='引込線・専用線'
COL={'rail':'#4a5a68','light_rail':'#1d8a7a','subway':'#2f6fc0','tram':'#b0591d','narrow_gauge':'#7a5a3a','monorail':'#7a4fb0','funicular':'#8a6d1f'}
LIFE=[('construction','construction'),('proposed','planned'),('planned','planned'),('disused','abolished'),('abandoned','abolished'),('razed','abolished'),('dismantled','abolished'),('removed','abolished'),('demolished','abolished'),('historic','abolished')]
HAN=('name:ko-Hani','name:hanja','name:ko_Hani','name:zh-Hant','name:zh')
def alt(t):
    """現地名・漢字・英語名を控えておく（あとで日本語名を付けるときの手がかり）"""
    return {k:v for k,v in dict(native=t.get('name'),han=next((t[k] for k in HAN if t.get(k)),None),en=t.get('name:en') or t.get('name:ko-Latn')).items() if v}
def nm(t): return t.get('name:'+A.lang) or t.get('name') or t.get('name:en')
def status(t):
    """(種類, 状態) を返す。鉄道でなければ None"""
    r=t.get('railway')
    if r in RAIL: return r,'freight' if t.get('usage') in('freight','industrial','military') else 'active'
    for k,s in LIFE:
        if r==k:
            q=t.get(k+':railway') or t.get(k) or 'rail';return (q if q in RAIL else 'rail'),s
        q=t.get(k+':railway')
        if q in RAIL and r is None: return q,s
def color(c): return c if c and re.fullmatch('#[0-9a-fA-F]{6}',c) else None
# 1周目：路線のリレーション（路線名・色・運営会社）
# src/cities.json に街の一覧がある地域では、街をまたいで同じ「1号線」が混ざらないように、路線の名前を「街|種類|番号」にする
_f=ROOT+'/src/cities.json';CT=json.load(open(_f)).get(A.id) if os.path.exists(_f) else None;RC={}
if CT:
    W1={}
    for o in osmium.FileProcessor(A.pbf,osmium.osm.RELATION):
        if o.tags.get('type')=='route' and o.tags.get('route') in('subway','light_rail','tram','monorail','funicular'):
            for m in [m.ref for m in o.members if m.type=='w'][:40:4]: W1.setdefault(m,[]).append(o.id)
    for o in osmium.FileProcessor(A.pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
        if o.is_way() and o.id in W1:
            q=next(((n.lon,n.lat) for n in o.nodes if n.location.valid()),None)
            if q and inside(*q):
                for r in W1[o.id]:
                    z=min(((math.hypot((q[0]-c[1])*math.cos(math.radians(q[1])),q[1]-c[2]),c[0]) for c in CT if math.hypot((q[0]-c[1])*math.cos(math.radians(q[1])),q[1]-c[2])<c[3]),default=None)
                    if z: RC.setdefault(r,z[1])
rel={};SV=collections.defaultdict(list);RS=collections.defaultdict(list);NEED=set();SI={}
for o in osmium.FileProcessor(A.pbf,osmium.osm.RELATION):
    t=dict(o.tags)
    pr={'railway':0,'tracks':1}.get(t.get('route'))
    if pr is None and t.get('route') in('subway','light_rail','tram','monorail','funicular'): pr=2
    if t.get('type')!='route' or pr is None or not nm(t): continue
    # 方向ごとに分かれた系統は「：」「→」などの前だけを使って1本にまとめる
    n=re.split(r'\s*(?:[:：]|→|=>|⇒|[(（])',nm(t))[0].strip() or nm(t)
    if CT and pr==2 and (o.id in RC or t.get('ref')) and t['route']!='funicular': n=f"{RC.get(o.id,'')}|{t['route']}|{t.get('ref') or n}"
    if A.routes and pr==2:
        SI.setdefault(n,(2,n,color(t.get('colour')),t.get('operator:'+A.lang) or t.get('operator'),dict(alt(t),**(dict(native=n) if '|' in n else {})),t['route']))
        if not SI[n][2] and color(t.get('colour')): SI[n]=SI[n][:2]+(color(t['colour']),)+SI[n][3:]
        q=[m.ref for m in o.members if m.type=='n' and m.role.startswith('stop')];q and RS[n].append(q);NEED.update(q)
        for m in o.members:
            if m.type=='w' and not m.role.startswith('platform') and n not in SV[m.ref]: SV[m.ref].append(n)
        continue
    for m in o.members:
        if m.type=='w' and (m.ref not in rel or pr<rel[m.ref][0]): rel[m.ref]=(pr,n,color(t.get('colour')),t.get('operator:'+A.lang) or t.get('operator'),alt(t))
# 2周目：線路と駅
G=collections.OrderedDict();ST=[];NP={}
def simp(cs): return [[round(x,5),round(y,5)] for x,y in LineString(cs).simplify(.00003).coords]
for o in osmium.FileProcessor(A.pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
    if o.is_node() and o.id in NEED: NP[o.id]=(o.location.lon,o.location.lat,dict(o.tags))
    if not o.tags: continue
    t=dict(o.tags)
    if o.is_node() or A.area_stations and (t.get('railway') in('station','halt') or any(t.get(x+':railway')=='station' or t.get('railway')==x and t.get(x)=='station' for x in('construction','proposed'))):
        if o.is_node(): X,Y=o.location.lon,o.location.lat
        else:
            q=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
            if not q: continue
            X,Y=(min(a for a,_ in q)+max(a for a,_ in q))/2,(min(b for _,b in q)+max(b for _,b in q))/2
        r=t.get('railway');dead=next((t.get(k+':railway') for k in('disused','abandoned','razed','dismantled','demolished','historic') if t.get(k+':railway') in('station','halt','tram_stop')),None)
        fut=None if r in('station','halt','tram_stop') or dead else next((z for k,z in(('construction','construction'),('proposed','planned'),('planned','planned')) if t.get(k+':railway') in('station','halt','tram_stop') or r==k and t.get(k) in('station','halt','tram_stop')),None)   # 建設中・計画の駅
        if (r in('station','halt','tram_stop') or dead or fut) and nm(t) and t.get('station')!='miniature' and inside(X,Y):
            ST.append((X,Y,nm(t),fut or ('abolished' if dead and r not in('station','halt','tram_stop') else 'active'),3 if (r or dead)=='tram_stop' else 2,t.get('train')=='yes' or bool(t.get('uic_ref')),dict(alt(t),**({} if o.is_node() else dict(_w=1)))))
        continue
    k=status(t)
    if not k or t.get('service') in('yard','siding','crossover') or t.get('service')=='spur' and not(A.spurs and k[0] in('rail','narrow_gauge')) or t.get('usage')=='tourism' and t.get('railway')=='miniature': continue
    ty,s=k;sp=t.get('service')=='spur'
    if sp and s=='active': s='freight'
    hs=t.get('highspeed')=='yes';tr=ty=='rail' and s=='active' and (hs or t.get('usage')=='main')
    if A.trunk_only and not tr: continue
    try: cs=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
    except osmium.InvalidLocationError: continue
    if len(cs)<2 or not inside(*cs[len(cs)//2]): continue
    R0=rel.get(o.id) if s in('active','freight') else None
    if R0 and R0[0]==2 and ty=='rail': R0=None
    for R in([SI[x] for x in SV[o.id]] if s=='active' and SV.get(o.id) else [R0]):   # 同じ線路を何本かの系統が使うときは、それぞれの路線に入れる
        # 廃線跡が道路になっている所では name は道路の名前なので使わない
        own=nm(t) if not(s=='abolished' and (t.get('highway') or t.get('building'))) else next((t[k] for k in('railway:name','abandoned:name','razed:name','old_railway_name','old_name') if t.get(k)),None)
        n=(R and R[1]) or own or '';op=(R and R[3]) or t.get('operator:'+A.lang) or t.get('operator') or ''
        if A.split_operator and n and '|' not in n and re.search(r'\b(Subdivision|Sub|District|Branch|Line|Lead|Spur|Secondary|Industrial|Main|Corridor)\b',n) and s in('active','freight'): n=f"{n} @ {op.split(';')[0].strip() or '?'}"
        dead='x' if s=='abolished' else 'p' if s in('construction','planned') else 'a'
        e=G.setdefault((n,('spur' if sp and s=='freight' else ty) if not n else '',dead),dict(ty=ty,op=collections.Counter(),col=None,hs=0,tr=0,len=0,ways=collections.defaultdict(list),alt=dict((R and R[4]) or alt(t),**(dict(native=n) if ' @ ' in n else {}))))
        L=LineString(cs).length;e['op'][op]+=L;e['len']+=L;e['hs']+=L*hs;e['tr']+=L*tr;e['col']=e['col'] or (R and R[2]) or color(t.get('colour'));e['ways'][s].append(simp(cs))
# 駅を、近く（約150m以内）を通る路線に割り当てる
C=.004;grid=collections.defaultdict(list)
for k,e in G.items():
    for s,ws in e['ways'].items():
        for w in ws:
            for a,b in zip(w,w[1:]):
                n=max(1,int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/C)+1)
                for c in {(int((a[0]+(b[0]-a[0])*i/n)//C),int((a[1]+(b[1]-a[1])*i/n)//C)) for i in range(n+1)}: grid[c].append((a,b,k))
def dist(p,a,b):
    f=math.cos(math.radians(p[1]));ax,ay,bx,by=(a[0]-p[0])*f,a[1]-p[1],(b[0]-p[0])*f,b[1]-p[1];dx,dy=bx-ax,by-ay;q=dx*dx+dy*dy
    u=0 if not q else max(0,min(1,-(ax*dx+ay*dy)/q));return math.hypot(ax+u*dx,ay+u*dy)*111320
key=lambda q:re.sub(r'^[A-Z]{2}\d+ ','',q[6].get('en') or q[2]).lower()
if A.area_stations:   # 点と形の両方で登録されている駅は、点のほうを使う
    P_=[q for q in ST if '_w' not in q[6]];ST=P_+[q for q in ST if '_w' in q[6] and not any(abs(q[0]-z[0])<.005 and abs(q[1]-z[1])<.005 and key(q)==key(z) and q[3]==z[3] for z in P_)]
SL=collections.defaultdict(dict)
for x,y,n,s,r,big,al in ST:
    lim=300 if al.pop('_w',0) else 150
    near={}
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b,k in grid.get((int(x//C)+i,int(y//C)+j),()):
                d=dist((x,y),a,b)
                if d<lim and d<near.get(k,999): near[k]=d
    if s in('construction','planned'): near={k:d for k,d in near.items() if k[2]=='p'}
    m=min(near.values(),default=0)
    for k,d in near.items():
        # 廃駅は廃線へ、現役の駅は現役の線へ。すぐ隣を通るだけの線は除く
        if d>m+60 or (s=='abolished')!=(k[2]=='x') and any((s=='abolished')==(q[2]=='x') for q in near): continue
        o=SL[k].get(n)
        if not o or r<o['rank']: SL[k][n]=dict(name=n,ll=[round(x,5),round(y,5)],status=s,rank=1 if big and len(near)>2 else r,**al)
# 運転系統の停車順（いちばん停車駅の多い系統を軸にして、ほかの系統の駅を足す）
def stop(i):
    if i not in NP or not inside(*NP[i][:2]): return None
    x,y,t=NP[i];n=nm(t);n=None if n and re.search('月台|站台|[Pp]latform|^\\d+$',n) else n;c=[(dist((x,y),q[:2],q[:2]),q) for q in ST if abs(q[0]-x)<.015 and abs(q[1]-y)<.015 and q[3]=='active']
    han=lambda z:''.join(re.findall('[\u3400-\u9fff]',z or ''));same=[q for q in c if n and han(n) and han(n)==han(q[1][2])] or [q for q in c if n and (q[1][2]==n or q[1][6].get('native')==t.get('name'))];m=min(same or ([] if n else [q for q in c if q[0]<250]),key=lambda q:q[0],default=None)
    if m: q=m[1];return dict(name=q[2],ll=[round(q[0],5),round(q[1],5)],status='active',rank=1 if q[5] else q[4],**q[6])
    return dict(name=n,ll=[round(x,5),round(y,5)],status='active',rank=2,**alt(t)) if n else None
BR={}
for n,rs in RS.items():
    seqs=[]
    for r in rs:
        q=[]
        for i in r:
            z=stop(i)
            if z and z['name'] not in [u['name'] for u in q]: q.append(z)
        if q: seqs.append(q)
    if not seqs: continue
    seqs.sort(key=len,reverse=True);main=list(seqs[0]);side=[]
    for q in seqs[1:]:
        have={u['name'] for u in main}|{u['name'] for b in side for u in b};i=0
        while i<len(q):
            if q[i]['name'] in have: i+=1;continue
            j=i
            while j<len(q) and q[j]['name'] not in have: j+=1
            pv=q[i-1]['name'] if i else None;nx=q[j]['name'] if j<len(q) else None;N=[u['name'] for u in main]
            if pv in N and nx in N and abs(N.index(pv)-N.index(nx))<4: k=min(N.index(pv),N.index(nx))+1;main[k:k]=q[i:j] if N.index(pv)<N.index(nx) else q[i:j][::-1]
            else:
                w=q[max(0,i-1):j+1] if pv or nx else q[i:j]
                if pv is None: w=w[::-1]
                side.append(w)
            i=j
    BR[n]=[dict(title='駅',stations=main)]+[dict(title='支線・ほかの系統の駅',stations=b) for b in side]
out=[];SRC_=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']];pre={'x':'廃線','p':'計画・建設中の線','a':''}
for (n,ty,d),e in G.items():
    km=0;paths=[]
    for s,ws in e['ways'].items():
        m=linemerge(MultiLineString(ws)) if len(ws)>1 else LineString(ws[0])
        for g in(m.geoms if m.geom_type=='MultiLineString' else [m]):
            cs=[list(c) for c in g.coords];paths.append(dict(status=s,coords=cs));km+=sum(dist(a,b,b) for a,b in zip(cs,cs[1:]))/1000
    if not n and km<1: continue   # 名前のない短い線（引き込み線の残りなど）は省く
    st='abolished' if d=='x' else max(e['ways'],key=lambda s:sum(len(w) for w in e['ways'][s]))
    nn=n or f'名前の登録がない{pre[d] or (SPUR if ty=="spur" else RAIL[e["ty"]])}（{A.name}）';ss=sorted(SL.get((n,ty,d),{}).values(),key=lambda s:s['name'])
    # 並び順は、いちばん長い線に沿った順
    if ss:
        g=LineString(max(paths,key=lambda p:len(p['coords']))['coords'])
        ss.sort(key=lambda s:g.project(LineString([s['ll'],s['ll'][:1]+[s['ll'][1]+1e-9]]).centroid))
    ops='、'.join(o for o,_ in e['op'].most_common(2) if o)
    L=dict(id=f"{A.id}-{hashlib.sha1('|'.join((n,ty,d)).encode()).hexdigest()[:8]}",name=nn,operator=ops,kind='rail',color=e['col'] or COL[e['ty']],colorSource='osm' if e['col'] else 'custom',status=st,region=A.id,
      summary=f"{A.name}の{RAIL[e['ty']]}。OpenStreetMapに登録されている線をそのまま取り込んだもので、複線は線路ごとに描いています。",paths=paths,branches=[dict(title='駅' if d!='x' else '近くの廃駅',stations=ss)] if ss else [],sources=SRC_,**(e['alt'] if n else {}))
    if d=='a' and n in BR: L['branches']=BR[n];L['route']=True
    if e['hs']>e['len']/2 and d=='a': L['hsr']=True
    if e['tr']>e['len']/2 and d=='a' and n: L['trunk']=True
    out.append(L)
if not out: sys.exit('鉄道が見つかりませんでした')
out.sort(key=lambda L:(not L.get('hsr'),not L.get('trunk'),L['name']))
import stations_sup;stations_sup.merge(out,stations_sup.load(A.id))   # OSMの別の書き方の廃駅と Wikidata の廃駅・計画駅
f=f'{ROOT}/src/regions/{A.id}.osm.json';json.dump(out,open(f,'w'),ensure_ascii=False,separators=(',',':'))
# config.json に地域と表示範囲を足す（もうあれば範囲だけ更新）
c=json.load(open(ROOT+'/src/config.json'));P=[p for L in out if L.get('trunk') for q in L['paths'] for p in q['coords']] or [p for L in out for q in L['paths'] for p in q['coords']]
bb=[round(v,3) for v in(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P))]
if not any(r['id']==A.id for r in c['regions']): c['regions'].append(dict(id=A.id,name=A.name,country=A.name))
c['views']=[v for v in c['views'] if v[0]!=A.id]+[[A.id,A.name,bb]]
if not any(A.id in v for _,v in c['viewGroups']): c['viewGroups'].append([A.name,[A.id]])
json.dump(c,open(ROOT+'/src/config.json','w'),ensure_ascii=False,indent=1)
print(f"{A.name}: {len(out)}路線 駅{sum(len(b['stations']) for L in out for b in L['branches'])} {os.path.getsize(f)/1e6:.1f}MB",dict(collections.Counter(L['status'] for L in out)))
print('つぎに python3 tools/build.py を実行してください')
