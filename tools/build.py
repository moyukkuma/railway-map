#!/usr/bin/env python3
"""src/ のデータから、公開用の docs/tiles/*.pmtiles と docs/data/*.json を作る。
使い方: python3 tools/build.py
必要なもの: pip install tippecanoe shapely"""
import hashlib,pickle,json,os,glob,subprocess,tempfile,collections,math,datetime,shutil,sys
from shapely.geometry import LineString,MultiLineString
from shapely.ops import linemerge
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import localize,tidy,structure,cars
import branches
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SRC=ROOT+'/src/';OUT=ROOT+'/docs/'
cfg=json.load(open(SRC+'config.json'));SHARD=40
J=lambda o,p:(os.makedirs(os.path.dirname(p),exist_ok=True),json.dump(o,open(p,'w'),ensure_ascii=False,separators=(',',':')))
from gaps import fill   # 線の途切れをつなぐ
from geomlib import merged,rd,key as gkey   # 線をつなぐ処理
def LP(L):   # 建設中・計画の区間の長さ(km)。長い線は、引いた地図でも出す
    if '_lp' not in LPC.setdefault(L['id'],{}): LPC[L['id']]['_lp']=sum((((a[0]-b[0])*.85)**2+(a[1]-b[1])**2)**.5*111 for p in L['paths'] if p['status'] in('construction','planned') for a,b in zip(p['coords'],p['coords'][1:]))
    return LPC[L['id']]['_lp']
LPC={}
HS=lambda *ps:(lambda h:([h.update(open(p,'rb').read()) for p in ps],h.hexdigest()[:10])[1])(hashlib.md5())   # 中身が変わったときだけ変わる番号（ブラウザに保存したものを使い回すため）
GROUP=dict(active='a',hsr='h',freight='f',suspended='a',former='a',dedicated='b',road='b',reused='b',abolished='x',construction='p',planned='p',unbuilt='p')
NE={}
def local(region,f,ls):
    """日本語名を付ける処理は長いので、元のデータと表が同じなら前の結果を使う"""
    ps=[f,ROOT+'/tools/localize.py',*sorted(glob.glob(SRC+f'overrides/{region}[.-]*')),*[x for x in(SRC+f'clip/{region}.geojson',) if os.path.exists(x)]]
    c=f'/tmp/railmap-tilecache/l-{region}-{HS(*ps)}-{len(ls)}';os.makedirs('/tmp/railmap-tilecache',exist_ok=True)
    if not os.path.exists(c):
        with open(c+'.tmp','wb') as h: pickle.dump(localize.apply(ROOT,region,ls),h,4)
        os.replace(c+'.tmp',c)
    ls=pickle.load(open(c,'rb'));J={r['id']:r['country'] for r in cfg['regions']}
    if J.get(region) in('日本','台湾'): return ls
    k=hashlib.sha1((json.dumps([tidy.MG.get(region),sorted(tidy.FP.get(region,()))])+open(ROOT+'/tools/tidy.py').read()).encode()).hexdigest()[:12];t=c.replace('/l-','/t-')+'-'+k   # 種別と重複を直した結果
    if not os.path.exists(t):
        with open(t+'.tmp','wb') as h: pickle.dump(tidy.apply(region,ls)[0],h,4)
        os.replace(t+'.tmp',t)
    return pickle.load(open(t,'rb'))
