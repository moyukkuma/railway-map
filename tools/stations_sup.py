#!/usr/bin/env python3
"""廃線・計画線・未成線に、OpenStreetMap の別の書き方の駅と Wikidata の廃駅・計画駅を足す。
  1) python3 tools/stations_sup.py collect <st-osm.json> <st-wd.json>   … src/stations/<地域>.json（駅の点）を作る
  2) python3 tools/stations_sup.py merge [地域…]                        … src/regions/<地域>.osm.json の路線に割り当てる
osm2src.py で取り込みなおしたときも、src/stations/<地域>.json があれば自動で割り当てる。"""
import collections,glob,json,math,os,re,sys,unicodedata
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
W=r"""railway station|railroad station|train station|metro station|subway station|tube station|tram stop|light rail station|railway halt|rail station|station|halt|depot|stop|gare ferroviaire|ancienne gare|gare|halte|arrêt|ex stazione|stazione ferroviaria|stazione|fermata|bahnhof|haltepunkt|haltestelle|hbf|bhf|bf|hp|estación de ferrocarril|antigua estación|ex estación|vieja estación|estación|estacion|apeadero|apeadeiro|estação ferroviária|estação|estació|baixador|dworzec kolejowy|dworzec|stacja kolejowa|stacja|przystanek kolejowy|przystanek|nádraží|železniční stanice|železničná stanica|železniční zastávka|zastávka|stanice|stanica|zast|vasútállomás|vasúti megállóhely|megállóhely|állomás|gara|halta|haltă|жп гара|железнодорожная станция|станция|станція|станица|остановочный пункт|вокзал|станцыя|платформа|железнодорожный вокзал|zastanek|postaja|kolodvor|stajalište|station-service|järnvägsstation|hållplats|stasjon|holdeplass|trinbræt|rautatieasema|asema|seisake|raudteejaam|jaam|dzelzceļa stacija|stacija|geležinkelio stotis|stotis|stasiun|สถานีรถไฟ|istasyonu|garı|stansiyası|ga"""
WS=sorted((w.strip() for w in W.split('|')),key=len,reverse=True)
_w=re.compile(r"(?i)(?<![\w'’-])(?:"+'|'.join(map(re.escape,WS))+r")(?![\w'’-])\.?")
JP=re.compile('[ぁ-んァ-ヶ一-龥々]')
def clean(n):
    """名前から「駅」にあたる言葉をはずす。(名前, 駅の言葉があったか)"""
    n=re.sub(r'\s*[(（\[].*?[)）\]]','',n).strip();m=_w.sub(' ',n)
    m=re.sub(r"(?i)^\s*(?:ehemalige[rs]? |ehem\. |alter |alte |stary |stará |dawny |former |gamle |gamla |de l'|de la |de |du |des |d'|di |del |della |do |da |of |old |former |ex[- ]|antigua |ancienne |vecchia )+",'',re.sub(r'\s+',' ',m).strip(' -–,.:'))
    m=re.sub('(?:火车站|火車站|車站|车站|站|駅|역)$','',m.strip())
    return (m,True) if m and m!=n else (n,False)
def norm(n):
    n=unicodedata.normalize('NFKD',clean(n)[0].lower());return re.sub(r'[\W_]','',''.join(c for c in n if not unicodedata.combining(c)))
KM=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111320
def _dist(p,a,b):
    f=math.cos(math.radians(p[1]));ax,ay,bx,by=(a[0]-p[0])*f,a[1]-p[1],(b[0]-p[0])*f,b[1]-p[1];dx,dy=bx-ax,by-ay;q=dx*dx+dy*dy
    u=0 if not q else max(0,min(1,-(ax*dx+ay*dy)/q));return math.hypot(ax+u*dx,ay+u*dy)*111320
