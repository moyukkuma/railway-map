"""OpenStreetMapに線路のつくりの登録がない線に、計画の内容か推定で、トンネル・高架・線路の数・最高速度を入れる。build.py が読む。
PLAN[線の番号]=(全体のつくり, 線路の数, 根拠, [(駅, 駅, つくり)…])
 つくり：t 地下・トンネル　b 高架　g 地上　　根拠：1 計画・構想で示されている形　2 決まっていない（線の種類からの推定）
駅は名前の先頭が合えばよい。SPEED[線の番号]=路線の最高速度（登録のない区間だけに使う。資料で確かめられたものだけを入れる）"""
import math
PLAN={
# 建設中
'yurakucho-ext':('t',2,1),'namboku-ext':('t',2,1),'naniwasuji':('t',2,1),'haneda-access':('b',2,1,[('羽田空港','羽田空港','t')]),'tama-mono-ext':('b',2,1),'osaka-mono-ext':('b',2,1),'morinomiya-new':('g',2,2),
# 地下鉄・地下の計画
'kousou-toho-kiyota':('t',2,1),'kousou-kamiiida-ext':('t',2,1),'kousou-kyoto-rakusai':('t',2,1),'oedo-ext':('t',2,1),'kousou-oedo-tokorozawa':('t',2,2),'rinkai-metro':('t',2,1),'tx-tokyo':('t',2,1),'toshin-chokketsu':('t',2,1),'hanzomon-ext':('t',2,2),'metro-seven-eight':('t',2,1),'kousou-keiyo-mitaka':('t',2,1),'kamakama':('t',2,1),'blueline-ext':('t',2,1),'yokohama-kanjo-e':('t',2,2),'nakanoshima-ext':('t',2,1),'hankyu-renraku':('t',2,1),'sakurajima-ext':('t',2,2),'kousou-imazato-ext':('t',2,1),'kousou-nagahori-tsurumachi':('t',2,1),'kousou-sennichimae-ext':('t',2,2),'fukuoka-chojabaru':('t',2,2),'kousou-tokyo8-noda':('b',2,2,[('押上','八潮','t')]),'kousou-kawasaki-subway':('t',2,1),'yotsubashi-ext':('t',2,2),'shikitsu-nagayoshi':('t',2,1),
# トンネル
'yonezawa-tunnel':('t',2,1),'shin-sengan':('t',1,1),'kousou-seikan2':('g',1,1,[('竜飛','福島町','t')]),'kousou-soya-tunnel':('g',1,2,[('宗谷岬','クリリオン岬','t')]),'kousou-jk-tunnel':('t',2,1),'kousou-kobe-kix':('t',2,1,[('三宮','神戸空港','b')]),
# 新幹線
'kousou-linear-osaka':('t',2,2),'hokuriku-ext':('t',2,1),'kousou-joetsu-shinjuku':('b',2,2,[('池袋','新宿','t')]),'narita-shinkansen':('b',2,1,[('東京','東京','t')]),
**{k:('b',2,2) for k in 'minami-mawari asahikawa-shinkansen ou-shinkansen uetsu-shinkansen hokuriku-chukyo sanin-shinkansen chugoku-odan shikoku-shinkansen shikoku-odan higashi-kyushu kyushu-odan nishikyushu-ext'.split()},
# モノレール・新交通など
**{k:('b',2,1) for k in 'tama-machida tama-hachioji sendai-mono aqualine-mono kousou-chiba-mono-ext saito-ext'.split()},'astram-ext':('b',2,1),'omiya-tozai':('b',2,2),
# 郊外の延伸
'tx-tsuchiura':('b',2,2),'saitama-rapid-ext':('b',2,1,[('浦和美園','浦和美園','g')]),'odakyu-tama-ext':('t',2,2),'sotetsu-izumino-ext':('b',2,2),'chihara-ext':('g',1,2),'okinawa-tetsukido':('t',2,2,[('うるま','名護','b')]),'kousou-kitakyushu-air':('b',2,2),'niigata-airport':('b',2,2),'kumamoto-airport':('g',1,1),'biwako-keihanna':('g',1,2),'hitachinaka-ext':('g',1,1),'shinkin':('g',1,1),
'lightline-west':('g',2,1),'iyotetsu-ext':('g',2,1),'kousou-fuji-lrt':('g',2,1),
# 未成線：国鉄の地方の線など（地上・単線）
**{k:('g',1,2) for k in 'kohin konpoku-ext nanbu-line shiranuka-ext kanayama-line sapporo-rinko jf-0ab63730 toi bikou-ext meiu ooma kumagaya-ext nagakura jf-523a9ad5 meisho-ext atsumi-ext sangi-ext izukyu-ext hakuba-line sakuma nakatsugawa gero etsumi hiu asuke goshin jakko nogami-ext mizuma-ext nansho gannichi-hoku imafuku wakasa-ext asa-ext sukumo-ext yobuko yusubaru takachiho-ext'.split()},
'nanpo':('b',2,1),
# 未成線：大都市の私鉄・高速電車（複線）
**{k:('g',2,2) for k in 'kousou-tsukuba-kosoku kousou-nihon-denki kousou-nagoya-kyuko shinkeihan-johoku shinkeihan-yamashina keihan-rokujizo naraden-osaka higashi-osaka-denki kintetsu-sakai itami-ext takarazuka-amagasaki daini-hanshin sanyo-okayama kousou-yamate-kyuko kousou-dangan honshi-awaji'.split()},'keihan-umeda':('b',2,2),
# バス専用道
'brt-kesennuma':('g',1,1),'brt-ofunato':('g',1,1)}
def S(v,ids): return {k:v for k in ids.split()}
SPEED={**S(130,'joban  kt-11301'),**S(120,'tohoku kt-11323 kt-11314 kt-11308    hk-11101 cb-30001 cb-30008 cb-30007 kk-32002 kt-27001'),**S(115,'kk-34001 kk-34003'),
 **S(110,'kt-21002 kt-24001 kt-24002  kt-26003  ky-36001 kk-32001  '),**S(105,' kt-22001 kt-22007'),**S(100,' kt-29002 '),
 **S(95,'          kk-31023'),**S(90,'kt-11302 kt-11332 kk-99645 kk-99646'),**S(85,'      '),
 **S(80,' '),**S(75,'kk-99611 kk-99610 cb-99516 cb-99517 ky-99905 ky-99906 sendai-namboku'),
 **S(70,'hk-99101 hk-99102 hk-99103  kk-99618 kk-99619 kk-99620 kk-99621 kk-99622 kk-99623 kk-99652   '),**S(65,'cb-99513 cb-99514 cb-99515 cb-99421'),
 **S(50,'kk-99629'),**S(40,'hk-99104 hk-99105 cg-99710 cg-99712 cg-99713 cg-99714 cg-99715 cg-99716 cg-99717 cg-99734 sk-99808 sk-99809 sk-99810 sk-99811 sk-99812 ky-99913 ky-99914 ky-99915 ky-99916 ky-99922 ky-99923 ky-99925 ky-99926 cb-99413 cb-99521 cg-99706 cg-99707 sk-99819'),
 # 計画線：同じ会社の今の線に合わせる（整備計画の設計最高速度は、新幹線260km/h、リニア505km/h）
 **S(505,'kousou-linear-osaka'),**S(260,'hokuriku-ext hokkaido-shinkansen-ext')}
