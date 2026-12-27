"""駅ごとの両数を決める。ホームの長さ（src/platforms、tools/platforms.py）を1両の長さで割り、路線で走る最大の両数までにする。build.py が使う。
CARS[線の番号]=(最大の両数, 全部の駅を同じにするか)。ここにない路線は、ホームの長さの分布から決める"""
import statistics
def S(n,u,ids): return {k:(n,u) for k in ids.split()}
CARS={**S(16,1,'kt-1002 kk-1003 chuo-shinkansen kousou-linear-osaka'),**S(17,0,'tohoku-shinkansen'),**S(12,1,'kt-1005 kt-1009 hokuriku-ext'),**S(10,1,'hokkaido-shinkansen hokkaido-shinkansen-ext'),**S(8,1,'ky-1010'),**S(6,1,'ky-1012'),
 # JR
 **S(11,1,'kt-11302'),**S(10,1,'kt-11332 kt-11313 kt-11321 kt-11326'),**S(12,1,'kt-11312'),**S(12,0,'kt-11311 kk-11608 kt-11315'),**S(15,0,'kt-11301 kt-11308 kt-11314 kt-11323 tohoku joban'),**S(8,1,'kt-11305 kt-11306 kk-11623'),**S(6,1,'kt-11303'),**S(4,1,'kt-11309'),**S(3,1,'kt-11304'),
 # 関東の私鉄・地下鉄
 **S(10,0,'kt-21001 kt-21002 kt-22001 kt-22007 kt-25001 kt-24001'),**S(10,1,'kt-24002 kt-26001 kt-26003 kt-28003x'),**S(5,1,'kt-24006'),**S(12,0,'kt-27001'),**S(8,0,'kt-23001'),**S(6,1,'kt-28001 kt-28002'),**S(8,1,'kt-99301 kt-99302 kt-99303x'),
 # 中部・近畿ほか
 **S(6,1,'cb-99513 cb-99514 cb-99515 cb-99516'),**S(5,1,'cb-99517'),**S(8,0,'cb-30001 kk-34001 kk-34003 kk-33001 kk-32001'),**S(10,0,'kk-34002 kk-31001x'),**S(10,1,'kk-99618'),**S(6,1,'kk-99619 kk-99620 kk-99621 ky-99905 ky-99906 kk-99610 kk-99611 hk-99102 kk-99645 kk-99646'),**S(4,1,'kk-99622 kk-99652 sendai-namboku sendai-tozai hk-99103 kk-99647 ky-99907'),**S(8,1,'kk-99623'),**S(7,1,'hk-99101')}
CARS={k:v for k,v in CARS.items() if not k.endswith('x')}
# 名前で決めるもの（番号の取りちがえを防ぐ）
NAME={'東京メトロ銀座線':(6,1),'東京メトロ丸ノ内線':(6,1),'東京メトロ日比谷線':(7,1),'東京メトロ東西線':(10,1),'東京メトロ千代田線':(10,1),'東京メトロ有楽町線':(10,1),'東京メトロ半蔵門線':(10,1),'東京メトロ南北線':(8,1),'東京メトロ副都心線':(10,1),'都営浅草線':(8,1),'都営三田線':(8,1),'都営新宿線':(10,1),'都営大江戸線':(8,1),'つくばエクスプレス':(8,1),'京王井の頭線':(5,1),'東急目黒線':(8,1),'東急大井町線':(7,1),'東急東横線':(10,1),'東急田園都市線':(10,1),'みなとみらい線':(10,1),'りんかい線':(10,1),'東葉高速鉄道':(10,1),'埼玉高速鉄道線':(8,1),'小田急江ノ島線':(10,0),'小田急多摩線':(10,1),'相鉄本線':(10,1),'相鉄いずみ野線':(10,1),'近鉄大阪線':(10,0),'近鉄奈良線':(10,0),'近鉄名古屋線':(8,0),'阪神本線':(6,0),'横浜市営地下鉄ブルーライン':(6,1),'横浜市営地下鉄グリーンライン':(6,1),'Osaka Metro 長堀鶴見緑地線':(4,1)}
LEN=[('京急',18),('京成',18),('都営浅草',18),('北総',18),('銀座線',16),('丸ノ内',18),('大江戸',16.5),('阪急',19),('京阪',18.7),('阪神',19),('山陽電',19),('名鉄',19),('西鉄',19.5),('近鉄',20.7),('相鉄',20),('東山線',15.6),('名城線',15.6),('名港線',15.6),('Osaka Metro',18.7),('横浜市営',18),('神戸市営',19)]
KEY=lambda ll:(round(ll[0],4),round(ll[1],4))
def place(PF,region,src):
    """駅の位置→{線の番号:長さ}。海外の線は、取りこんだあとで駅の名前や線の番号が変わるため、位置でさがす"""
    import glob,json;o={}
    for f in sorted(glob.glob(src+f'regions/{region}.*.json')) if PF else []:
        for l in json.load(open(f)):
            q=PF.get(l['id'])
            if not q: continue
            for b in l['branches']:
                for s in b['stations']:
                    if s['name'] in q: o.setdefault(KEY(s['ll']),{})[l['id']]=q[s['name']]
    return o
def pick(L,P):
    r={}
    for b in L['branches']:
        for s in b['stations']:
            q=P.get(KEY(s['ll']))
            if q: r[s['name']]=q.get(L['id']) or max(q.values())
    return r
def apply(L,pl):
    """L の駅に c（両数）、路線に cars（最大の両数）を入れる"""
    st=[s for b in L['branches'] for s in b['stations'] if s.get('status')!='abolished'];hs=bool(L.get('hsr'));jp=L['region'] in('hokkaido','tohoku','kanto','chubu','kinki','chugoku','shikoku','kyushu')
    n=(25 if hs else next((v for k,v in LEN if k in L['name']),20)) if jp else 20;f=lambda m:int((m+6)//n);P=[f(v) for v in pl.values() if v>=40]
    T=CARS.get(L['id']) or NAME.get(L['name'])
    if T: cap,uni=T
    elif len(P)>=3: P.sort();cap,uni=P[int(len(P)*.6)],0
    elif P: cap,uni=max(P),0
    else: return 0
    cap=max(1,min(20,cap));L['cars']=cap
    for s in st:
        v=pl.get(s['name']);c=cap if uni or not v else min(cap,f(v))
        if c<1: c=1
        s['c']=c
    return 1
