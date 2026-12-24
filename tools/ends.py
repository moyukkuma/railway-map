#!/usr/bin/env python3
"""番号や符号だけの線に、両端の町の名前を付けて eu-named.txt の行を作る。  python3 tools/ends.py <地域> <町のpbf> <名前の正規表現> <国の言い方>"""
import json,math,re,sys,osmium,eu_kana
from make_in_overrides import col
r,pb,rx,w=sys.argv[1:5];mn=float(sys.argv[5]) if len(sys.argv)>5 else 8
F={'ro':lambda q,l:eu_kana.romanian(q),'br':lambda q,l:eu_kana.portug(q)}.get(r,lambda q,l:eu_kana.spanish(q,l))
P=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if t.get('place') in('city','town','village') and t.get('name'): P.append((t['name'],n.location.lon,n.location.lat,{'city':3,'town':2}.get(t['place'],1)))
H().apply_file(pb)
d=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.32
for l in json.load(open(f'/home/claude/repo/src/regions/{r}.osm.json')):
    k=l.get('native') or l['name'];m=re.fullmatch(rx,k)
    if not m: continue
    S=[(s.get('native') or s['name'],*s['ll'],2) for b in l['branches'] for s in b['stations']]
    C=[p for x in l['paths'] for p in x['coords']][::3];km=sum(d(a,b) for x in l['paths'] for a,b in zip(x['coords'],x['coords'][1:]))
    if km<mn: continue
    a=max(C,key=lambda p:d(p,C[0]));b=max(C,key=lambda p:d(p,a));z=[min(P+S,key=lambda p:d(p[1:3],q)-(p[3]-1)*2) for q in(b,a)]
    n=[re.sub('（旧駅）|・?駅$','',F(x[0],(x[1],x[2])) or x[0]) for x in z]
    if n[0]==n[1]: continue
    c=(m[1] if m.groups() and m[1] else k).strip();dead=l['status']=='abolished'
    print(f"{r}~{re.escape(k)}~{n[0]}〜{n[1]}{'の昔の線' if dead else '線'}（{c}）~{col(r+k)}~{w%c}{'いまは列車の走らない線です。' if dead else ''}")