D=lambda a,b:math.hypot((a[0]-b[0])*math.cos(math.radians(a[1]))*111320,(a[1]-b[1])*111320)
def at(c,q):
    b=(1e18,0);s=0
    for u,v in zip(c,c[1:]):
        k=math.cos(math.radians(q[1]))*111320;bx,by=(v[0]-u[0])*k,(v[1]-u[1])*111320;x,y=(q[0]-u[0])*k,(q[1]-u[1])*111320;L=bx*bx+by*by;t=max(0,min(1,(x*bx+y*by)/L)) if L else 0;b=min(b,(math.hypot(x-t*bx,y-t*by),s+t*L**.5));s+=L**.5
    return b,s
# 並んで走る別の路線（地図に別の線がある）の線路まで数えている所は、複線にする。値は当てはまる場所
CAP={**{k:lambda x,y:True for k in 'kt-11308 kt-11323 tohoku kk-11605 kk-11629 cg-11716 kk-34001 kk-32007 kt-28006'.split()},'kt-11301':lambda x,y:x>138.9,'kk-32001':lambda x,y:y>34.629}
# 複線なのに、登録の線を1本と数えてしまった線。値は、両端で1線の終点駅として残す長さ(m)。
# 日本は資料で確かめたもの（京王動物園線・こどもの国線などは本当に単線なので入れない）。海外は地下鉄・高架鉄道の本線
DOUBLE={'kt-26007':45,**{k:0 for k in 'kt-24004 kt-26009 kt-99305 kk-31002 cb-99509'.split()},
 **{k:0 for k in '''ah-af96384e ah-348e7604 js-b3370c23 js-7cbceb95 gx-a7fca785 ha-3d06b801 ha-ecada465 ha-2961e4ab ha-16904852 xj-61ac9a34 jx-02f04ff2 hb-acc45979 hn-9061da98 tj-f8487c73 kr-020e080e th-e9424f49
 cae-73e4e381 cae-5570f29b cae-39744590 inw-09cb1b30 ins-49aa4738 ir-2d5068a7 ir-05915c40 ir-de7f4bf5 ir-69e00244 ir-bfff84e2 ir-3c5f5f71 ir-bc00d936 sa-ba381de1 sa-c9114f2e sa-636b1971 sa-9026ae9c ae-f8ee2e95
 az-1494d546 az-be10d23c eg-fddc1f68 eg-8714c3c6 eg-b3fcd37c eg-a854e7e2 dz-b3292549 ec-6f96e71c fr-9014d768 fr-08ee57ea fr-884d0df1 fr-72b64f46 fr-3da642e2 fr-76bec1e0 fr-5e9bd14b'''.split()}}
