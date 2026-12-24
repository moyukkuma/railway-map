import json,re,time,urllib.request,urllib.parse
U=['https://qlever.dev/api/wikidata','https://qlever.cs.uni-freiburg.de/api/wikidata']
P='PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
def q(x):
    for i in range(6):
        for u in U:
            try:
                r=urllib.request.Request(u,urllib.parse.urlencode({'query':P+x}).encode(),{'User-Agent':'railway-map import (github.com/moyukkuma/railway-map)','Accept':'application/sparql-results+json','Content-Type':'application/x-www-form-urlencoded'})
                b=json.loads(urllib.request.urlopen(r,timeout=300).read())['results']['bindings'];print(len(b),x[:110],flush=True);return b
            except Exception as e:
                m=getattr(e,'read',lambda:b'')()[:300];print('再試行',u,str(e)[:120],m,flush=True)
        time.sleep(10*(i+1))
    raise SystemExit('失敗')
v=lambda r,k:r[k]['value'].rsplit('/',1)[-1] if k in r else None
T='VALUES ?r {wd:Q55488 wd:Q55678 wd:Q928830 wd:Q2175765 wd:Q22808404} ?s wdt:P31 ?t . ?t wdt:P279* ?r . '
I={}
for p in('P3999','P576','P5817','P5816','P1619'):
    for r in q(f'SELECT DISTINCT ?s ?c ?v WHERE {{ {T} ?s wdt:{p} ?v . ?s wdt:P625 ?c }}'):
        m=re.search(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)',r['c']['value'],re.I)
        if not m: continue
        w=v(r,'v')[:10]
        if p=='P1619' and w<'2026-12-24': continue
        I.setdefault(v(r,'s'),dict(ll=[round(float(m[1]),5),round(float(m[2]),5)]))[p]=w
print('駅',len(I),flush=True)
for p in('P3999','P576','P5817','P5816','P1619'):
    for l in 'ja en mul de fr es it pt nl sv nb da fi pl cs sk hu ro bg ru uk be tr el sr hr sl et lv lt zh zh-hant ko vi th id fa he hy ka az kk ca eu gl'.split():
        for r in q(f'SELECT DISTINCT ?s ?l WHERE {{ {T} ?s wdt:{p} ?v . ?s rdfs:label ?l . FILTER(LANG(?l)="{l}") }}'):
            k=v(r,'s')
            if k in I: I[k].setdefault('l',{})[l]=r['l']['value']
json.dump(I,open('extract/st-wd.json','w'),ensure_ascii=False,separators=(',',':'));print('計',len(I),sum('l' in e for e in I.values()))
