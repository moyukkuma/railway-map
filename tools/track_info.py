"""線路のつくり（トンネル・橋/高架・重なりの順・最高速度・線路の本数・線路の幅）を、OpenStreetMapの線から位置で写して
src/track-info/<地域>.json に書く。python3 tools/track_info.py <pbf[,pbf…]> <地域…>（地域がどのpbfに入るかは tools/track_info_all.py が調べる）
値は {線の番号: {k:[[始点からm,終点m,'t'トンネル|'b'橋・高架|'e'盛土など地面より高い所,重なりの順か null]…], v:[[m,m,km/h]…], n:[[m,m,本数]…]（並ぶ線を数えたもの。駅や操車場の中は多めに出る）, g:線路の幅mm, m:写せた割合}}。
標高は入れない。計画線・未成線は登録がないので何も付かない。"""
import collections,glob,json,math,os,re,sys
from array import array
import numpy as np,osmium
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from geomlib import merged,key
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
STEP=int(os.environ.get('STEP',10));NEAR=60;V={'rail','light_rail','subway','tram','narrow_gauge','monorail','funicular'};DEAD=('disused','abandoned','razed','dismantled','demolished','historic','removed')
core=lambda n:re.sub(r'（.*?）|^JR|^東京メトロ|^都営地下鉄|^都営|^Osaka Metro|^大阪メトロ|^大阪市営地下鉄|鉄道$|\s|　','',n or '')
LOOP={'ディズニーリゾートライン線','富山地鉄富山都心線','ユーカリが丘線'}   # 単線をひと回りする一方通行の線
num=lambda s:int(m[0]) if (m:=re.match(r'\d+',s or '')) else None
kmh=lambda s:round(num(s)*1.609344) if num(s) and 'mph' in s else num(s)   # 英米は時速マイル
lay=lambda s:int(m[0]) if (m:=re.match(r'-?\d+',(s or '').strip())) and int(m[0]) else None if not m else 0
def ecef(x,y):
    x,y=np.radians(x),np.radians(y);return 6371000*np.c_[np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)]