def merge(ls,P):
    """路線の一覧 ls に駅の点 P を割り当てる（すでにある駅は足さない）。足した数を返す"""
    C=.006;g=collections.defaultdict(list);OLD=('abolished','unbuilt');NEW=('construction','planned','unbuilt');have=[];act=collections.defaultdict(list)
    for i,L in enumerate(ls):
        have.append([(s['ll'],norm(s.get('native') or s['name'])) for b in L['branches'] for s in b['stations']])
        if L['status'] in('active','freight'):
            for s in have[i]: act[int(s[0][0]//.01),int(s[0][1]//.01)].append(s)
            continue
        for p in L['paths']:
            c=p['coords']
            for a,b in zip(c,c[1:]):
                n=max(1,int(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/C)+1)
                for k in {(int((a[0]+(b[0]-a[0])*j/n)//C),int((a[1]+(b[1]-a[1])*j/n)//C)) for j in range(n+1)}: g[k].append((a,b,i))
    add=0
    for q in P:
        x,y=q['ll'];st=q['status'];ok=OLD if st in('abolished','unbuilt') else NEW;lim=q.get('r',300);near={};nn=norm(q['native'])
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for a,b,i in g.get((int(x//C)+dx,int(y//C)+dy),()):
                    if ls[i]['status'] in ok:
                        d=_dist((x,y),a,b)
                        if d<lim and d<near.get(i,9e9): near[i]=d
        if not near: continue
        if any(KM(s[0],(x,y))<150 or KM(s[0],(x,y))<900 and s[1]==nn for dx in(-1,0,1) for dy in(-1,0,1) for s in act.get((int(x//.01)+dx,int(y//.01)+dy),())): continue   # 今も使われている駅
        m=min(near.values())
        k0=add
        for i,d in near.items():
            if d>m+60 or any(KM(s[0],(x,y))<(1500 if s[1]==nn else 200) for s in have[i]): continue
            s=dict(name=q.get('ja') or q['native'],ll=[x,y],status=st if ls[i]['status']!='unbuilt' else 'unbuilt',rank=2,native=q['native'],**({'en':q['en']} if q.get('en') else {}),**({'jw':1} if q.get('ja') else {}))
            B=ls[i]['branches']
            if not B: B.append(dict(title='駅',stations=[]))
            B[-1]['stations'].append(s);have[i].append((s['ll'],nn));add+=1
        if add>k0: q['_u']=1
    return add
def load(r):
    f=R+f'stations/{r}.json';return json.load(open(f)) if os.path.exists(f) else []
LANG={k:v.split() for k,v in (x.split(':') for x in '''ua:uk|by:be ru|gr:el|bg:bg|rs:sr sr-ec|mk:mk|xk:sq sr|kr:ko|kp:ko|hk:zh-hant zh|taiwan:zh-hant zh|th:th|vn:vi|id:id|ir:fa|il:he|ge:ka|am:hy|az:az|kz:kk ru|fr:fr|ch:de fr it|at:de|be:nl fr|nl:nl|pl:pl|cz:cs|sk:sk|hu:hu|ro:ro|md:ro|it:it|es:es ca eu gl|esc:es|pt:pt|si:sl|hr:hr sh|ba:bs hr sr|me:sr|al:sq|tr:tr|dk:da|no:nb|se:sv|fi:fi|ee:et|lv:lv|lt:lt|br:pt|lu:fr|gl:da|ao:pt|mz:pt|gf:fr|re:fr'''.split('|'))}
for r in 'dn dw dm ds do'.split(): LANG[r]=['de']
for r in 'rfe rsi rur rvo rnw rkg rce rso rnc'.split(): LANG[r]=['ru']
for r in 'ar cl uy py bo pe ec co ve mx gt sv hon ni cr pa cu dr pr'.split(): LANG[r]=['es']
for r in 'tn dz ma cg ga cm ne ben tg ci bf ml sen gn mr dj'.split(): LANG[r]=['fr']
for r in 'ln jl hl nm he bj tj js sh sd zj fj gd gx hi ha hb hn ah jx sx sn sc cq gz yn gs nx qh xz xj nw sz mo'.split(): LANG[r]=['zh']
def regions(): return sorted(os.path.basename(f)[:-9] for f in glob.glob(R+'regions/*.osm.json'))
if __name__=='__main__' and sys.argv[1]=='collect':
    from shapely.geometry import Point,shape
    from shapely.prepared import prep
    O=json.load(open(sys.argv[2]));D=json.load(open(sys.argv[3]));P=[];WD=collections.defaultdict(list);C=collections.Counter()
    F=('construction','proposed','planned');X=('abandoned','disused','razed','demolished','removed','was','historic','dismantled','former')
    for x,y,t in O:
        r=t.get('railway');vals={k:t.get(k+':railway') or (t.get(k) if r==k else None) for k in F+X};z=lambda ks:next((k for k in ks if vals[k] in('station','halt','stop','tram_stop')),None)
        nm=t['name'];c,had=clean(nm);live=r in('station','halt','stop','tram_stop')
        if z(X) and not live or live and (t.get('disused')=='yes' or t.get('abandoned')=='yes'): st='abolished'
        elif z(F) and not live: st='construction' if vals['construction'] else 'planned'
        elif t.get('historic') in('railway_station','railway_halt','station') and not live or r in('historic_station','former_station','station_site','disused_station','abandoned_station') or t.get('site_type')=='railway_station': st='abolished'
        elif t.get('building')=='train_station' and not live and had and len(c)<32 and not re.search(r'(?i)muse|café|cafe|restaur|hotel|biblio|jugend|kultur|centro|waiting|building|hall\b|edificio|bâtiment|gebäude|goods|freight|toilet|platform|parking',nm): st='abolished'
        else: C['OSM 使わない']+=1;continue
        if not c or re.fullmatch(r'[\d\W]*',c) and not re.search(r'[^\W\d]',c): continue
        P.append(dict(ll=[x,y],native=c,status=st,en=clean(t['name:en'])[0] if t.get('name:en') else None,ja=t.get('name:ja') and re.sub('駅$','',t['name:ja']),wd=t.get('wikidata'),r=250 if t.get('building') and not z(X) else 300));C['OSM '+st]+=1
    grid=collections.defaultdict(list)
    for p in P: grid[int(p['ll'][0]//.01),int(p['ll'][1]//.01)].append(p)
    BW={p['wd']:p for p in P if p['wd']};PW=[]
    DEAD={'Q11639308','Q56556915','Q19860854','Q30108381','Q63065035','Q55570340','Q56651571'}   # 廃止・取り壊し・放棄・閉鎖・休止;FUT={'Q12377751':'construction','Q64728694':'planned','Q811683':'planned'}
    print(collections.Counter(v for e in D.values() for v in(e.get('P5817'),e.get('P5816')) if v).most_common(25))
    for k,e in D.items():
        l=e.get('l') or {};S={e.get('P5817'),e.get('P5816')}
        fu=next((FUT[s] for s in S if s in FUT),None) or ('planned' if e.get('P1619','')[:4]>'2026' else None)
        cl=e.get('P3999') or e.get('P576');fut_close=cl and cl[:10]>'2026-12-24'
        st=fu if fu and not cl else 'abolished' if S&DEAD or cl and not fut_close and 'Q55654238' not in S else None
        if st=='abolished' and not cl and 'Q30108381' in S: st='unbuilt'   # 取りやめになった計画の駅
        if not st: C['WD 使わない']+=1;continue
        ja=l.get('ja');ja=ja and re.sub(r'\s*[(（].*','',ja);ja=ja and re.sub('(?:停留[所場]|駅|停車場)$','',ja) or None
        if ja and not JP.search(ja): ja=None
        q=BW.get(k)
        if not q:
            ks={norm(v) for v in l.values()}-{''};x,y=e['ll']
            q=min((p for dx in(-1,0,1) for dy in(-1,0,1) for p in grid.get((int(x//.01)+dx,int(y//.01)+dy),()) if KM(p['ll'],(x,y))<900 and norm(p['native']) in ks),key=lambda p:KM(p['ll'],(x,y)),default=None)
        if q: q['ja']=q['ja'] or ja;q['en']=q['en'] or (l.get('en') and clean(l['en'])[0]);C['WD=OSM']+=1;continue
        PW.append(dict(ll=e['ll'],l=l,status=st,ja=ja,en=l.get('en') and clean(l['en'])[0],r=500));C['WD '+st]+=1
    print(C);os.makedirs(R+'stations',exist_ok=True);tot=0
    for r in regions():
        f=R+f'clip/{r}.geojson'
        if os.path.exists(f): g=shape(json.load(open(f)));a,b,c,d=g.bounds;g=prep(g)
        else:
            xs=[q for L in json.load(open(R+f'regions/{r}.osm.json')) for p in L['paths'] for q in p['coords'][::9]];a,b,c,d=min(q[0] for q in xs),min(q[1] for q in xs),max(q[0] for q in xs),max(q[1] for q in xs);g=None
        inn=lambda p:a<=p['ll'][0]<=c and b<=p['ll'][1]<=d and (g is None or g.contains(Point(p['ll'])))
        z=[{k:v for k,v in p.items() if v and k!='wd'} for p in P if inn(p)]
        for p in PW:
            if not inn(p): continue
            n=next((p['l'][k] for k in LANG.get(r,[])+['mul','en','fr','de','es','it','pt','ru','ja'] if p['l'].get(k)),None)
            if n and clean(n)[0]: z.append({k:v for k,v in dict(ll=p['ll'],native=clean(n)[0],status=p['status'],ja=p['ja'],en=p['en'],r=500).items() if v})
        # 路線の近くの点だけ残す
        T=[dict(L,branches=[dict(b,stations=list(b['stations'])) for b in L['branches']]) for L in json.load(open(R+f'regions/{r}.osm.json'))]
        k=merge(T,z)
        z=[p for p in z if p.pop('_u',0)]
        if k: json.dump(z,open(R+f'stations/{r}.json','w'),ensure_ascii=False,separators=(',',':'));tot+=k;print(r,'点',len(z),'足す駅',k,flush=True)
    print('計',tot)
elif __name__=='__main__':
    for r in sys.argv[2:] or regions():
        P=load(r)
        if P:
            f=R+f'regions/{r}.osm.json';ls=json.load(open(f));n=merge(ls,P)
            if n: json.dump(ls,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(r,n)
