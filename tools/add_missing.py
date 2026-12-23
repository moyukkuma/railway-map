"""前に取り込んだ地域で漏れていた、建物や敷地の形で登録されている駅と、引込線・専用線を足す。
python3 tools/add_missing.py <pbf> <地域id…> [--spurs]。src/regions/<id>.osm.json に書き足す（取り込み直さないので、線の割り当て表はそのまま使える）。"""
import osmium,json,math,os,re,sys,hashlib
from shapely.geometry import shape,Point,LineString,MultiLineString
from shapely.ops import linemerge
from shapely.prepared import prep
from shapely.strtree import STRtree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/';pbf=sys.argv[1];SP='--spurs' in sys.argv;rs=[a for a in sys.argv[2:] if a[0]!='-']
HAN=('name:ko-Hani','name:hanja','name:ko_Hani','name:zh-Hant','name:zh');ST=[];SG=[];LT=('disused','abandoned','razed','demolished','historic')
for o in osmium.FileProcessor(pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations():
    if o.is_node() or not o.tags: continue
    t=dict(o.tags);q=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
    if len(q)<2: continue
    dead=False   # 廃駅の建物は、いまは店や家の名前になっているものが多いので使わない
    if (t.get('railway') in('station','halt') or dead) and t.get('name') and t.get('station')!='miniature':
        ST.append(((min(a for a,_ in q)+max(a for a,_ in q))/2,(min(b for _,b in q)+max(b for _,b in q))/2,t,'abolished' if dead and t.get('railway') not in('station','halt') else 'active'))
    if SP and t.get('railway') in('rail','narrow_gauge') and t.get('service')=='spur': SG.append(q)
key=lambda s:re.sub(r'[\s·・]|역$|站$|駅$|railway|station','',s.lower())
for r in rs:
    f=R+f'regions/{r}.osm.json';A=json.load(open(f));c=f'{R}clip/{r}.geojson';C=prep(shape(json.load(open(c)))) if os.path.exists(c) else None
    P=[(LineString(p['coords']),i,p['status']) for i,l in enumerate(A) if '引込線' not in l['name'] for p in l['paths'] if len(p['coords'])>1];T=STRtree([p[0] for p in P])
    old=[(s['ll'],key(s.get('native') or s['name'])) for l in A for b in l['branches'] for s in b['stations']];n=0;new=[]
    for x,y,t,s in ST:
        if C and not C.contains(Point(x,y)): continue
        u=re.search('建设中|在建|未开放',t['name']);t['name']=re.sub(r'[（(](建设中|在建|未开放)[）)]','',t['name'])
        if re.search('口$|廠房|汽车站|^T\\d',t['name']): continue
        k=key(t['name'])
        if any(abs(a[0]-x)<.02 and abs(a[1]-y)<.015 and (z==k or k in z or z in k) for a,z in old) or any(abs(a[0]-x)<.0015 and abs(a[1]-y)<.0015 for a,_ in old): continue
        near={};pst=set()
        for i in T.query(Point(x,y).buffer(.004)):
            g,j,ps=P[i];w=g.distance(Point(x,y))
            if w<.003 and (ps=='abolished')==(s=='abolished'): near[j]=min(w,near.get(j,9));pst.add(ps)
        if not near: continue
        s='construction' if u or pst<={'construction','planned'} else s
        al={a:b for a,b in dict(native=t['name'],han=next((t[h] for h in HAN if t.get(h)),None),en=t.get('name:en')).items() if b}
        for j in near:
            l=A[j]
            if not l['branches']: l['branches'].append(dict(title='駅',stations=[]))
            l['branches'][0]['stations'].append(dict(name=t.get('name:ja') or t['name'],ll=[round(x,5),round(y,5)],status=s,rank=2,**al))
        old.append(((x,y),k));n+=1;new.append(t['name'])
    km=0
    if SP and not any('引込線' in l['name'] for l in A):
        nm=json.load(open(R+'osm-countries.json'))[r]['name'];g=[LineString(q).simplify(.00003) for q in SG if not C or C.contains(Point(q[len(q)//2]))]
        if g:
            m=linemerge(MultiLineString(g)) if len(g)>1 else g[0];ps=[dict(status='freight',coords=[[round(a,5),round(b,5)] for a,b in x.coords]) for x in getattr(m,'geoms',[m])];km=sum(x.length for x in g)*95
            A.append(dict(id=f"{r}-{hashlib.sha1(b'spur').hexdigest()[:8]}",name=f'名前の登録がない引込線・専用線（{nm}）',operator='',kind='rail',color='#4a5a68',colorSource='custom',status='freight',region=r,summary=f'{nm}の工場や港への線。OpenStreetMapに登録されている線をそのまま取り込んだものです。',paths=ps,branches=[],sources=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']]))
    json.dump(A,open(f,'w'),ensure_ascii=False,separators=(',',':'));print(r,'駅',n,new[:12],'引込線',round(km),'km')
