"""別の路線と交わる所の上下を、OpenStreetMapの重なりの順（layer）から求め、data/geo の線に x として足す。build.py が最後に呼ぶ。
x=[[始点からm, 1 こちらが上 | -1 こちらが下, 目標の高さ（段。0は変えなくてよい）, 相手の線の向き（北から時計回りの度、0〜179）]…]
src/layout（tools/layout.py）の、渡り線の場所と駅のホームの並びも入れる。線の w=[[始点からm, 1 左の線路から右へ | 2 右から左へ]…]、y={線の番号:{駅名:[並び,向き]}}"""
import bisect,collections,glob,json,math
import numpy as np,shapely
from shapely import STRtree
def level(k,s):
    """(重なりの順, 高架1・地上0・地下-1)"""
    for a,b,t,z in k or []:
        if a-5<=s<=b+5: return (z or 1,1) if t!='t' else (min(-1,z or -1),-1)
    return 0,0
def meters(c):
    o=[0]
    for a,b in zip(c,c[1:]): o.append(o[-1]+math.hypot((b[0]-a[0])*math.cos(math.radians(b[1]))*111320,(b[1]-a[1])*111320))
    return o
# 大深度地下の区間：線の番号→(始めから何mまで, 終わりから何mまで)。重なりの順を -3 にする（計画ツールは、ふつうの地下より1段深くする）
# リニア：品川〜町田市小野路 約33km、春日井市坂下〜名古屋 約17km（JR東海の大深度地下使用の認可区間）
DEEP={'chuo-shinkansen':(33300,17000)}
def deep(i,ps):
    for p in ps:
        if i not in DEEP or p['s']!='construction' or not p.get('k'): continue
        L=meters(p['c'])[-1];a,b=DEEP[i]
        if L<2e5: continue
        o=[]
        for u,v,t,z in p['k']:
            c=sorted({u,v,*[x for x in(a,round(L-b)) if u<x<v]})
            for x,y in zip(c,c[1:]): o.append([x,y,t,-3 if t=='t' and (y<=a or x>=L-b-1) else z])
        p['k']=o
def layouts(out,F):
    R=out+'../src/layout/' if glob.glob(out+'../src/layout/*.json') else __import__('os').path.dirname(__file__)+'/../src/layout/';Y={};n=0
    for f,d in F.items():
        r=f.split('/')[-1].split('.')[0]
        if r not in Y:
            try: Y[r]=json.load(open(R+r+'.json'))
            except FileNotFoundError: Y[r]={}
        d.pop('y',None);y={}
        for i,ps in d['lines'].items():
            for p in ps: p.pop('w',None)
            q=Y[r].get(i)
            if not q: continue
            if q.get('y'): y[i]=q['y']
            C=[(p,shapely.linestrings(p['c']),meters(p['c'])) for p in ps if p['s'] in('active','hsr','freight','suspended') and len(p['c'])>1]
            for x,z,k in q.get('w',[]) if C else []:
                t=shapely.Point(x,z);p,g,m=min(C,key=lambda c:c[1].distance(t))
                if g.distance(t)>3e-4: continue
                a=g.project(t);j=0;c=p['c'];s=0   # 度の長さから m へ
                for j in range(len(c)-1):
                    l=math.hypot(c[j+1][0]-c[j][0],c[j+1][1]-c[j][1])
                    if s+l>=a or j==len(c)-2: p.setdefault('w',[]).append([round(m[j]+(m[j+1]-m[j])*min(1,(a-s)/(l or 1))),k]);n+=1;break
                    s+=l
            for p in ps:
                if 'w' in p: p['w'].sort()
        if y: d['y']=y
    print('渡り線',n,'並びの分かる駅',sum(len(v) for d in F.values() for v in d.get('y',{}).values()))
def run(out):
    F={f:json.load(open(f)) for f in sorted(glob.glob(out+'data/geo/*.json'))};L=[]
    for f,d in F.items():
        for i,ps in d['lines'].items():
            deep(i,ps)
            for p in ps:
                p.pop('x',None)
                if p['s'] in('active','hsr','construction','freight','suspended') and not p.get('j') and p.get('m',0)>.3 and len(p['c'])>1: L.append((i,p,meters(p['c'])))
    A,B,W=[],[],[]
    for n,(i,p,m) in enumerate(L):
        c=p['c']
        for j in range(len(c)-1): A.append(c[j][:2]);B.append(c[j+1][:2]);W.append((n,j))
    A=np.array(A);B=np.array(B);G=shapely.linestrings(np.stack([A,B],1));T=STRtree(G);W=np.array(W);X=collections.defaultdict(list);seen=0
    for lo in range(0,len(G),200000):
        q,t=T.query(G[lo:lo+200000],predicate='crosses');q=q+lo;ok=(q<t)&(W[q,0]!=W[t,0]);q,t=q[ok],t[ok]
        a,b,c,d=A[q],B[q],A[t],B[t];k=np.cos(np.radians(a[:,1]));u=(b-a)*np.c_[k,np.ones(len(k))];v=(d-c)*np.c_[k,np.ones(len(k))];w=(c-a)*np.c_[k,np.ones(len(k))]
        z=u[:,0]*v[:,1]-u[:,1]*v[:,0];sin=np.abs(z)/(np.hypot(*u.T)*np.hypot(*v.T)+1e-15);ok=sin>.15
        r=np.where(ok,(w[:,0]*v[:,1]-w[:,1]*v[:,0])/np.where(z==0,1,z),0);s=np.where(ok,(w[:,0]*u[:,1]-w[:,1]*u[:,0])/np.where(z==0,1,z),0)
        for e in np.nonzero(ok)[0]:
            (n,j),(o,h)=W[q[e]],W[t[e]];P,Q=L[n],L[o]
            if P[0]==Q[0]: continue
            x=P[2][j]+(P[2][j+1]-P[2][j])*r[e];y=Q[2][h]+(Q[2][h+1]-Q[2][h])*s[e];(la,sa),(lb,sb)=level(P[1].get('k'),x),level(Q[1].get('k'),y)
            if la==lb: continue
            seen+=1;up=la>lb
            br=lambda w:round(math.degrees(math.atan2(w[0],w[1])))%180
            X[n].append([round(x),1 if up else -1,2 if up and sa==sb==1 else -2 if not up and sa==sb==-1 else 0,br(v[e])]);X[o].append([round(y),-1 if up else 1,2 if not up and sa==sb==1 else -2 if up and sa==sb==-1 else 0,br(u[e])])
    for n,v in X.items():
        o=[]
        for x in sorted(v):
            if o and x[0]-o[-1][0]<15 and x[1:]==o[-1][1:]: continue
            o.append(x)
        L[n][1]['x']=o
    layouts(out,F)
    for f,d in F.items(): json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    print('上下の分かる交わり',seen)
if __name__=='__main__':
    import hashlib,os,sys
    O=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/docs/';run(O);I=json.load(open(O+'data/index.json'))
    for c in I['catalogs']:   # 中身の番号を付け直す
        if 'geo' in c:
            h=hashlib.md5()
            for f in sorted(glob.glob(O+f"data/geo/{c['key']}.*.json"),key=lambda f:int(f.split('.')[-2])): h.update(open(f,'rb').read())
            c['geo']=h.hexdigest()[:10]
    json.dump(I,open(O+'data/index.json','w'),ensure_ascii=False,separators=(',',':'))
