"""ニューヨーク・サンフランシスコ・ニュージーランド・シドニーの日本語名の表。python3 tools/make_en_overrides.py [ny sf nz syd]
 線の名前と説明は src/en-named.txt（~ 区切り）。表にない線は en_kana.py で自動でカタカナにする。"""
import json,re,sys,os
from en_kana import name as K
from make_in_overrides import col
from make_sea_overrides import WP,W
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
Z=dict(ny='ニューヨーク',sf='サンフランシスコ',nz='ニュージーランド',syd='シドニー')
SRC=dict(ny=[WP('New York City Subway','New_York_City_Subway'),WP('Long Island Rail Road','Long_Island_Rail_Road'),WP('Metro-North Railroad','Metro-North_Railroad')],sf=[WP('Bay Area Rapid Transit','Bay_Area_Rapid_Transit'),WP('Muni Metro','Muni_Metro'),WP('Caltrain','Caltrain')],nz=[WP('Rail transport in New Zealand','Rail_transport_in_New_Zealand'),W('City Rail Link（オークランド市）','https://ourauckland.aucklandcouncil.govt.nz/news/2026/09/a-defining-moment-for-auckland-as-city-rail-link-opens/')],syd=[WP('Sydney Trains','Sydney_Trains'),WP('Sydney Metro','Sydney_Metro'),WP('Light rail in Sydney','Light_rail_in_Sydney')])
AP='線と駅の位置はおおよそです。'
RAW=dict(ny=[dict(name='インターボロー・エクスプレス（IBX・ブルックリン〜クイーンズ・計画）',operator='MTA',color='#5a3a9a',status='planned',text='ブルックリンのベイ・リッジから、クイーンズのジャクソン・ハイツまで、いまの貨物線にそって走る、約23kmのライトレールの計画です。マンハッタンを通らずに、17の地下鉄の線とつながります。'+AP,src=[WP('Interborough Express','Interborough_Express')],stations=[['ブルックリン・アーミー・ターミナル',[-74.024,40.645]],['ニュー・ユトレヒト・アベニュー',[-73.997,40.624]],['マクドナルド・アベニュー',[-73.975,40.625]],['フラットブッシュ',[-73.945,40.632]],['ブロードウェイ・ジャンクション',[-73.904,40.679]],['メトロポリタン・アベニュー',[-73.887,40.711]],['グランド・アベニュー',[-73.884,40.727]],['ルーズベルト・アベニュー',[-73.891,40.747]]]),
dict(name='ニューヨークの高架鉄道（3番街線・6番街線・廃線）',operator='IRT',color='#8a4a2a',status='abolished',text='1870年代から、マンハッタンの大通りの上を、蒸気機関車、のちに電車が走った高架の鉄道です。6番街線は1938年、2番街線は1942年、3番街線は1955年（ブロンクスの区間は1973年）になくなり、地下鉄に代わりました。3番街線を描いています。'+AP,src=[WP('IRT Third Avenue Line','IRT_Third_Avenue_Line')],stations=[['サウス・フェリー',[-74.013,40.702]],['チャタム・スクエア',[-73.997,40.7135]],['ヒューストン・ストリート',[-73.9925,40.7245]],['42丁目',[-73.975,40.7505]],['89丁目',[-73.9525,40.7805]],['125丁目',[-73.9365,40.803]],['149丁目',[-73.9175,40.8165]],['フォーダム・ロード',[-73.89,40.861]],['ガン・ヒル・ロード',[-73.867,40.8775]]])],
sf=[dict(name='キー・システム（オークランド〜サンフランシスコの電車・廃線）',operator='キー・システム',color='#d9780a',status='abolished',text='海の向こうのオークランドやバークレーから、はじめは船に乗りつぎ、1939年からはベイ・ブリッジの下の段を電車で渡って、サンフランシスコへ走りました。1958年に廃止され、橋の線路は自動車の道になりました。'+AP,src=[WP('Key System','Key_System')],stations=[['トランスベイ・ターミナル',[-122.396,37.7895]],['イェルバ・ブエナ島',[-122.367,37.811]],['オークランド（ベイ・ブリッジ東側）',[-122.302,37.827]],['40丁目',[-122.268,37.83]],['ピードモント',[-122.247,37.828]]])],
nz=[dict(name='オークランド〜空港〜マウント・ロスキルのライトレール（取りやめ）',operator='',color='#7a7a9a',status='unbuilt',text='オークランドの中心から、マウント・ロスキル、マンゲレを通って空港へ向かう、約24kmのライトレールの計画です。2024年1月に、新しい政府が取りやめました。'+AP,src=[WP('Auckland Light Rail','Light_rail_in_Auckland')],stations=[['ウィンヤード',[174.756,-36.843]],['マウント・ロスキル',[174.735,-36.91]],['オネフンガ',[174.785,-36.925]],['マンゲレ',[174.795,-36.965]],['オークランド空港',[174.785,-37.005]]])],syd=[])
WL=dict(syd=[('メイン・ウェスタン線（シドニー〜ブルー・マウンテンズ〜リスゴー）',[[151.2065,-33.883],[151.0942,-33.8717],[151.0118,-33.8325],[151.0053,-33.8176],[150.9077,-33.7684],[150.6966,-33.75],[150.3115,-33.7126],[150.1574,-33.4803],[150.066,-33.41]]),('メイン・サウス線（シドニー〜ゴールバーン〜メルボルン方面）',[[151.0118,-33.8325],[150.9267,-33.9247],[150.8933,-33.9722],[150.8146,-34.0638],[150.612,-34.179],[150.449,-34.4517],[150.3715,-34.5453]]),('メイン・ノース線（シドニー〜ゴスフォード〜ニューカッスル）',[[151.0942,-33.8717],[151.0822,-33.7727],[151.0987,-33.7027],[151.3415,-33.4236],[151.425,-33.285],[151.7287,-32.9228],[151.552,-32.738]]),('サウス・コースト線（シドニー〜ウロンゴン〜ボマデリー）',[[151.2065,-33.883],[151.1667,-33.9146],[151.1024,-33.9676],[151.0571,-34.0316],[150.9945,-34.1345],[150.92,-34.3178],[150.8884,-34.4269],[150.8545,-34.6724]]),('シドニーの近郊のつなぎの線（リッドカム〜カブラマッタほか）',[[151.045,-33.8635],[151.011,-33.885],[150.938,-33.895]])])
def assign(r):
    import in_ways
    if r not in WL: return []
    G=in_ways.graph(r,'登録がない引込線|路面電車',.012,lambda L:not L.get('route'));T=[(n,[[(str(i),tuple(q)) for i,q in enumerate(c)]],'','') for n,c in WL[r]]
    return [dict(match='名前の登録がない鉄道（.*',lines=in_ways.ways(T,*G)[1],tol=.012)]
