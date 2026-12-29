"""駅の並びを本線と支線に分ける。書き方は src/branch-split.txt。支線・旧線の並びには sub:1 を付ける"""
import os,sys,re,collections
F=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'src/branch-split.txt');T=collections.defaultdict(list);USED=set()
for l in open(F,encoding='utf-8'):
    if l.strip() and l[0]!='#': i,k,s=[x.strip() for x in l.split('|')];T[i].append((k,s.split()))
def apply(L):
    R=T.get(L['id'])
    if not R: return
    USED.add(L['id']);A=[s for b in L['branches'] for s in b['stations']];N=[s['name'] for s in A];bad=lambda n:sys.exit(f"branch-split.txt に無い駅です: {L['name']} {n}")
    def at(n,near=None):
        c=[i for i,x in enumerate(N) if x==n]
        if not c: bad(n)
        return c[0] if near is None else min(c,key=lambda i:abs(i-near))
    def pick(S):
        o=[]
        for x in S:
            if '~' in x: a,b=x.split('~');i=at(a);j=at(b,i);o+=[A[q] for q in (range(i,j+1) if i<=j else range(i,j-1,-1))]
            else: o.append(A[at(x)])
        return o
    out=[(k,pick(S)) for k,S in R]
    if not any(k.startswith('本線') for k,_ in out) and {s['name'] for _,S in out for s in S}<set(N):
        seen={id(s) for _,S in out for s in S[1:-1]};
        for k,S in out:   # 終わりの駅が、ほかのどの支線の分かれ目でもなければ支線だけの駅
            for e in(S[0],S[-1]):
                if e is S[0] and R[[x[1] is S for x in out].index(True)][1][0].find('~')<0: continue
                if e is S[-1] and '~' not in R[[x[1] is S for x in out].index(True)][1][-1] and len(S)>2: continue
                seen.add(id(e))
        main=[s for s in A if id(s) not in seen];out.insert(0,('本線',main))
    U={id(s) for _,S in out for s in S};lost=[s['name'] for s in A if id(s) not in U and s['name'] not in {t['name'] for _,S in out for t in S}]
    if lost: sys.exit(f"branch-split.txt で抜けた駅があります: {L['name']} {lost}")
    B=[]
    for k,S in out:
        sub=not k.startswith('本線');n=lambda s:s.get('label') or s['name'];c=re.search('（(.+)）',k)
        B.append(dict(title=(f"{k.split('（')[0]}　{n(S[0])}〜{n(S[-1])}"+(f"（{c[1]}）" if c else '')),stations=[dict(s) for s in S],**({'sub':1} if sub else {})))
    L['branches']=B