def ways(pbfs):
    X=array('d');Y=array('d');W=array('i');A=array('f');T=[]
    for w in (w for pbf in pbfs for w in osmium.FileProcessor(pbf,osmium.osm.NODE|osmium.osm.WAY).with_locations()):
        if not w.is_way(): continue
        t=w.tags;r=t.get('railway');st='live'
        if '山梨リニア実験線' in (t.get('name') or ''): st='build'   # 建設中の中央新幹線の一部になる
        elif r in V: pass
        elif r=='construction': st='build'
        elif r in DEAD or any(t.get(d+':railway') for d in DEAD): st='dead'
        else: continue
        q=[(n.lon,n.lat) for n in w.nodes if n.location.valid()]
        if len(q)<2: continue
        tn=t.get('tunnel');br=t.get('bridge');k='t' if tn and tn not in('no','avalanche_protector') else 'b' if br and br!='no' else None
        # 橋の登録がなくても、重なりの順が1以上か盛土なら、地面より高い線（'e'）
        if not k and ((lay(t.get('layer')) or 0)>0 or t.get('embankment') not in(None,'no')): k='e'
        i=len(T);T.append(dict(k=k,l=lay(t.get('layer')),v=kmh(t.get('maxspeed')),g=num(t.get('gauge')),h=t.get('highspeed')=='yes',st=st,nm=core(t.get('name')),sv=1 if t.get('service') else 0,r=r,two=t.get('oneway') in('yes','-1') or (t.get('railway:preferred_direction') in('forward','backward')) or (num(t.get('passenger_lines')) or 0)>1 or (num(t.get('tracks')) or 0)>1))
        for a,b in zip(q,q[1:]):
            c=math.cos(math.radians(a[1]));dx=(b[0]-a[0])*c*111320;dy=(b[1]-a[1])*111320;L=math.hypot(dx,dy)
            if not L: continue
            n=max(1,int(L//8)+1);h=math.atan2(dy,dx)
            for j in range(n): f=(j+.5)/n;X.append(a[0]+(b[0]-a[0])*f);Y.append(a[1]+(b[1]-a[1])*f);A.append(h);W.append(i)
    return np.array(X),np.array(Y),np.array(A),np.array(W),T
def runs(v,ok,L):
    """同じ値の続く所を [始,終,値] にする"""
    o=[];i=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[j+1]==v[i]: j+=1
        if ok(v[i]): o.append([round(max(0,i-.5)*L/(len(v)-1)),round(min(len(v)-1,j+.5)*L/(len(v)-1)),v[i]])
        i=j+1
    return o
def smooth(v,mn):
    """mn点より短い切れはしを、両どなりが同じならそれに合わせる"""
    v=list(v);i=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[j+1]==v[i]: j+=1
        if 0<i and j+1<len(v) and j-i+1<mn and v[i-1]==v[j+1]: v[i:j+1]=[v[i-1]]*(j-i+1);i=max(0,i-1);continue
        i=j+1
    return v
def main(pbf,regions):
    X,Y,A,W,T=ways(pbf.split(','));tree=cKDTree(ecef(X,Y));print('点',len(X))
    os.makedirs(R+'track-info',exist_ok=True)
    for r in regions:
        O={};S=collections.Counter();miss=os.environ.get('MISS')   # MISS=1：まだ値のない線だけを調べて足す
        if miss and os.path.exists(R+f'track-info/{r}.json'): O=json.load(open(R+f'track-info/{r}.json'))
        # LOCAL=1：国境や州境で切り分けたあとの線（build.py が前に作ったもの）を使う。香港など、切り分けのある地域で要る
        import pickle;c=sorted(glob.glob(f'/tmp/railmap-tilecache/t-{r}-*'),key=os.path.getmtime)[-1:] if os.environ.get('LOCAL') else []
        for LS in ([pickle.load(open(x,'rb')) for x in c] if c else [json.load(open(f)) for f in sorted(glob.glob(R+f'regions/{r}.*.json'))]):
            for l in LS:
                hs=bool(l.get('hsr')) or any(p['status']=='hsr' for p in l['paths']);nm=core(l['name'])
                for s,a,cs in merged(l['paths']):
                    if miss and key(cs) in O: continue
                    if a and s!='construction' or s in('planned','unbuilt'): continue   # 建設中の線は、建設中として登録された線路から写す
                    want='dead' if s in('abolished','reused') else 'build' if s=='construction' else 'live'
                    q=np.array(cs);k=np.cos(np.radians(q[:,1]));d=np.hypot(np.diff(q[:,0])*k[:-1],np.diff(q[:,1]))*111320;C=np.r_[0,np.cumsum(d)];L=C[-1]
                    if L<30: continue
                    n=max(2,int(L//STEP)+1);at=np.linspace(0,L,n);px=np.interp(at,C,q[:,0]);py=np.interp(at,C,q[:,1]);gx=np.gradient(px)*np.cos(np.radians(py));hd=np.arctan2(np.gradient(py),gx)
                    B=tree.query_ball_point(ecef(px,py),NEAR);pick=[-1]*n;cnt=[None]*n;prev=-1
                    for i,b in enumerate(B):
                        best=None
                        if b:
                            b=np.array(b);dh=np.abs((A[b]-hd[i]+math.pi/2)%math.pi-math.pi/2);b=b[dh<math.radians(22)]
                            if len(b):
                                D=np.hypot((X[b]-px[i])*math.cos(math.radians(py[i])),Y[b]-py[i])*111320;m={}
                                for w,e in zip(W[b],D):
                                    if e<m.get(w,1e9): m[w]=e
                                for w,e in m.items():
                                    t=T[w];z=e+(0 if t['st']==want else 20 if want=='live' and t['st']=='dead' else 200 if want!='dead' else 45)+(35 if t['h']!=hs else 0)+(8 if t['sv'] else 0)-(3 if w==prev else 0)
                                    if t['nm'] and nm and (t['nm'] in nm or nm in t['nm']): z-=30
                                    if best is None or z<best[0]: best=(z,w)
                        if best and best[0]<NEAR:
                            pick[i]=prev=best[1];w0=T[prev]
                            # 線路の本数：同じ名前で同じ向きに並ぶ線を、横のずれで数える（登録の passenger_lines は複線でも1のことが多く、使えない）
                            ok=np.array([(T[w]['nm']==w0['nm'] or not T[w]['nm'] or not w0['nm']) and T[w]['st']==w0['st'] and T[w]['h']==w0['h'] and T[w]['sv']==w0['sv'] for w in W[b]]);c=b[ok]
                            if len(c):
                                ex=(X[c]-px[i])*math.cos(math.radians(py[i]))*111320;ey=(Y[c]-py[i])*111320;al=ex*math.cos(hd[i])+ey*math.sin(hd[i]);la=-ex*math.sin(hd[i])+ey*math.cos(hd[i])
                                la=np.sort(la[np.abs(al)<7])
                                if len(la): cnt[i]=int(1+(np.diff(la)>2.4).sum())
                            # 上りと下りが別の名前・はなれた所・上下の段にあるときは、向きの決まり（oneway など）で複線と分かる
                            if w0['two'] and l['name'] not in LOOP and w0['st']!='dead' and not w0['sv']: cnt[i]=max(cnt[i] or 0,2)
                    g=lambda k:[T[w][k] if w>=0 else None for w in pick]
                    kd=smooth([(T[w]['k'],T[w]['l']) if w>=0 and T[w]['k'] else None if w>=0 else '?' for w in pick],3);kd=smooth(kd,2)
                    o={};x=[[u,v,*z] for u,v,z in runs(kd,lambda z:isinstance(z,tuple),L)]
                    # 同じ種類で重なりの順だけ細かく変わる所はそのまま残す
                    if x: o['k']=x
                    if want!='dead':
                        v=runs(smooth(g('v'),4),lambda z:z,L)
                        if v: o['v']=v
                    v=runs(smooth(smooth(cnt,8),40),lambda z:z,L)
                    if v: o['n']=v
                    gg=collections.Counter(z for z in g('g') if z)
                    if gg: o['g']=gg.most_common(1)[0][0]
                    o['m']=round(sum(w>=0 for w in pick)/n,2);S['km']+=L/1000;S['写せたkm']+=L/1000*o['m']
                    for u,v,z,_ in x: S[z]+=(v-u)/1000
                    O[key(cs)]=o   # 写せなかった線も m:0 で残す（やり直しが要るかを build.py が見分けるため）
        json.dump(O,open(R+f'track-info/{r}.json','w'),separators=(',',':'),sort_keys=True);print(r,len(O),{k:round(v) for k,v in S.items()},os.path.getsize(R+f'track-info/{r}.json')//1000,'KB',flush=True)
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