def stations(lines):
    """同じ名前でほぼ同じ場所（約500m以内）の駅を1つにまとめる"""
    by=collections.defaultdict(list);out=[];pr=dict(active=4,freight=3,suspended=2.5,abolished=2,brt=1)
    for L in lines:
        for b in L.get('branches',[]):
            for s in b['stations']:
                x,y=s['ll'];c=math.cos(math.radians(y))
                m=next((o for o in by[s['name']] if math.hypot((o['x']-x)*c,o['y']-y)<.0045),None)
                if not m:
                    m=dict(name=s['name'],label=s.get('label') or s['name'],x=x,y=y,n=0,sx=0,sy=0,rank=9,st=None,ids=[],c=L['color'],kana=None,native=None,en=None);by[s['name']].append(m);out.append(m)
                m['sx']+=x;m['sy']+=y;m['n']+=1;m['x'],m['y']=m['sx']/m['n'],m['sy']/m['n'];m['rank']=min(m['rank'],s.get('rank',2));m['kana']=m['kana'] or s.get('kana')
                for k,v in zip(('native','en'),NE.get(id(s),())): m[k]=m[k] or v
                if L['id'] not in m['ids']: m['ids'].append(L['id'])
                if s['status'] in('active','hsr'): m.setdefault('hs',set()).add('h' if L.get('hsr') else 'f' if L['status']=='freight' else 'a')   # 高速鉄道・貨物線・在来線のどの駅か（両方もある）
                if m['st'] is None or pr.get(s['status'],0)>pr.get(m['st'],0): m['st']=s['status'];m['label']=s.get('label') or m['label'];m['c']=L['color']
    return out
