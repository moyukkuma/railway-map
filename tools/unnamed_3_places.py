import osmium,glob,pickle,math,sys
sys.path.insert(0,'/home/claude/repo/tools');import localize
W={'city':12,'town':5,'county':6,'suburb':5,'quarter':2.5,'township':4,'village':1.6,'locality':1}
P=[]
for f in glob.glob('/home/claude/pbf/*-place.osm.pbf'):
    for o in osmium.FileProcessor(f,osmium.osm.NODE):
        k=o.tags.get('place');n=o.tags.get('name')
        if k in W and n and any('\u4e00'<=c<='\u9fff' for c in n): P.append((o.location.lon,o.location.lat,k,n))
from shapely.geometry import Point
from shapely.strtree import STRtree
T=STRtree([Point(p[:2]) for p in P])
import re
def pl(q,n=1):
    c=[]
    for i in T.query(Point(q).buffer(.35)):
        x,y,k,nm=P[i];d=math.hypot((x-q[0])*math.cos(math.radians(q[1])),y-q[1])*111;c.append((d/W[k],nm,d,k))
    c.sort();return c[:n]
o=pickle.load(open('/tmp/un/out.pkl','rb'))
for x in o: x['pa']=pl(x['a'],2);x['pb']=pl(x['b'],2);m=x['paths'][len(x['paths'])//2];x['pm']=pl(m,2)
pickle.dump(o,open('/tmp/un/out2.pkl','wb'))
def sp(x):
    t=x['tags'];n=max(x['n'],1);s=sum(v for k,v in t.get('service',{}).items() if k in('spur','yard','siding','crossover'));u=t.get('usage',{}).get('industrial',0);return max(s,u)>=.4*n
f=lambda v:'/'.join(f'{n}{d:.0f}' for _,n,d,k in v)
for x in sorted([x for x in o if (not x['host'] and not sp(x) and x['km']>=4.5) or (sp(x) and x['km']>=10)],key=lambda x:-x['km']): print(x['r'],x['km'],'専' if sp(x) else '支',x['a'],f(x['pa']),'→',f(x['pb']),'中',f(x['pm']),'|',x['na'][0],x['nb'][0],'|',(x['one'] or '')[:14])
