#!/usr/bin/env python3
"""公開する前に、目次（index.json）と一覧（cat.json）と詳細（detail）が合っているか確かめる。ずれていれば止める。"""
import json,os,sys,random
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/docs/data/';J=lambda p:json.load(open(D+p))
I=J('index.json');C=J('cat.json');N=J('names/lines.json');K=J('count.json')['lines'];bad=[]
if not len(I['catalogs'])==len(C)==len(N)==len(K): sys.exit('まとまりの数が違います')
for n,(c,a) in enumerate(zip(I['catalogs'],C)):
    if not c['count']==len(a)==len(N[n])==len(K[n]): bad.append((c['key'],c['count'],len(a),len(N[n]),len(K[n])));continue
    for sh in {x[4] for x in a}:
        p=f"detail/{c['key']}.{sh}.json"
        d=J(p) if os.path.exists(D+p) else {}
        if {x[0] for x in a if x[4]==sh}-set(d): bad.append((p,'路線がない'))
F=[x for c in C for x in c]
for k,_ in I['stfiles']:
    s=J(f'stations/{k}.json');m=J(f'names/{k}.json')
    for n in s:
        if len(s[n])!=len(m.get(n,[])): bad.append((k,n,'駅名の数'))
        if any(i>=len(F) for x in s[n] for i in x[5]): bad.append((k,n,'路線の番号'))
if bad: sys.exit(f'データがずれています: {len(bad)} {bad[:8]}')
print('データの組み合わせ OK',len(F),'路線')