_h=SRC+'osm-countries.json';HOLD={k for k,v in json.load(open(_h)).items() if v.get('hold')} if os.path.exists(_h) else set()   # 準備中の国は公開しない
cfg['regions']=[r for r in cfg['regions'] if r['id'] not in HOLD];cfg['viewGroups']=[g for g in cfg['viewGroups'] if not set(g[1])&HOLD]
_m=SRC+'freight/moved.json';MOVED=set(json.load(open(_m))) if os.path.exists(_m) else set()   # 位置をOSMのものに置き換えた路線
# OSMのタイルは大きいので、地域のまとまりごとに分ける（1ファイル100MBまで。変わらないファイルは履歴も増えない）
PART={**{r:'osm_oc' for r in 'xfj xnr xnc xcx xmp'.split()},**{r:'osm_nb' for r in 'xch xfo xgi'.split()},**{r:'osm_la' for r in 'xag xgp xmq xaw'.split()},'xgs':'osm_sa',**{r:'osm_af' for r in 'xst xcf xtd'.split()},**{r:'osm_as' for r in 'ge am az kz uz tm kg tjk mn af pk np ir iq sy lb jo il ps sa ae qa kw bh om'.split()},**{r:'osm_nb' for r in 'dk no se fi ee lv lt md is cy im'.split()},**{r:'osm_la' for r in 'hon'.split()},**{r:'osm_la' for r in 'mx gt bz sv hon ni cr pa cu dr jm tt bb kn pr'.split()},**{r:'osm_af' for r in 'eg sdn ly tn dz ma za et er dj ke ug tz mw zm zw bw na ao mz cd cg ga cm ng ne ben tg gh ci bf ml sen gn sl lr mr mg mu re swz ls so ss'.split()},**{r:'osm_in' for r in 'inn inc ine ini ins inw'.split()},**{r:'osm_ru' for r in 'rfe rsi rur rvo rnw rkg rce rso rnc'.split()},**{r:'osm_eu' for r in 'eng sct wls nir irl lu fr ch ua tr'.split()},**{r:'osm_ce' for r in 'be nl dn dw dm ds do pl by'.split()},**{r:'osm_al' for r in 'at cz it si hr ba me al'.split()},**{r:'osm_dn' for r in 'hu sk ro bg'.split()},**{r:'osm_sa' for r in 'ar cl br uy py bo pe ec co ve gy sr gf'.split()},**{r:'osm_ib' for r in 'es pt'.split()},**{r:'osm_ca' for r in 'gl sj'.split()},**{r:'osm_am' for r in 'ny sf'.split()},**{r:'osm_us' for r in 'une ugl upl use usc umt upc uak'.split()},**{r:'osm_ca' for r in 'cae caw'.split()},**{r:'osm_oc' for r in 'nz syd aue aun auw'.split()}}
tk=lambda ts,region:PART.get(region,ts) if ts=='osm' else ts
CAT=[];LNM=[];feats=collections.defaultdict(lambda:dict(lines=[],stations=[]));cats=[];ids=set();allst=[];tot=collections.Counter()
for d in('data','tiles'): shutil.rmtree(OUT+d,ignore_errors=True);os.makedirs(OUT+d)
TS={t['id'] for t in cfg['tilesets']};RG=[r['id'] for r in cfg['regions']]
# 同じ地域の中もファイル名の順にそろえる（置き場所によって順番が変わると、一覧と目次の番号がずれる）
files=sorted([f for f in sorted(glob.glob(SRC+'regions/*.json')) if os.path.basename(f).split('.')[0] not in HOLD],key=lambda f:RG.index(os.path.basename(f).split('.')[0]) if os.path.basename(f).split('.')[0] in RG else sys.exit(f'config.json の regions に無い地域です: {f}'))
JT=dict(l.rstrip('\n').split('|',1) for l in open(SRC+'jp-text.txt') if l.strip() and l[0]!='#') if os.path.exists(SRC+'jp-text.txt') else {}   # 日本の路線の説明の書き足し
TM=json.load(open(SRC+'terminals.json')) if os.path.exists(SRC+'terminals.json') else {}
for f in files:
    region,ts=os.path.basename(f)[:-5].split('.')
    if ts not in TS: sys.exit(f'config.json の tilesets に無い種類です: {f}')
    ls=[L for L in json.load(open(f)) if ts=='osm' or L['id'] not in MOVED];cat=[];ln=[]
    if ts=='osm': ls=local(region,f,ls)
    for L in ls:   # 端の駅が別の路線と共用で抜けている所（tools/terminals.py）
        for bi,at,x in TM.get(region,{}).get(L['id'],[]):
            st=L['branches'][bi]['stations'] if bi<len(L.get('branches',[])) else None
            if st is not None and x['name'] not in {q['name'] for q in st}: st.insert(0 if at==0 else len(st),dict(x))
    for L in ls: branches.apply(L)   # 本線と支線に分ける（src/branch-split.txt）
    NE.clear()   # 現地名と英語名は検索の一覧だけに入れ、路線の詳細には入れない
    for L in ls:
        for b in L.get('branches',[]):
            for s in b['stations']:
                x=s.pop('_x',None)
                if x: NE[id(s)]=x
    _t=SRC+f'track-info/{region}.json';TI=json.load(open(_t)) if os.path.exists(_t) else None;gh=collections.defaultdict(dict);gm=gk=0   # 線路のつくり（tools/track_info.py）
    sh=collections.defaultdict(dict)
    _p=SRC+f'platforms/{region}.json';PF=json.load(open(_p)) if os.path.exists(_p) else {}
    PF=cars.place(PF,region,SRC)
    for i0,L in enumerate(ls):
        i=i0;gp=[]
        if not all(isinstance(x,dict) and 'text' in x for x in L.get('future') or []): sys.exit('future は {when,text} の並びにしてください: '+L['name'])
        if L['id'] in ids: sys.exit('路線idが重複しています: '+L['id'])
        if L['id'] in('narita-shinkansen','kousou-joetsu-shinjuku','kousou-linear-osaka','kousou-dangan'): L['hsr']=True   # 計画・未成の新幹線も一覧の「高速鉄道」に入れる
        if L['id'] in JT:
            t=L.get('summary') or '';i=t.find('（ラインカラー');i=len(t) if i<0 else i;L['summary']=t[:i]+JT[L['id']]+t[i:]
        ids.add(L['id']);bb=[180,90,-180,-90];tr=1 if L.get('trunk') else 0;brt=L['kind']=='brt'
        parts=list(merged(L['paths']));np_=len(parts);parts+=fill(L['name'],parts)
        for k_,(s,a,cs) in enumerate(parts):
            for x,y in cs: bb=[min(bb[0],x),min(bb[1],y),max(bb[2],x),max(bb[3],y)]
            if TI is not None and '登録がない' not in L['name']:
                o=TI.get(gkey(cs))
                if k_<np_ and not a and s not in('planned','unbuilt'): gk+=1;gm+=o is not None
                gp.append({'s':s,**({'j':1} if k_>=np_ else {}),**({'a':1} if a else {}),'c':cs,**{q:o[q] for q in 'kvngm' if o and q in o}})
            g='b' if brt else 'h' if s=='hsr' or L.get('hsr') and s=='active' else GROUP[s]
            pr=dict(id=L['id'],n=L['name'].replace('（廃止区間）',''),s='hsr' if L.get('hsr') and s=='active' else s,c=L['color'],g=g,t=tr)
            if a: pr['a']=1
            if '登録がない' in L['name']: pr['u']=1
            feats[tk(ts,region)]['lines'].append(dict(type='Feature',properties=pr,tippecanoe=dict(minzoom=2 if tr and s!='abolished' else 3 if s in('construction','planned') and LP(L)>150 else 5),geometry=dict(type='LineString',coordinates=cs)))
        if L['status'] not in('abolished','reused'): L.setdefault('region',region);cars.apply(L,cars.pick(L,PF))   # 駅ごとの両数
        n=i0//SHARD;D={k:v for k,v in L.items() if k not in('paths','trunk','_x')};D['bbox']=[round(v,4) for v in bb]
        for b in D.get('branches',[]):
            for s in b['stations']: s['ll']=rd(s['ll'])
        sh[n][L['id']]=D
        if gp: structure.apply(L,gp);gh[n][L['id']]=gp
        ln.append((L['name'],L['id'],L.pop('_x',[])));cat.append([L['id'],L['name'],L['status'],L['color'],n]+([L.get('parent') or 0,1 if L.get('hsr') else 0] if L.get('parent') or L.get('hsr') else []))
        tot[ts]+=1
    for n,d in sh.items(): J(d,OUT+f'data/detail/{region}.{ts}.{n}.json')
    for n,d in gh.items(): J(dict(v=1,lines=d),OUT+f'data/geo/{region}.{ts}.{n}.json')
    if TI is not None and gm<.5*gk: print('線路のつくりが合わない地域です。tools/track_info.py をやり直してください:',f,gm,gk)
    CAT.append(cat);LNM.append(ln)
    allst+=[dict(m,region=region,ts=ts) for m in stations(ls)]
    cats.append(dict(key=region+'.'+ts,region=region,ts=ts,count=len(ls),v=HS(*[OUT+f'data/detail/{region}.{ts}.{n}.json' for n in sorted(sh)]),**(dict(geo=HS(*[OUT+f'data/geo/{region}.{ts}.{n}.json' for n in sorted(gh)])) if gh else {})))
