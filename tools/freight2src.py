#!/usr/bin/env python3
"""src/freight/jp.json（OSMから取り出した候補）を整理して、貨物線・専用線と、まだ載っていない廃線を src/regions/<地方>.osm.json に書く。
使い方: python3 tools/freight2src.py  → python3 tools/build.py"""
import json,re,glob,os,math,collections,hashlib,sys
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';sys.path.insert(0,R+'tools');from localize import order
km=lambda c:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.32 for a,b in zip(c,c[1:]))
D=json.load(open(R+'src/freight/jp.json'));RG=json.load(open(R+'src/osm-freight.json'))['jp']['against'];RN=dict(hokkaido='北海道',tohoku='東北',kanto='関東',chubu='中部',kinki='近畿',chugoku='中国',shikoku='四国',kyushu='九州')
OV=json.load(open(R+'src/overrides/jp-freight.json'))
old=[];reg=[];byid={};stn=collections.defaultdict(list);names=collections.defaultdict(set)
for r in RG:
    for t in('jp','n05'):
        for L in json.load(open(f'{R}src/regions/{r}.{t}.json')):
            byid[L['id']]=(r,t,L);names[r].add(re.sub('^JR','',L['name']))
            for p in L['paths']:
                if len(p['coords'])>1: old.append(LineString(p['coords']));reg.append(r)
            for b in L['branches']:
                for s in b['stations']: stn[s['name']].append(s['ll'])
T=STRtree(old);
def region(c):   # おおまかな地方分け（既存の路線は地方をまたぐので、位置で決める）
    x,y=c
    if y>41.58 or y>41.35 and x<140.6: return 'hokkaido'
    if y>37 and x>139.6 or y>36.86 and x>140.6: return 'tohoku'
    if y<37.1 and (x>139 or x>138.4 and y>36): return 'kanto'
    if x<=130.97 and y<33.97 or x<132.1 and y<33.8: return 'kyushu'
    if 133.4<x<134.8 and y<34.36 or 132.3<x<134.8 and y<34.1: return 'shikoku'
    if x<134.25: return 'chugoku'
    if x<136 and y<35.75 or x<136.45 and 34.95<y<35.5: return 'kinki'
    return 'chubu'
FR=re.compile(OV['freight']);NO=re.compile(OV['exclude']);U=re.compile('未成|未開業|未完成')
def norm(n):
    n=n.split(';')[0].strip()
    for a,b in OV['rename'].items():
        if re.fullmatch(a,n): return b
    n=re.sub('^JR(?!貨物)','',n);n=re.sub(r'[(（]?[~〜～]\d{4}[)）]?$','',n);n=re.sub('(線路跡|廃線跡|線跡|路跡|跡地|跡|遺構)$',lambda m:'線' if m[1]=='線跡' else '',n);n=re.sub(r'\s*[(（](未成線?|未成区間|廃線|廃線区間|廃線跡|休止|旧線)[)）]','',n);n=re.sub('未成区間$','',n)
    return n.strip()
