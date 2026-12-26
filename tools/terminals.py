"""線の端が別の路線の駅まで届いているのに、その駅が自分の駅一覧にない路線を探し、src/terminals.json に書く（build.py が足す）。
python3 tools/terminals.py   ※build.py を1回動かしたあとに使う（名前を直した後の路線を /tmp/railmap-tilecache から読むため）
足すのは、端から駅まで300m以内、駅のある路線の線が端から60m以内を通り、路面電車・地下鉄とふつうの鉄道の取り違えがないときだけ。"""
import collections,glob,json,os,pickle,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geomlib import merged
from gaps import fill,D,DEADS,nearest
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/';cfg=json.load(open(R+'config.json'));C={r['id']:r['country'] for r in cfg['regions']}
CITY=re.compile(r'モノレール|[Mm]onorail|市電|市内線|市内電車|市内軌道|軌道線|路面|トラム|地下鉄|メトロ|[Tt]ram|[Mm]etro|[Ss]ubway|U-Bahn|Straßenbahn|Stadtbahn|LRT|Light Rail|轨道交通|軌道交通|号线|Tranvía|Трамва|трамва|метро')
city=lambda n:bool(CITY.search(n));NO='登録がない';SKIP={('名鉄犬山線','西枇杷島'),('広電９系統','江波')}   # 線は届くが、その路線の駅ではないもの
P=collections.defaultdict(list)   # 国ごとに調べる
for r in C:
    for f in sorted(glob.glob(R+f'regions/{r}.*.json')):
        ts=f.split('.')[-2];c=[]
        if ts=='osm': c=sorted(glob.glob(f'/tmp/railmap-tilecache/t-{r}-*' if C[r] not in('日本','台湾') else f'/tmp/railmap-tilecache/l-{r}-*'),key=os.path.getmtime)[-1:]
        for l in (pickle.load(open(c[0],'rb')) if c else json.load(open(f))): P[C[r]].append((r,l))
out=collections.defaultdict(dict);n=collections.Counter()
for k,LS in P.items():
    G=collections.defaultdict(list);Q=[]
    for i,(r,l) in enumerate(LS):
        for b in l.get('branches',[]):
            for s in b['stations']: G[(round(s['ll'][0]*50),round(s['ll'][1]*50))].append((s,i))
    def near(p,lim): x,y=round(p[0]*50),round(p[1]*50);return sorted([(D(p,s['ll']),j,s,i) for a in(-1,0,1) for b in(-1,0,1) for j,(s,i) in enumerate(G.get((x+a,y+b),())) if D(p,s['ll'])<lim],key=lambda t:(t[0],t[3],t[1]))
    for i,(r,l) in enumerate(LS):
        st=[s for b in l.get('branches',[]) for s in b['stations']]
        if NO in l['name'] or not st or l['status'] in('planned','unbuilt','construction'): continue
        ps=[p for p in merged(l['paths']) if p[0]!='road'];ps+=fill(l['name'],ps);cs=[c for s,a,c in ps];dead=l['status'] in DEADS
        for j,(s,a,c) in enumerate(ps):
            if s in('planned','unbuilt','construction') or a and not dead: continue
            for e in (c[0],c[-1]):
                own=out[r].get(l['id'],[])
                if any(D(e,q['ll'])<600 for q in st) or any(D(e,o[2]['ll'])<600 for o in own): continue
                if any(m!=j and nearest(e,q,30)[0]<20 for m,q in enumerate(cs)): continue
                for d,_,q,o in near(e,300):
                    m=LS[o][1]
                    if o==i or (l['name'],q['name']) in SKIP or NO in m['name'] or city(m['name'])!=city(l['name']) or q['name'] in {x['name'] for x in st} or not dead and q.get('status')!='active' or m['status'] in('planned','unbuilt'): continue
                    if not any(nearest(e,p['coords'],80)[0]<60 for p in m['paths']): continue
                    bi,at=min(((D(b['stations'][z]['ll'],e),bi,z) for bi,b in enumerate(l['branches']) if b['stations'] for z in (0,-1)),key=lambda t:t[0])[1:]
                    out[r].setdefault(l['id'],[]).append([bi,at,{x:q[x] for x in('name','ll','status','rank') if x in q}]);n[k]+=1
                    if k=='日本': print(l['name'],'＋',q['name'],round(d),m['name'])
                    break
json.dump({r:v for r,v in out.items() if v},open(R+'terminals.json','w'),ensure_ascii=False,separators=(',',':'));print(sum(n.values()),n.most_common(25))
