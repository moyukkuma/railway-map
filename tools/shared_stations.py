"""日本の路線の駅を station_database の駅順と突き合わせ、ほかの路線と共用で抜けている駅を足し、順番をそろえる。
python3 tools/shared_stations.py <station_database を置いたフォルダー> [--write]"""
import collections,glob,json,os,re,sys,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gaps import D
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/';B=sys.argv[1]+'/out/main/'
N=lambda s:unicodedata.normalize('NFKC',re.sub(r'\(.*?\)|（.*?）','',s)).replace('ヶ','ケ').replace('ヵ','カ').replace(' ','')
AL={'IGRいわて銀河鉄道':'いわて銀河鉄道','仙台市地下鉄南北線':'仙台市営地下鉄南北線','仙台市地下鉄東西線':'仙台市営地下鉄東西線'}
SL=collections.defaultdict(list)
for l in json.load(open(B+'line.json')): SL[N(l['name']).replace('JR','')].append((l['closed'],json.load(open(B+f"line/{l['code']}.json"))['station_list']))
A={r:json.load(open(R+r+'.jp.json')) for r in 'hokkaido tohoku kanto chubu kinki chugoku shikoku kyushu'.split()}
G=collections.defaultdict(list)
for r in A:
    for l in A[r]:
        for b in l['branches']:
            for s in b['stations']: G[N(s['name'])].append((s,l['name']))
LL=lambda s:[s['lng'],s['lat']]
def put(st,x):
    """順番の分からない駅は、遠回りがいちばん少ない所に入れる"""
    if len(st)<2: st.append(x);return
    c=[(D(st[0]['ll'],x['ll']),0),(D(st[-1]['ll'],x['ll']),len(st))]+[(D(a['ll'],x['ll'])+D(x['ll'],b['ll'])-D(a['ll'],b['ll']),i+1) for i,(a,b) in enumerate(zip(st,st[1:]))];st.insert(min(c,key=lambda t:t[0])[1],x)
for r in A:
    for l in A[r]:
        if l['status'] in('abolished','planned','unbuilt','construction'): continue
        nm=l['name'];m=SL.get(N(AL.get(nm,nm)).replace('JR',''))
        if not m: continue
        ab=[b for b in l['branches'] if sum(s['status']!='abolished' for s in b['stations'])>1]
        if not ab: continue
        have={N(s['name']) for b in ab for s in b['stations']};full=max(m,key=lambda x:(len(have&{N(s['original_name']) for s in x[1]}),not x[0]))[1]
        F={N(s['original_name']):i for i,s in enumerate(full)}
        if len(have&set(F))<.6*len(F): print('合わない',r,nm,len(have&set(F)),len(F));continue
        allst=[s for b in l['branches'] for s in b['stations']];new=[]
        for s in full:
            k=N(s['original_name'])
            if s['closed'] or any(N(q['name'])==k and D(q['ll'],LL(s))<800 for b in ab for q in b['stations']): continue
            g=[q for q,_ in G.get(k,[]) if D(q['ll'],LL(s))<800 and q['status']=='active'];x={'name':g[0]['name'] if g else s['original_name'],'ll':g[0]['ll'] if g else [round(v,5) for v in LL(s)],'status':'active','rank':min([q['rank'] for q in g] or [2])}
            # 前後の駅が入っている枝に足す
            i=F[k];b=max(ab,key=lambda b:sum(1 for q in b['stations'] if abs(F.get(N(q['name']),999)-i)<=2));b['stations'].append(x);new.append(x['name'])
        done=[]
        for b in ab:
            st=b['stations'];p=[F[N(s['name'])] for s in st if N(s['name']) in F]
            if b.get('diagram') or len(p)<3: continue
            inv=min(sum(c<a for a,c in zip(p,p[1:])),sum(c>a for a,c in zip(p,p[1:])))
            if not inv: continue
            # 環状や枝分かれで、同じ名前が2回出る線はさわらない
            if len(set(p))<len(p) or len(F)<len(full): done.append('順番は未変更');continue
            rev=sum(c<a for a,c in zip(p,p[1:]))>len(p)/2;o=sorted([s for s in st if N(s['name']) in F],key=lambda s:F[N(s['name'])],reverse=rev)
            for s in st:
                if N(s['name']) not in F: put(o,s)
            if [s['name'] for s in o]!=[s['name'] for s in st]: b['stations']=o;done.append('順番')
        if new or done: print(r,nm,'足す:','、'.join(new),' '.join(done))
if '--write' in sys.argv:
    for r in A: json.dump(A[r],open(R+r+'.jp.json','w'),ensure_ascii=False,separators=(',',':'))