def double(n,e):
    T=n[-1][1];o=[]
    for a,b,z in n:
        w=[(a,min(b,e),1),(max(a,e),min(b,T-e),2),(max(a,T-e),b,1)] if z==1 and e else [(a,b,2 if z==1 else z)]
        for u,v,z in w:
            if v<=u: continue
            if o and o[-1][2]==z and u-o[-1][1]<=30: o[-1][1]=v
            else: o.append([u,v,z])
    return o
def cap(c,n,f):
    m=[0]
    for a,b in zip(c,c[1:]): m.append(m[-1]+D(a,b))
    o=[]
    for a,b,z in n:
        t=(a+b)/2;i=min(range(len(c)),key=lambda i:abs(m[i]-t));o.append([a,b,min(z,2) if z>2 and f(*c[i][:2]) else z])
    return o
def apply(L,gp):
    """gp：build.py が作る線の並び。足りないところにだけ足す。q は根拠、u は路線の最高速度"""
    P=PLAN.get(L['id']);u=SPEED.get(L['id']);st=[s for b in L['branches'] for s in b['stations']]
    for p in gp:
        if p.get('n') and L['id'] in CAP: p['n']=cap(p['c'],p['n'],CAP[L['id']])
        if p.get('n') and L['id'] in DOUBLE and p['s']!='abolished': p['n']=double(p['n'],DOUBLE[L['id']])
        if u and p['s'] not in('abolished',): p['u']=u
        if not P or p['s']=='abolished' and L['status']!='abolished' or p.get('m',0)>=.8: continue
        c=p['c'];T=at(c,c[0])[1];K,n,q=P[:3];cut=[]
        for A,B,k in P[3] if len(P)>3 else []:
            z=sorted(at(c,next(s['ll'] for s in st if s['name'].startswith(x)))[0][1] for x in(A,B))
            if A==B: z=[max(0,z[0]-T*.35),min(T,z[1]+T*.35)] if K!='t' else z   # 端の駅のまわりだけ
            if z[1]-z[0]>50: cut.append((*z,k))
        o=[];s=0
        for a,b,k in sorted(cut):
            if a-s>50: o.append((s,a,K))
            o.append((max(a,s),b,k));s=b
        if T-s>50: o.append((s,T,K))
        p['k']=[[round(a),round(b*1.02) if b>T-1 else round(b),k,1 if k=='b' else -1] for a,b,k in o if k!='g'] or [];p['n']=[[0,round(T),n]];p['m']=1;p['q']=q
        if not p['k']: del p['k']
