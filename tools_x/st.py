import json,time,urllib.request,urllib.parse,sys,re
UA='railway-map import (github.com/moyukkuma/railway-map)'
def post(u,d,h={},n=8,to=400):
    for i in range(n):
        try:
            return urllib.request.urlopen(urllib.request.Request(u,urllib.parse.urlencode(d).encode(),{'User-Agent':UA,**h}),timeout=to).read()
        except Exception as e: print('再試行',i,str(e)[:150],flush=True);time.sleep(20*(i+1))
    return None
if sys.argv[1]=='osm':
    P=['station|halt|tram_stop|stop']
    Q=[f'nwr["{k}:railway"~"^(station|halt|tram_stop|stop|yes)$"]["name"];' for k in('abandoned','disused','razed','demolished','removed','was','historic','planned','proposed','construction','dismantled','former')]
    Q+=[f'nwr["railway"="{k}"]["{k}"~"^(station|halt|tram_stop)$"]["name"];' for k in('abandoned','disused','razed','demolished','proposed','planned','construction')]
    Q+=['nwr["historic"~"^(railway_station|railway_halt|station)$"]["name"];','nwr["railway"~"^(station|halt)$"]["name"]["disused"="yes"];','nwr["railway"~"^(station|halt)$"]["name"]["abandoned"="yes"];','nwr["railway"~"^(historic_station|former_station|station_site|site|disused_station|abandoned_station)$"]["name"];','nwr["site_type"="railway_station"]["name"];']
    Q+=[f'nwr["building"="train_station"]["name"][!"railway"]({s},{w},{n},{e});' for s,w,n,e in [(-60,-180,15,180),(15,-180,75,-30),(15,-30,46,180),(46,-30,50,12),(50,-30,75,12),(46,12,75,25),(46,25,75,180)]]
    o=[];bad=[]
    for q in Q:
        r=None
        for srv in ('https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter'):
            b=post(srv,{'data':f'[out:json][timeout:300];{q}out center tags;'},n=3)
            if b:
                j=json.loads(b)
                if 'remark' in j and not j['elements']: print(j['remark'][:200]);continue
                r=j['elements'];break
        if r is None: bad.append(q);continue
        for e in r:
            c=e.get('center') or e
            if 'lon' in c: o.append([round(c['lon'],5),round(c['lat'],5),{k:v for k,v in e['tags'].items() if k=='name' or k[:5]=='name:' and k[5:] in('ja','en','ko','ko-Hani','zh','zh-Hant') or 'railway' in k or k in('historic','building','disused','abandoned','proposed','planned','construction','wikidata','start_date','end_date','station','razed','demolished')}])
        print(len(r),q[:90],flush=True);time.sleep(8)
    json.dump(o,open('extract/st-osm.json','w'),ensure_ascii=False,separators=(',',':'));print('計',len(o),'失敗',bad)
else:
    S='https://query.wikidata.org/sparql';H={'Accept':'application/sparql-results+json'}
    def q(x):
        b=post(S,{'query':x},H,n=5,to=120);return json.loads(b)['results']['bindings'] if b else []
    v=lambda r,k:r[k]['value'].rsplit('/',1)[-1] if k in r else None
    T=[v(r,'t') for r in q('SELECT DISTINCT ?t {?t wdt:P279* wd:Q55488}')]+[v(r,'t') for r in q('SELECT DISTINCT ?t {?t wdt:P279* wd:Q2175765}')]
    T=sorted(set(T)|{'Q55488','Q55678','Q928830','Q22808404','Q2175765'});print('駅の種類',len(T),flush=True)
    I={}
    for i in range(0,len(T),12):
        V=' '.join('wd:'+t for t in T[i:i+12])
        for p in('P3999','P576','P5817','P5816','P1619'):
            fl='FILTER(?v > "2026-12-24T00:00:00Z"^^xsd:dateTime)' if p=='P1619' else ''
            for r in q(f'SELECT ?s ?c ?v ?n {{VALUES ?t {{{V}}} ?s wdt:P31 ?t; wdt:{p} ?v; wdt:P625 ?c. OPTIONAL{{?s wdt:P17 ?n}} {fl}}}'):
                m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',r['c']['value'])
                if m: I.setdefault(v(r,'s'),dict(ll=[round(float(m[1]),5),round(float(m[2]),5)],n=v(r,'n')))[p]=r['v']['value'].rsplit('/',1)[-1][:10]
        print(i,len(I),flush=True);time.sleep(1)
    K=sorted(I)
    for i in range(0,len(K),50):
        b=post('https://www.wikidata.org/w/api.php',dict(action='wbgetentities',ids='|'.join(K[i:i+50]),props='labels',format='json'),n=5,to=60)
        if b:
            for k,e in json.loads(b).get('entities',{}).items(): I[k]['l']={a:x['value'] for a,x in e.get('labels',{}).items() if a in 'ja en mul de fr es it pt nl sv nb nn da fi pl cs sk hu ro bg ru uk be tr el sr hr sl et lv lt zh zh-hant ko vi th id ar he fa hi bn ca eu gl cy ga ka hy az kk'.split()}
        if i%5000==0: print('名前',i,'/',len(K),flush=True)
        time.sleep(.3)
    json.dump(I,open('extract/st-wd.json','w'),ensure_ascii=False,separators=(',',':'));print('計',len(I))
