import osmium,glob,math,pickle,json,collections
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
import sys
UK=len(sys.argv)>1;F=f'/tmp/un/{sys.argv[1]}.pkl' if UK else '/tmp/un/out.pkl';o=pickle.load(open(F,'rb'));G=[];M=[]
for f in sorted(glob.glob(('/home/claude/uk/*.osm.pbf' if sys.argv[1]=='uk' else '/home/claude/w/w-*.osm.pbf') if UK else '/home/claude/pbf/*.osm.pbf')):
    if 'place' in f: continue
    for w in osmium.FileProcessor(f).with_locations():
        if not w.is_way(): continue
        t=dict(w.tags)
        if not any('railway' in k for k in t): continue
        r=t.get('railway','')
        if not(r in('abandoned','disused','razed','dismantled') or any(k.split(':')[0] in('abandoned','disused','razed') for k in t)): continue
        c=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
        if len(c)>1: G.append(LineString(c));M.append(t)
T=STRtree(G);keep=('gauge','usage','service','alt_name','description','note','end_date','start_date','ref','railway:ref','operator','name:en','disused:railway','abandoned:railway','razed:railway','railway','historic')
for x in o:
    C={}
    for p in x['paths']:
        i=T.nearest(Point(p))
        if G[i].distance(Point(p))<.0008:
            for k in keep:
                if M[i].get(k): C.setdefault(k,collections.Counter())[M[i][k][:50]]+=1
    x['tags']={k:dict(v.most_common(2)) for k,v in C.items()}
pickle.dump(o,open(F,'wb'))