# 地域やデータの種類をまたいで同じ駅があるときは、現役の駅を代表にして1つだけ描く
PR=dict(active=0,freight=1,suspended=2,brt=3,abolished=4);SG=dict(brt='b',freight='f',abolished='x',construction='p',planned='p',unbuilt='p')
by=collections.defaultdict(list);keep=[]
for m in sorted(allst,key=lambda m:(PR.get(m['st'],5),m['rank'])):
    c=math.cos(math.radians(m['y']));o=next((o for o in by[m['name']] if math.hypot((o['x']-m['x'])*c,o['y']-m['y'])<.0045),None)
    g=m.get('hs') or {SG.get(m['st'],'a')}
    if o: o['ids']+=[i for i in m['ids'] if i not in o['ids']];o['g']|=g;o['rank']=min(o['rank'],m['rank']);continue
    m['g']=set(g);by[m['name']].append(m);keep.append(m)
_n=SRC+'search-names.json';SNM=json.load(open(_n)) if os.path.exists(_n) else dict(jp={},guess={},lines={})   # 英語・ローマ字・現地名でも探せるように（tools/search_names.py）
def extra(name,native,en,hid=()):   # 「画面に出す名前<TAB>検索だけに使う綴り」
    v=[x for x in dict.fromkeys([en,native]) if x and x!=name and '|' not in x];h=[x for x in dict.fromkeys(hid) if x and x not in v]
    return ' / '.join(v)+('\t'+' '.join(h) if h else '')
