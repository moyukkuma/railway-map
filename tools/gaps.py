"""線の途切れを見つけてつなぐ。build.py が使う。単独で動かすと一覧を出す：python3 tools/gaps.py [地域…]
同じ路線の、離れた線どうしのうち、端から 400m（まっすぐなら1500m）以内で、進む向きにほぼまっすぐ続くものだけを短い線でつなぐ（近い順。もうつながっている線どうしは足さない）。"""
import math
LIMIT=1500;TOUCH=1.5
def D(a,b): return math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111320
def foot(p,a,b):
    k=math.cos(math.radians(p[1]));dx=(b[0]-a[0])*k;dy=b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((p[0]-a[0])*k*dx+(p[1]-a[1])*dy)/l)) if l else 0
    return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
def nearest(p,c,lim):
    best=(1e9,None);m=lim/111320;k=m/max(.05,math.cos(math.radians(p[1])))
    for a,b in zip(c,c[1:]):
        if min(a[0],b[0])-k>p[0] or max(a[0],b[0])+k<p[0] or min(a[1],b[1])-m>p[1] or max(a[1],b[1])+m<p[1]: continue
        q=foot(p,a,b);d=D(p,q)
        if d<best[0]: best=(d,q)
    return best
def ang(a,b): k=math.cos(math.radians(a[1]));return math.atan2(b[1]-a[1],(b[0]-a[0])*k)
diff=lambda u,v:abs(math.degrees((v-u+math.pi)%(2*math.pi)-math.pi))
def tips(c):
    """線の端と、そこから30mほど内側の点。上下線が分かれて輪になった線は、とがった所も端とみなす"""
    def inner(i,s):
        j=i+s
        while 0<j<len(c)-1 and D(c[i],c[j])<30: j+=s
        return c[j]
    o=[(c[0],inner(0,1)),(c[-1],inner(len(c)-1,-1))]
    if D(c[0],c[-1])<=TOUCH:
        for i in range(1,len(c)-1):
            a,b=inner(i,-1),inner(i,1)
            if diff(ang(a,c[i]),ang(c[i],b))>90: o.append((c[i],a))
    return o
ANY={'JR肥薩線'}   # スイッチバックで向きが変わる所（真幸）があり、向きを見ずにつなぐ路線
DEADS=('abolished','reused','planned','unbuilt','construction')
def fill(name,parts):
    """parts: merged() の (種類, 概略か, 点の列) のリスト。足す線を同じ形で返す"""
    o=[]
    if '登録がない' in name: return o
    for g in (0,1):
        P=[p for p in parts if (p[0] in DEADS)==bool(g) and p[0]!='road']
        for d,i,q,t in bridges([p[2] for p in P],any_=name in ANY): o.append((P[i][0],P[i][1] or (g==1 and d>150),[[round(v,5) for v in c] for c in q]))
    return o
def bridges(C,limit=LIMIT,any_=False):
    """C: 線（点の列）のリスト。戻り値: [(距離, 線i, つなぐ2点, 角度)]"""
    n=len(C);E=[tips(c) for c in C]
    if n<2: return []
    P=list(range(n))
    def f(i):
        while P[i]!=i: P[i]=P[P[i]];i=P[i]
        return i
    B=[(min(x for x,_ in c),min(y for _,y in c),max(x for x,_ in c),max(y for _,y in c)) for c in C];H=[]
    for i,c in enumerate(C):
        for e,a in E[i]:
            m=limit/111320;k=m/max(.05,math.cos(math.radians(e[1])))
            for j in range(n):
                b=B[j]
                if i==j or e[0]<b[0]-k or e[0]>b[2]+k or e[1]<b[1]-m or e[1]>b[3]+m: continue
                d,q=nearest(e,C[j],limit)
                if d<=TOUCH: P[f(i)]=f(j)
                elif d<=limit: H.append((d,i,a,j,e,q))
    out=[]
    for d,i,a,j,e,q in sorted(H,key=lambda h:h[0]):
        if f(i)==f(j): continue
        # 相手の端が近ければ、端どうしをつなぐ
        for z,_ in E[j]:
            if D(z,q)<max(20,d*.5): q=z
        t=diff(ang(a,e),ang(e,q))
        if (d>120 and t>60 or d>400 and t>15) and not (any_ and d<600): continue
        P[f(i)]=f(j);out.append((D(e,q),i,[list(e),list(q)],t))
    return out
if __name__=='__main__':
    import collections,glob,json,os,sys
    from geomlib import merged
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/';A=sys.argv[1:];S=collections.Counter()
    for fn in sorted(glob.glob(R+'*.json')):
        r=os.path.basename(fn).split('.')[0]
        if A and r not in A and A!=['-l']: continue
        for l in json.load(open(fn)):
            if '登録がない' in l['name']: continue
            for g in (0,1):
                M=[c for s,a,c in merged(l['paths']) if (s in('abolished','reused','planned','unbuilt','construction'))==bool(g)]
                for d,i,q,t in bridges(M,3000 if '-l' in sys.argv else LIMIT):
                    S['本']+=1;S['m']+=d;print(f"{r}\t{l['name']}\t{'廃線など' if g else '現役'}\t{d:.0f}m\t{t:.0f}度\t{q[0][1]:.4f},{q[0][0]:.4f}",flush=True)
    print(dict(S))
