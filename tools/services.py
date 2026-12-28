"""tools/services.txt（運転系統の一覧）を確かめて docs/services.json にする。python3 tools/services.py
名前や駅が地図にない、となりあう路線がどこでも出会わない、のどれかがあれば止まる。
docs/services.json … s：[[始発, 終点, [路線の番号…], 補足]…]、t：{路線の番号: [[種別, [停車駅…], 未確認なら1, 補足]…]}（元は tools/types.txt）"""
import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from through import ld,nk,m,REG,R
I=ld('index.json')['catalogs'];N={};D={}
for i,c in enumerate(ld('cat.json')):
    if I[i]['key'].endswith('.jp') or I[i]['region'] in REG:
        for l in c:
            if l[2] in('active','partial','reused','road','dedicated','suspended'):N.setdefault(l[1],(I[i]['key'],l))
def st(n):
    if n not in D:
        k,l=N[n];D[n]=[(x['name'],x['ll']) for b in ld(f"detail/{k}.{l[4]}.json")[l[0]]['branches'][::-1 if n=='近鉄大阪線' else 1] for x in b['stations'] if x['status'] not in('abolished','planned','construction','unbuilt')]
    return D[n]
bad=[];o=[];seen=set()
for r in open(R+'/tools/services.txt'):
    r,_,note=r.rstrip('\n').partition(' #') if not r.startswith('#') else ('','','')
    if not r:continue
    w=[x.replace('%',' ') for x in r.split(' ')];z=[x for x in w[1:] if x not in N]
    if z:bad.append(f'地図にない路線名 {z}');continue
    if w[0]=='=':
        for n in w[1:]:s=st(n);o.append([nk(s[0][0]),nk(s[-1][0]),[N[n][1][0]],'']);seen.add(n)
        continue
    a,b=w[0].split('-');L=w[1:]
    for x,n in((a,L[0]),(b,L[-1])):
        if x[0]=='!':continue
        if nk(x) not in [nk(s) for s,_ in st(n)]:bad.append(f'{n} に {x} がない（{r}）')
    for p,q in zip(L,L[1:]):
        d=min(m(x,y) for _,x in st(p) for _,y in st(q))
        if d>700:bad.append(f'{p} と {q} が {d:.0f}m 離れている（{r}）')
    if (r,note) in seen:bad.append('同じ行 '+r)
    seen.add((r,note));seen.update(L);o.append([a.lstrip('!'),b.lstrip('!'),[N[n][1][0] for n in L],note])
# 種別ごとの停車駅
TY={}
for r in open(R+'/tools/types.txt'):
    if r.startswith('#') or not r.strip():continue
    n,t,s,k,*e=[x.strip() for x in r.split('|')]
    if n not in N:bad.append(f'地図にない路線名 {n}');continue
    S=[]
    for x in st(n):
        if nk(x[0]) not in S:S.append(nk(x[0]))
    v=[]
    for x in s.split():
        w=[nk(y) for y in x.split('~')];z=[y for y in w if y not in S]
        if z:bad.append(f'{n} {t} にない駅 {z}');continue
        if len(w)==2:
            i,j=S.index(w[0]),S.index(w[1]);w=S[i:j+1] if i<=j else S[j:i+1][::-1]
            if n=='JR大阪環状線' and w[-1]=='天王寺':w=S[i:]+['天王寺'] if j<i else w
        v+=[y for y in w if not v or y!=v[-1]]
    dup=[y for y in v if v.count(y)>1]
    if dup and n!='JR大阪環状線':bad.append(f'{n} {t} 重なり {set(dup)}')
    q=[S.index(y) for y in v if y in S]
    if n!='JR大阪環状線' and q!=sorted(q) and q!=sorted(q,reverse=True):bad.append(f'{n} {t} 順番 {v}')
    L=dict((nk(a),a) for a,_ in st(n));TY.setdefault(N[n][1][0],[]).append([t,[L[y] for y in v],int(k=='K')]+e)
if bad:print('\n'.join(dict.fromkeys(bad)));sys.exit(1)
json.dump(dict(s=o,t=TY),open(R+'/docs/services.json','w'),ensure_ascii=False,separators=(',',':'))
print(sum(map(len,TY.values())),'種別',len(TY),'路線、未確認',sum(x[2] for v in TY.values() for x in v));print(len(o),'系統',len(seen&set(N)),'路線。系統のない路線：',' '.join(n for n,(k,l) in N.items() if n not in seen and k.endswith('.jp') and l[2] in('active','partial')))
