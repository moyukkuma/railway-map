"""全路線の点検：種別の食いちがいと重複。python3 tools/audit_lines.py（build.py のあとで。直前の日本語化の結果を使う）"""
import collections,glob,json,math,os,pickle,re,sys
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def load():
    A=[];C={r['id']:r['country'] for r in json.load(open(R+'src/config.json'))['regions']}
    M=set(json.load(open(R+'src/freight/moved.json')))
    for f in sorted(glob.glob(R+'src/regions/*.json')):
        r,t=os.path.basename(f)[:-5].split('.')
        if t=='osm':
            q=glob.glob(f'/tmp/railmap-tilecache/t-{r}-*') if os.environ.get('TIDY') else [];p=max(q or glob.glob(f'/tmp/railmap-tilecache/l-{r}-*'),key=os.path.getmtime);ls=pickle.load(open(p,'rb'))
        else: ls=[l for l in json.load(open(f)) if l['id'] not in M]
        for l in ls: l['_r']=r;l['_t']=t;l['_c']=C.get(r,r);A.append(l)
    return A
if __name__=='__main__':
    A=load();print(len(A))
    km=lambda l:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1]) for p in l['paths'] for a,b in zip(p['coords'],p['coords'][1:]))*111.2
    for l in A: l['_km']=km(l)
    K={'abolished':'廃','reused':'廃','freight':'貨','construction':'計','planned':'計','unbuilt':'計'}
    k=lambda s:K.get(s,'現')
    pickle.dump(A,open('/tmp/aud.pkl','wb'))
    # 1 名前と種別
    for t,rx,ks in (('現役なのに廃線の名','廃線|の跡|旧線|廃止','現貨'),('現役なのに計画の名','計画|未成|建設中|工事中|構想','現貨'),('旅客なのに貨物の名','貨物|専用線|引込線|専用鉄道','現'),('廃線・計画なのに貨物以外で逆','保存鉄道|観光列車','廃')):
        L=[l for l in A if re.search(rx,l['name']) and k(l['status']) in ks];print('##',t,len(L));[print('  ',l['_r'],l['id'],l['name'],l['status'],round(l['_km'],1)) for l in L[:70]]
    # 2 線の区間の状態と、路線の状態
    L=[(l['_r'],l['name'],l['status'],dict(collections.Counter(k(p['status']) for p in l['paths']))) for l in A if k(l['status']) not in {k(p['status']) for p in l['paths']}];print('## 路線と区間の状態が違う',len(L),L[:20])
    # 3 貨物なのに現役の駅が多い
    L=[(l['_r'],l['name'],sum(s['status']=='active' for b in l['branches'] for s in b['stations']),round(l['_km'])) for l in A if l['status']=='freight'];L=[x for x in L if x[2]>=3];print('## 貨物なのに現役駅3以上',len(L));[print('  ',x) for x in sorted(L,key=lambda x:-x[2])[:60]]
    # 4 同じ名前
    D=collections.defaultdict(list)
    for l in A: D[l['_c'],l['name'],k(l['status'])].append(l)
    S=[(kk,[(l['_r'],l['_t'],l['id'],round(l['_km'],1)) for l in v]) for kk,v in D.items() if len({l['_r'] for l in v})<len(v)];print('## 同じ地域に同じ名前',len(S));[print('  ',x) for x in S[:60]]
    S=[(kk,[(l['_r'],round(l['_km'],1)) for l in v]) for kk,v in D.items() if len(v)>1];print('## 同じ国の別の地域に同じ名前',len(S),collections.Counter(x[0][0] for x in S))