G=collections.OrderedDict();rep=collections.defaultdict(list)
for w in D['ways']:
    fo=next((z for z in OV.get('force',[]) if w['n']==z['name'] and w['q']<=z['q'] and z['box'][0]<w['c'][0][0]<z['box'][2] and z['box'][1]<w['c'][0][1]<z['box'][3]),None)
    raw=fo['to'] if fo else w['n'] or (w['r'] or [''])[0];n=norm(raw);dead=w['s']=='abolished';un=bool(U.search(raw));ln=km(w['c'])
    if raw and NO.search(raw) and not fo: continue
    f=w['u'] in('freight','industrial','military') or w['m']=='freight' or bool(raw and FR.search(raw))
    if n in OV['replace']: rep[OV['replace'][n]].append(w);continue
    if fo: st='abolished' if dead else 'freight'
    elif not dead:
        if raw and not FR.search(raw) and w['u'] in('main','branch','','tourism','test') : 
            if raw not in OV['keep']: continue
        elif raw and w['q']>=.4 and not FR.search(raw): continue
        if not raw:
            if w['q']>=.4 or w['u'] in('main','branch','test'): continue
            if w['u']=='tourism' or not w['u'] and w['sv']!='spur': continue
        st='freight' if raw not in OV['keep'] else OV['keep'][raw]
    else:
        if w['q']>=.4: continue
        st='unbuilt' if un else 'abolished'
    if raw and not n: n=raw
    m=w['c'][len(w['c'])//2];r=region(m)
    bx=next((b[4] for b in OV['boxes'] if b[0]<m[0]<b[2] and b[1]<m[1]<b[3]),None) if not raw and not dead else None
    if bx: n=bx;st='freight'
    elif not raw: n=f"名前の登録がない{'廃線' if dead else '引込線・専用線'}（{RN[r]}）"
    G.setdefault((r,n,st),dict(ways=[],op=collections.Counter(),g=set(),f=0,km=0,raw=raw or bx))
    e=G[r,n,st];e['ways'].append(w);e['op'][w['op']]+=ln;e['f']+=f*ln;e['km']+=ln;e['g'].add(w['g'])
P=[s for s in D['stations'] if s[4]!='yard'];PT=STRtree([Point(s[0],s[1]) for s in P])
def stations(ws,dead,near):
    o={}
    for w in ws:
        g=LineString(w['c'])
        for j in PT.query(g.buffer(.0012)):
            s=P[j];n=re.sub('駅$|停車場$','',s[2]);d=g.distance(Point(s[0],s[1]))
            if d>.0012 or bool(s[3])!=dead and not(dead is False and '貨物' in n) or n in o: continue
            if '貨物' not in n and any(math.hypot(a[0]-s[0],a[1]-s[1])<.006 for a in stn.get(n,())) and not near: continue   # 旅客駅は、旅客線のほうに載っている
            o[n]=dict(name=n,ll=s[:2],status='abolished' if s[3] else 'freight',rank=2,**({'kana':s[5]} if s[5] else {}))
    return order(list(o.values()))
out=collections.defaultdict(list);S=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']];tot=collections.Counter()
def color(n): h=int(hashlib.sha1(n.encode()).hexdigest(),16);return ['#5a6b78','#6b5a4a','#4f6b5a','#6a5873','#7a5f3a','#4a6278'][h%6]
for (r,n,st),e in G.items():
    un='登録がない' in n
    if not un and e['km']<OV['min'].get(st,.5): 
        if e['km']<.3 or st!='freight': continue
    nm=n
    if re.sub('^JR','',n) in names[r] and st!='freight': nm=n+(' 未成区間' if st=='unbuilt' else ' 旧線・別区間')
    elif re.sub('^JR','',n) in names[r]: nm=n+' 貨物線'
    op='、'.join(o for o,_ in e['op'].most_common(2) if o);g={x for x in e['g'] if x and x!='1067'}
    ss=[] if un and st=='freight' else stations(e['ways'],st!='freight',False)
    T_=OV['text'].get(n,{})
    kind='製鉄所の構内で原料や製品を運ぶ鉄道' if '構内鉄道' in n else '貨物線・専用線' if st=='freight' else '未成線' if st=='unbuilt' else '貨物線・専用線の廃線' if e['f']>e['km']/2 else '廃線'
    summ=T_.get('text') or (f'OpenStreetMapに名前なしで登録されている{"廃線" if st!="freight" else "引込線や専用線"}をまとめたものです。'+('車両基地や工場、貨物駅へ出入りする線を含みます。' if st=='freight' else '') if un else f'{kind}です。'+('旅客列車は走りません。' if st=='freight' else '')+f'線の位置はOpenStreetMapによります（登録されている長さは約{e["km"]:.1f}km）。'+('廃止の時期は確かめられていません。' if st=='abolished' else ''))
    if n=='八戸臨海鉄道線':
        a,b=[[s[0],s[1]] for q in('八戸貨物','北沼') for s in P if s[2]==q][:2];L0=[dict(status='freight',coords=[a,b],approx=1)];ss=[dict(name=q,ll=l,status='freight',rank=2) for q,l in(('八戸貨物',a),('北沼',b))]
    else: L0=[]
    if g and not un: summ+=f'軌間は{"・".join(sorted(g))}mm。'
    L=dict(id='jf-'+hashlib.sha1('|'.join((r,n,st)).encode()).hexdigest()[:8],name=nm,operator=T_.get('operator') or op,kind='rail',color=T_.get('color') or color(n),colorSource='custom',status=st,region=r,summary=summ,paths=L0+[dict(status=st,coords=w['c']) for w in e['ways']],branches=[dict(title='駅' if st=='freight' else '駅跡',stations=ss)] if ss else [],sources=S+T_.get('src',[]))
    if T_.get('nickname'): L['nickname']=T_['nickname']
    out[r].append(L);tot[st]+=1
# いままで概略で描いていた線を、OSMに登録されている位置に置き換える
moved=set()
for i,ws in rep.items():
    if i not in byid: i=='_' or print('置き換え先が無い:',i);continue
    r,t,L=byid[i]
    if t=='n05': print('N05由来は混ぜない:',i);continue
    a=sum(km(p['coords']) for p in L['paths']);b=sum(km(w['c']) for w in ws)
    print('置き換え',L['name'],round(a,1),'→',round(b,1))
    if b<a*.45: print('  短すぎるので見送り');continue
    st0=collections.Counter(p['status'] for p in L['paths']).most_common(1)[0][0]
    L=dict(L,paths=[dict(status=st0,coords=w['c']) for w in ws],sources=L['sources']+S,summary=re.sub('線は[^。]*概略です。','線の位置はOpenStreetMapによります（登録のない区間は概略です）。',L['summary']))
    g=[LineString(w['c']) for w in ws]
    for br in L['branches']:
        for s in br['stations']:   # 概略の駅位置も、近ければ線の上へ寄せる
            p=Point(s['ll']);h=min(g,key=lambda x:x.distance(p))
            if .0015<h.distance(p)<.03 and s['status']!='active': q=h.interpolate(h.project(p));s['ll']=[round(q.x,5),round(q.y,5)]
    from shapely.ops import unary_union,linemerge
    u=unary_union(g).buffer(.012);left=unary_union([LineString(q['coords']) for q in byid[i][2]['paths']]).difference(u)   # OSMに無い区間は、いままでの概略の線を残す
    for h in(left.geoms if hasattr(left,'geoms') else [left]):
        if h.length>.02: L['paths'].append(dict(status=st0,approx=True,coords=[[round(x,5),round(y,5)] for x,y in h.coords]));print('  概略で残す',round(h.length*100,1),'km')
    out[r].append(L);moved.add(i)
for r in RG:
    f=f'{R}src/regions/{r}.osm.json';keep=[L for L in json.load(open(f)) if L['id'].startswith('brt-')] if os.path.exists(f) else []
    json.dump(keep+out[r],open(f,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(sorted(moved),open(R+'src/freight/moved.json','w'))
print(dict(tot),{r:len(v) for r,v in out.items()})
