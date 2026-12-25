"""旅客列車の系統（route=train など）も観光列車も通らない線の区間を src/freight-paths.json に書く。
python3 tools/find_freight.py <系統の通る場所.npy> <観光の線の場所.npy>（どちらも0.002度のマスの番号）。audit_lines.py のあとで使う。"""
import collections,json,os,pickle,re,sys
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
# 系統がよく登録されていて、貨物だけの線が多い国は区間ごと。ほかの国は、駅も系統もない路線だけ
PATH={'アメリカ','カナダ','オーストラリア','ニュージーランド','ブラジル','メキシコ'}
TK=re.compile('地下鉄|路面電車|トラム|モノレール|ケーブル|ライトレール|保存|観光|公園|レールバイク|メトロ|トロリー|空港|狭軌|軌道|遊|博物|系統|LRT|子ども|歴史|登山|動物|ミニ|近郊|郊外|トンネル|コンフェデレーション')
EX=re.compile('マヤ鉄道|アディロンダック|コンウェイ|マウント・フッド|ウィルダネス|スキチューブ|アサートン|ストラトフォード|ブレナム|オプア支線|ベルファスト|ハワイの砂糖|ナラガンセット・ベイ|オイル・クリーク|イースト・トロイ|バージニア・トラッキー|キャッツキル|アーケード・アティカ|キングストン支線|サンプター|テキサス・ステート|ウェスト・チェスター|ノーザン・セントラル鉄道・ヨーク|シャルルヴォワ|グリーン線|グリーン・マウンテン|補助線（リオ|ペルース|パラナ鉄道|テオティワカン|ロトルア|フェアリー|ケトル・バレー|森の木を運んだ|マイリンケ|建設中|工事中|造りかけ|計画|カヘティ|ボルジョミ|デーオバンド|ペーララム|チェプの森林|プエルト・モチョ|北京市|ラシュト')
SUGAR=re.compile('製糖鉄道|さとうきび')
A=pickle.load(open('/tmp/aud.pkl','rb'));u=np.unique(np.concatenate([np.load(f) for f in sys.argv[1:]]))
v=np.unique(np.concatenate([u+dx*10**6+dy for dx in(-1,0,1) for dy in(-1,0,1)]))
def cells(c):
    c=np.asarray(c,float);d=np.abs(np.diff(c,axis=0)).max(1);m=np.maximum(1,(d/.002).astype(int)+1);k=np.repeat(np.arange(len(m)),m);t=(np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m))/m[k]
    q=c[k]+(c[k+1]-c[k])*t[:,None];z=(np.floor(q[:,0]/.002).astype(np.int64)+1)*10**6+np.floor(q[:,1]/.002).astype(np.int64)
    i=np.minimum(np.searchsorted(v,z),len(v)-1);return len(z),int((v[i]==z).sum())
O=collections.defaultdict(list);T=collections.Counter()
for l in A:
    if l['_t']!='osm' or l['kind']!='rail' or l.get('hsr'): continue
    ps=[p for p in l['paths'] if p['status']=='active' and len(p['coords'])>1]
    if not ps: continue
    su=SUGAR.search(l['name'])
    if not su and (TK.search(l['name']) or EX.search(l['name'])): continue
    w=[cells(p['coords']) for p in ps];n=sum(x[0] for x in w);cv=sum(x[1] for x in w)/n;ns=sum(s['status']=='active' for b in l['branches'] for s in b['stations'])
    if su: s=ps
    elif l['_c'] in PATH: s=[] if cv>.85 else [p for p,x in zip(ps,w) if x[1]/x[0]<.35]
    else: s=ps if cv<.12 and ns==0 and l['_km']>2 else []
    for p in s: c=p['coords'];O[l['_r']].append(list(c[len(c)//2]));T[l['_c']]+=1
json.dump(O,open(R+'src/freight-paths.json','w'),separators=(',',':'));print(sum(T.values()),T.most_common(20),os.path.getsize(R+'src/freight-paths.json')/1e6)