def main(rs):
    NT=[]
    for l in open(R+'en-named.txt'):
        if l[0]=='#' or not l.strip(): continue
        a=[x.strip() for x in l.rstrip('\n').split('~')];a+=['']*(7-len(a));NT.append(a)
    for r in rs:
        A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};au=[];bad=[];ma=r=='nz';tv={}
        for z,m,n,c,t,f,s in NT:
            if c and z==r and n not in tv: tv[n]={k:v for k,v in dict(name=n,color=c,text=t,src=SRC[r],future=f,status=s).items() if v}
        for n,_ in WL.get(r,[]): L[n]=dict(tv.get(n) or dict(name=n,color='#6a8a9a',text='シドニーの近郊で、幹線どうしをつなぐ線です。1924年ごろに開業しました。',src=SRC[r][:1]))
        for l in A:
            k=l.get('native') or l['name'];un='登録がない' in l['name']
            v=next((tv[a[2]] for a in NT if a[0]==r and (re.fullmatch(a[1],k) or re.fullmatch(a[1],l['name']))),None)
            if v:
                v=dict(v)
                if v.get('status')=='planned' and l['status']=='abolished' or v.get('status')=='freight' and l['status']!='active': v.pop('status')
                L[k if not un else l['name']]=v;continue
            if un: continue
            n=K(re.sub(r'\b(old|former|Former|Old) ','',k),ma)
            if not n or len(re.sub('[^A-Za-z]','',n))>6: n=k;bad.append(k)
            if not re.search('(線|支線|鉄道|本線|地区線|支線区|側線|軌道|トレイル（線路跡の道）|電車)$',n): n+='線'
            t={'abolished':'廃止された線です。くわしい歴史は、まだ調べられていません。','active':'地域の支線です。','freight':'貨物の線です。','construction':'建設中の線です。','planned':'計画の線です。'}[l['status']]
            L[k]=dict(name=n,color=col(n),text=f'{Z[r]}{"州" if r=="ny" else ""}の{t}現地の名前は「{k}」です。',src=SRC[r][:1]);au.append((k,n))
        import math;ln=lambda l:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111 for p in l['paths'] for a,b in zip(p['coords'],p['coords'][1:]))
        G={}
        for l in A: G[l.get('native') or l['name']]=G.get(l.get('native') or l['name'],0)+ln(l)
        ST={l.get('native') or l['name']:l['status'] for l in A}
        for k,n in au:   # 3kmに満たない線と、番号だけの線は1つにまとめる
            if G[k]<3 or not re.search('[A-Za-z]{3}',k):
                x=ST[k]=='abolished';m=('短い廃線' if x else '短い線・駅や工場の中の線')+f'（{Z[r]}）';L[k]=dict(name=m,color='#8a8078' if x else '#8a96a0',text='短い区間をまとめたものです。',src=SRC[r][:1])
        for l in A:
            for b in l['branches']:
                for s in b['stations']:
                    q=s.get('native') or s['name'];n=K(q,ma)
                    if n: S[q]=dict(name=n)
                    else: bad.append(q)
        json.dump(dict(script='en',native='英語の表記',clipShrink=0,lines=L,stations=S,drop=[],assign=assign(r),addRaw=RAW[r]),open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        print('##',r,'駅',len(S),'読めない',bad[:40],'\n 自動',len(au),au[:70],'\n 駅名の例',[(k,v['name']) for k,v in list(S.items())[::max(1,len(S)//110)]])
if __name__=='__main__': main(sys.argv[1:] or list(Z))