def names(m):
    if m['native']: return extra(m['label'],m['native'],m['en'],[SNM['guess'].get(m['native'])])
    c=[r for r in SNM['jp'].get(m['label'],[]) if abs(r[0]-m['x'])<.02 and abs(r[1]-m['y'])<.02]
    if not c: return extra(m['label'],None,m['en'])
    r=min(c,key=lambda r:abs(r[0]-m['x'])+abs(r[1]-m['y']));return extra(m['label'],None,r[2],[r[3]])
sn=collections.defaultdict(list);LX=[]
sj=collections.defaultdict(list);IX={r[0]:i for i,r in enumerate(x for c in CAT for x in c)}   # 駅の一覧では路線を通し番号で指す
for m in keep:
    z=5 if m['rank']<2 else 8 if m['rank']==2 else 12;xy=rd([m['x'],m['y']])
    feats[tk(m['ts'],m['region'])]['stations'].append(dict(type='Feature',properties=dict(l=m['label'],r=m['rank'],s=m['st'],c=m['c'],g=''.join(sorted(m['g'])),i=','.join(m['ids'])),tippecanoe=dict(minzoom=z),geometry=dict(type='Point',coordinates=xy)))
    sj[m['region']+'.'+m['ts']].append([m['label'],*xy,m['kana'] or '',1 if m['st']=='abolished' else 0,[IX[i] for i in m['ids']]])
    sn[m['region']+'.'+m['ts']].append(names(m))
C5=lambda x,y:min(31,max(0,int((x+180)/360*32)))*32+min(31,max(0,int((1-math.asinh(math.tan(math.radians(max(-85,min(85,y)))))/math.pi)*16)))
lc=collections.defaultdict(set)   # 線の通るズーム5のタイル。引いた画面で路線を数えるため
for fs in feats.values():
    for F in fs['lines']: lc[F['properties']['id']].update(C5(*c) for c in F['geometry']['coordinates'])
