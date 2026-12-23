#!/usr/bin/env python3
"""src/freight/taiwan.json から台湾の貨物線を取り出して、taiwan.osm.json の末尾に足す（id が tf- の行だけ書き換える）。"""
import json,os,re,collections,hashlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
D=json.load(open(R+'src/freight/taiwan.json'));O=json.load(open(R+'src/overrides/taiwan-freight.json'));F=R+'src/regions/taiwan.osm.json'
G=collections.OrderedDict()
for w in D['ways']:
    dead=w['s']=='abolished';hit=next((k for k,v in O['lines'].items() if re.fullmatch(v['match'],w['n'] or '-')),None);st='abolished' if dead else 'freight'
    if not hit:
        if w['n'] or w['q']>=.4 or w['u'] in('tourism','main') or w['sv'] in('alley','emergency'): continue
        if not dead and w['sv']!='spur' and w['u']!='industrial': continue
        hit='名前の登録がない'+('廃線（製糖鉄道や森林鉄道など）' if dead else '引込線・専用線')+'（台湾）'
    G.setdefault((hit,st),[]).append(w['c'])
out=[]
for (n,st),cs in G.items():
    o=O['lines'].get(n,{});nm=n+('（廃止区間）' if o and st=='abolished' and (n,'freight') in G else '')
    out.append(dict(id='tf-'+hashlib.sha1((n+st).encode()).hexdigest()[:8],name=nm,operator=o.get('operator',''),kind='rail',color='#5a6b78' if st=='freight' else '#7a5f3a',colorSource='custom',status=st,region='taiwan',summary=o.get('text') or 'OpenStreetMapに名前なしで登録されている'+('廃線をまとめたものです。製糖鉄道や森林鉄道、軽便鉄道の跡を多く含みます。' if st=='abolished' else '引込線や専用線をまとめたものです。車両基地や工場へ出入りする線を含みます。'),paths=[dict(status=st,coords=c) for c in cs],branches=[],sources=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']]+o.get('src',[])))
A=[L for L in json.load(open(F)) if not L['id'].startswith('tf-')]+out
json.dump(A,open(F,'w'),ensure_ascii=False,separators=(',',':'));print(len(out),[(L['name'],L['status'],len(L['paths'])) for L in out])
