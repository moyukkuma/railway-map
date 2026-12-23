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
ap.add_argument('--lang',default='ja',help='優先する言語（既定: ja。無ければ現地名）');ap.add_argument('--area',help='この wikidata 番号か名前の行政区域の中だけを取り込む（例: Q15174）');ap.add_argument('--spurs',action='store_true',help='引込線・専用線（service=spur）も貨物線として取り込む');ap.add_argument('--trunk-only',action='store_true',help='幹線と高速鉄道だけにする')
A=ap.parse_args()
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
LIFE=[('construction','construction'),('proposed','planned'),('planned','planned'),('disused','abolished'),('abandoned','abolished'),('razed','abolished'),('demolished','abolished'),('historic','abolished')]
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
rel={}
for o in osmium.FileProcessor(A.pbf,osmium.osm.RELATION):
    t=dict(o.tags)
    pr={'railway':0,'tracks':1}.get(t.get('route'))
    if pr is None and t.get('route') in('subway','light_rail','tram','monorail','funicular'): pr=2
    if t.get('type')!='route' or pr is None or not nm(t): continue
    # 方向ごとに分かれた系統は「：」「→」などの前だけを使って1本にまとめる
    n=re.split(r'\s*(?:[:：]|→|=>|⇒|[(（])',nm(t))[0].strip() or nm(t)
    for m in o.members:
        if m.type=='w' and (m.ref not in rel or pr<rel[m.ref][0]): rel[m.ref]=(pr,n,color(t.get('colour')),t.get('operator:'+A.lang) or t.get('operator'),alt(t))
# 2周目：線路と駅
G=collections.OrderedDict();ST=[]
def simp(cs): return [[round(x,5),round(y,5)] for x,y in LineString(cs).simplify(.00003).coords]
for o in osmium.FileProcessor(A.pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
    if not o.tags: continue
    t=dict(o.tags)
    if o.is_node():
        r=t.get('railway');dead=next((t.get(k+':railway') for k in('disused','abandoned','razed','demolished','historic') if t.get(k+':railway') in('station','halt','tram_stop')),None)
        if (r in('station','halt','tram_stop') or dead) and nm(t) and t.get('station')!='miniature' and inside(o.location.lon,o.location.lat):
            ST.append((o.location.lon,o.location.lat,nm(t),'abolished' if dead and r not in('station','halt','tram_stop') else 'active',3 if (r or dead)=='tram_stop' else 2,t.get('train')=='yes' or bool(t.get('uic_ref')),alt(t)))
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
    R=rel.get(o.id) if s in('active','freight') else None
    if R and R[0]==2 and ty=='rail': R=None
    # 廃線跡が道路になっている所では name は道路の名前なので使わない
    own=nm(t) if not(s=='abolished' and (t.get('highway') or t.get('building'))) else next((t[k] for k in('railway:name','abandoned:name','razed:name','old_railway_name','old_name') if t.get(k)),None)
    n=(R and R[1]) or own or '';op=(R and R[3]) or t.get('operator:'+A.lang) or t.get('operator') or ''
    dead='x' if s=='abolished' else 'p' if s in('construction','planned') else 'a'
    e=G.setdefault((n,('spur' if sp and s=='freight' else ty) if not n else '',dead),dict(ty=ty,op=collections.Counter(),col=None,hs=0,tr=0,len=0,ways=collections.defaultdict(list),alt=(R and R[4]) or alt(t)))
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
SL=collections.defaultdict(dict)
for x,y,n,s,r,big,al in ST:
    near={}
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b,k in grid.get((int(x//C)+i,int(y//C)+j),()):
                d=dist((x,y),a,b)
                if d<150 and d<near.get(k,999): near[k]=d
    m=min(near.values(),default=0)
    for k,d in near.items():
        # 廃駅は廃線へ、現役の駅は現役の線へ。すぐ隣を通るだけの線は除く
        if d>m+60 or (s=='abolished')!=(k[2]=='x') and any((s=='abolished')==(q[2]=='x') for q in near): continue
        o=SL[k].get(n)
        if not o or r<o['rank']: SL[k][n]=dict(name=n,ll=[round(x,5),round(y,5)],status=s,rank=1 if big and len(near)>2 else r,**al)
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
    if e['hs']>e['len']/2 and d=='a': L['hsr']=True
    if e['tr']>e['len']/2 and d=='a' and n: L['trunk']=True
    out.append(L)
if not out: sys.exit('鉄道が見つかりませんでした')
out.sort(key=lambda L:(not L.get('hsr'),not L.get('trunk'),L['name']))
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