SC=collections.defaultdict(collections.Counter)
for m in keep: SC[C5(m['x'],m['y'])][''.join(sorted(m['g']))]+=1
J(dict(lines=[[sorted(lc[r[0]]) for r in c] for c in CAT],st=SC),OUT+'data/count.json')
J(CAT,OUT+'data/cat.json');SF=collections.defaultdict(dict)
for n,c in enumerate(cats): c['stations']=len(sj[c['key']]);SF[tk(c['ts'],c['region']) if c['ts']=='osm' else 'jp'][n]=sj[c['key']]
for k,d in SF.items(): J(d,OUT+f'data/stations/{k}.json')
SFN=collections.defaultdict(dict)
for n,c in enumerate(cats): SFN[tk(c['ts'],c['region']) if c['ts']=='osm' else 'jp'][n]=sn[c['key']]
os.makedirs(OUT+'data/names',exist_ok=True)
for k,d in SFN.items(): J(d,OUT+f'data/names/{k}.json')
J([[extra(n,None,None,[y for q in x if '登録がない' not in q for y in(q,SNM['guess'].get(q))]+[SNM['lines'].get(i)]) for n,i,x in l] for l in LNM],OUT+'data/names/lines.json')
nmv=HS(*sorted(glob.glob(OUT+'data/names/*.json')))
stfiles=[[k,HS(OUT+f'data/stations/{k}.json')] for k in sorted(SF,key=lambda k:k!='jp')]
def cells(fs):   # 線と駅のある場所（ズーム5のタイル番号 x*32+y）。画面に入ったまとまりだけを読むため
    o=set();f=lambda x,y:(min(31,max(0,int((x+180)/360*32))),min(31,max(0,int((1-math.asinh(math.tan(math.radians(max(-85,min(85,y)))))/math.pi)*16))))
    for l in fs.values():
        for F in l:
            g=F['geometry']['coordinates'];g=[g] if F['geometry']['type']=='Point' else g
            for a,b in zip(g,g[1:] or g):
                n=1+int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/2)
                for i in range(n+1): o.add(f(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
    return sorted(x*32+y for x,y in o)
def tile(name,layers,args):
    t='/tmp/railmap-build';shutil.rmtree(t,ignore_errors=True);os.makedirs(t)   # 場所を固定する（ファイルに書かれるので、変わらない地域の中身を同じに保つ）
    a=['tippecanoe','-q','-f','-o','out.pmtiles','-n',name,*args]
    for l,fs in layers.items():
        with open(f'{t}/{l}.ndjson','w') as h: h.writelines(json.dumps(x,ensure_ascii=False)+'\n' for x in fs)
        a+=['-L',f'{l}:{l}.ndjson']
    c='/tmp/railmap-tilecache/'+HS(*[f'{t}/{l}.ndjson' for l in layers])+hashlib.md5(' '.join(a).encode()).hexdigest()[:8];os.makedirs('/tmp/railmap-tilecache',exist_ok=True)   # 中身が同じ地域は、前に作ったものを使う
    if not os.path.exists(c): subprocess.run(a,check=True,cwd=t);shutil.move(t+'/out.pmtiles',c)
    shutil.copy(c,OUT+f'tiles/{name}.pmtiles')
used=[]
for t in cfg['tilesets']:
  for i in [t['id']]+(sorted(set(PART.values())) if t['id']=='osm' else []):
    if i not in feats: continue
    tile(i,feats[i],['-Z2','-z12','-r1','-pf','-pk','-pS']);used.append(dict(t,id=i,file=f"tiles/{i}.pmtiles",v=HS(OUT+f'tiles/{i}.pmtiles'),cells=cells(feats[i])))
# 引いて見るときに、全部の国の線をまとめて出すための軽い地図（画面でオンにしたときだけ読む）
WL=[]
for fs in feats.values():
    for F in fs['lines']:
        q=F['properties'];n=q['id'];WL.append((n,F))
LK=collections.Counter()
for n,F in WL: LK[n]+=sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.3 for a,b in zip(F['geometry']['coordinates'],F['geometry']['coordinates'][1:]))
wf=[]
for n,F in WL:
    q=F['properties'];k=LK[n];z=0 if q['t'] or q['s']=='hsr' or k>400 else 1 if k>150 else 2 if k>50 else 3 if k>15 else 4
    if k<4: continue
    wf.append(dict(type='Feature',properties={x:q[x] for x in('s','c','g','u') if x in q},tippecanoe=dict(minzoom=z),geometry=F['geometry']))
tile('world',dict(lines=wf),['-Z0','-z4','-pf','--simplification=6','-ac','-ao','--drop-smallest-as-needed','-M','450000'])
land=SRC+'land.geojson'
if os.path.exists(land):
    subprocess.run(['tippecanoe','-q','-f','-o',OUT+'tiles/land.pmtiles','-l','land','-Z0','-z8','-pf','-pk','land.geojson'],check=True,cwd=SRC)
J(dict(cfg,tilesets=used,catalogs=cats,catv=HS(OUT+'data/cat.json'),countv=HS(OUT+'data/count.json'),stfiles=stfiles,nmv=nmv,landv=HS(OUT+'tiles/land.pmtiles') if os.path.exists(land) else '',worldv=HS(OUT+'tiles/world.pmtiles'),stcount=len(keep),built=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),count=sum(tot.values())),OUT+'data/index.json')
print('路線',sum(tot.values()),dict(tot),'駅',sum(c['stations'] for c in cats))
for f in sorted(glob.glob(OUT+'tiles/*')):
    mb=os.path.getsize(f)/1e6;print(f'{os.path.basename(f)} {mb:.2f}MB'+('  ← GitHubに置ける1ファイル100MBを超えています' if mb>100 else ''))
sys.stdout.flush();os.execv(sys.executable,[sys.executable,ROOT+'/tools/crossings.py',OUT])   # 交わる所の上下（メモリを空けてから）
