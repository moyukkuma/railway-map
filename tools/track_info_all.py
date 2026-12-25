"""日本以外の全地域で track_info.py を走らせる。python3 tools/track_info_all.py <pbfのフォルダー> [同時に走らせる数]
地域ごとに、線の通る所をいちばん多くふくむ pbf を（足りなければ2〜3個まで）選ぶ。もうある地域はとばす。"""
import collections,glob,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import osmium
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H)+'/src/';D=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 2
cell=lambda x,y:(round(x*50),round(y*50))
def cells(f):
    o=set()
    try:
        for w in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations():
            if w.is_way() and ('railway' in w.tags or any(k.endswith(':railway') for k,_ in w.tags)):
                for n in w.nodes:
                    if n.location.valid(): o.add(cell(n.lon,n.lat))
    except Exception as e: print(f,e)
    return o
C={f:c for f in sorted(glob.glob(D+'/*.pbf')) if not f.endswith('-place.osm.pbf') and os.path.getsize(f)>400 and (c:=cells(f))};print('pbf',len(C),flush=True)
G=collections.defaultdict(list)
for r in sorted({os.path.basename(f).split('.')[0] for f in glob.glob(R+'regions/*.json')}):
    if os.path.exists(R+f'track-info/{r}.json'): continue
    want={cell(*c[:2]) for f in glob.glob(R+f'regions/{r}.*.json') for l in json.load(open(f)) for p in l['paths'] for c in p['coords']}
    near=lambda f:{c for c in want if c in C[f]};left=set(want);pick=[]
    for _ in range(3):
        f=max(C,key=lambda f:(len(left&C[f]),-len(C[f])));g=len(left&C[f])
        if g<max(3,.02*len(want)): break
        pick.append(f);left-=C[f]
    print(r,len(want),[os.path.basename(f)[:-8] for f in pick],round(1-len(left)/max(1,len(want)),2),flush=True)
    if pick: G[tuple(sorted(pick))].append(r)
def run(j):
    p=subprocess.run([sys.executable,H+'/track_info.py',','.join(j[0]),*j[1]],capture_output=True,text=True,env={**os.environ,'STEP':'20'});print(p.stdout[-1500:],p.stderr[-600:],flush=True)
J=sorted(G.items(),key=lambda j:-sum(os.path.getsize(f) for f in j[0]))
with ThreadPoolExecutor(N) as e: list(e.map(run,J))
print('ALL_DONE',flush=True)
