"""OpenStreetMapに線がない島・小さな国の鉄道（廃線・計画線）を、おおよその位置で src/regions/<地域>.own.json に入れる。python3 tools/make_island_lines.py（入れ直しできる）
資料にある駅や町を結んだ概略。資料が見つからない島は入れない。"""
import json,os
from make_jp_concepts import S,E
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/regions/'
W=lambda t,u:[t+' - Wikipedia','https://en.wikipedia.org/wiki/'+u];HT=[W('History of rail transport in Haiti','History_of_rail_transport_in_Haiti'),['The International Steam Pages: Haiti','https://www.internationalsteam.co.uk/trains/haiti01.htm']]
NK=['南洋興発 - Wikipedia','https://ja.wikipedia.org/wiki/南洋興発'];MP=[W('Rail transport on the Mariana Islands','Rail_transport_on_the_Mariana_Islands'),NK];CH=[W('Rail transport in Chad','Rail_transport_in_Chad')];ST=['Railways in São Tomé (sinfin.net)','https://www.sinfin.net/railways/world/saotome.html']
T=[
('xmp','saipan','サイパン島の製糖鉄道（南洋興発）','#c0562a','abolished','日本が治めていた1920年代に、南洋興発の松江春次がサトウキビを運ぶために造った、線路の幅762mmの鉄道です。チャランカノアの製糖工場から、島をほぼ1周していました。1944年の戦いのあとは、アメリカ軍が直して荷物を運びました。ガラパンの公園に、蒸気機関車が残されています。','チャランカノア（製糖工場）@145.705,15.147 ススペ@145.713,15.163 ガラパン@145.719,15.207 タナパグ@145.757,15.24 サンロケ@145.775,15.253 マタンサ@145.792,15.263 タロホホ@145.783,15.218 チャッチャ@145.77,15.182 ラウラウ@145.757,15.163 アスリート飛行場@145.728,15.125 チャランカノア@145.705,15.147',MP),
('xmp','tinian','テニアン島の製糖鉄道（南洋興発）','#a0703a','abolished','日本が治めていた時代に、テニアン島の広いサトウキビ畑と製糖工場を結んだ鉄道です。工場は1944年の戦いでこわれ、鉄道ももどりませんでした。','テニアン町（製糖工場）@145.62,14.967 マルポ@145.64,14.98 島の中央@145.632,15.02 ハゴイ@145.63,15.06',MP),
('xpw','angaur','アンガウル島の燐鉱石鉄道','#8a6a2a','abolished','パラオの南の小さな島で、燐鉱石を掘り場から桟橋へ運んだ鉄道です。ドイツの時代に始まり、日本が治めた時代も使われました。','桟橋@134.128,6.908 掘り場（島の北西）@134.136,6.922',[['神戸大学 新聞記事文庫（アンガウル燐鉱）','https://da.lib.kobe-u.ac.jp/da/np/'],W('Angaur','Angaur')]),
('xki','banaba','オーシャン島（バナバ島）の燐鉱石鉄道','#b0802a','abolished','キリバスの西のはしのバナバ島で、燐鉱石を港へ運んだ、長さ約3kmの鉄道です。線路の幅は610mmで始まり、1937年よりあとに914mm、そのあと1435mmへと広げられました。燐鉱石を掘る仕事は、1979年に終わりました。','北の掘り場@169.538,-0.848 タビアン@169.525,-0.859 ウマ（港）@169.529,-0.871',[W('Ocean Island Railway','Ocean_Island_Railway')]),
('xpf','makatea','マカテア島の燐鉱石鉄道','#a08a3a','abolished','ツアモツ諸島の、海から高くもり上がった島です。1908年から1966年まで燐鉱石を掘り、鉄道が鉱石と人を運びました。いまは森の中に、機関車と線路がさびたまま残っています。','テマオ港@-148.277,-15.827 ヴァイテパウア@-148.265,-15.828 掘り場@-148.245,-15.836',[W('Makatea','Makatea'),['Hiro’a n° 226（ポリネシア文化局）','https://www.service-public.pf/dcp/?p=12737']]),
('xnc','paita','ヌメア〜パイタ線（ニューカレドニア）','#8a4a2a','abolished','1904年にドゥンベアまで、1914年にパイタまで開業した、線路の幅1000mmの鉄道です。もっと先のブーライユまでのばす予定でしたが、お金が足りず、1940年に廃止になりました。トンネルが残っています。','ヌメア@166.443,-22.27 モンラヴェル@166.468,-22.235 トンゲ・トンネル@166.482,-22.19 ドゥンベア@166.452,-22.153 パイタ@166.367,-22.132',[W('Transport in New Caledonia','Transport_in_New_Caledonia')]),
('xmt','valletta-mdina','マルタ鉄道（バレッタ〜ムディーナ）','#b0302a','abolished','1883年に開業した、線路の幅1000mmの鉄道です。首都バレッタの地下の駅から、昔の都ムディーナまで約11kmを走りました。バスと路面電車に客をとられ、1931年に廃止になりました。駅の建物やトンネルが残っています。','バレッタ@14.51,35.896 フロリアーナ@14.503,35.891 ハムルン@14.49,35.885 ムシーダ@14.48,35.891 ビルキルカラ@14.464,35.896 アッタード@14.437,35.89 サン・サルバトーレ@14.413,35.886 ムディーナ（ミュージアム駅）@14.399,35.887',[W('Malta Railway','Malta_Railway')]),
('xfk','camber','キャンバー鉄道（フォークランド諸島）','#4a6a8a','abolished','スタンリーの港の向かい側で、海軍の無線局へ石炭を運んだ、線路の幅610mm、長さ約5.6kmの鉄道です。1915〜16年に造られ、1920年代まで使われました。人が帆をはって、風の力でトロッコを走らせたことでも知られます。世界でいちばん南の鉄道の1つでした。','キャンバー（桟橋）@-57.848,-51.683 港の北岸@-57.885,-51.683 ムーディー・ブルック（無線局）@-57.925,-51.687',[W('Camber Railway','Camber_Railway')]),
('xst','trindade','サントメ鉄道（サントメ〜トリンダーデ〜ミラグローザ）','#2a7a4a','abolished','1913年に開業した、サントメ島の国の鉄道です。サントメの町からトリンダーデまで約14kmを走り、1924年にミラグローザへ約4kmのびました。島ではほかに、カカオの農園が、長い鉄道を持っていました。','サントメ@6.731,0.337 マダレナ付近@6.69,0.32 トリンダーデ@6.68,0.297 ミラグローザ@6.655,0.283',[ST]),
('xgq','san-carlos','サン・カルロス鉄道（サンタ・イサベル〜バナパ〜バスプ・赤道ギニア）','#a0502a','abolished','スペインが治めていた時代に、ビオコ島（フェルナンド・ポー島）に造られた鉄道です。1913〜14年に開業し、首都サンタ・イサベル（いまのマラボ）から約17kmまでのびました。サン・カルロスまで行く予定でしたが、もうけが出ずに廃止になりました。','サンタ・イサベル（マラボ）@8.782,3.753 バナパ@8.775,3.71 バスプ@8.7,3.7',[W('History of rail transport in Equatorial Guinea','History_of_rail_transport_in_Equatorial_Guinea'),['The International Steam Pages: Island Tales 7','https://www.internationalsteam.co.uk/tales/islandtales07.htm']]),
('xbn','brooketon','ブルックトン炭鉱の鉄道（ブルネイ）','#5a5a5a','abolished','石炭を炭鉱からムアラの港へ運んだ、長さ約2.5kmの線です。1880年代に木のレールで始まり、鉄のレールに変わって蒸気機関車も走りました。炭鉱は1924年に閉じました。','ブルックトン炭鉱@115.05,5.017 ムアラ港@115.07,5.03',[W('Rail transport in Brunei','Rail_transport_in_Brunei')]),
('xbn','seria-badas','セリア〜バダス線（ブルネイ）','#7a5a3a','abolished','1930年代に石油の会社が造った、線路の幅600mm、長さ約19kmの鉄道です。バダスのポンプ場からセリアへ水や油田の材料を運びました。1945年には、オーストラリア軍が直して使いました。','セリア@114.325,4.61 バダス@114.415,4.565',[W('Rail transport in Brunei','Rail_transport_in_Brunei')]),
('xht','st-marc','ポルトープランス〜サン・マルク〜ヴェレット線（ハイチ）','#2a5a9a','abolished','1905年にできた国有鉄道会社が造った、線路の幅1067mmの鉄道です。海岸ぞいにサン・マルクまで約100km、さらに内陸のヴェレットまで、あわせて約145kmありました。1963年にハリケーンでこわれ、人を運ぶ列車は終わりました。','ポルトープランス@-72.343,18.55 カバレ@-72.418,18.735 アルカエ@-72.515,18.775 モンルイ@-72.71,18.95 サン・マルク@-72.692,19.108 ポン・ソンデ@-72.615,19.152 ヴェレット@-72.468,19.05',HT),
('xht','cap-bahon','カパイシアン〜グランド・リヴィエール〜バオン線（ハイチ）','#8a3a6a','abolished','1898年に工事を始め、1905年にグランド・リヴィエールまで、1913年にバオンまで開業した約39kmの線です。首都までつなぐ計画でしたが、間の山はこえられませんでした。','カパイシアン@-72.202,19.755 カルティエ・モラン付近@-72.2,19.69 グランド・リヴィエール・デュ・ノール@-72.17,19.58 バオン@-72.117,19.473',HT),
('xht','gonaives','ゴナイーヴ〜エネリー線（ハイチ）','#6a7a2a','abolished','国有鉄道の3つの区間の1つで、1913年にエネリーまでの約33kmが開業しました。1925年に線路が外されました。','ゴナイーヴ@-72.69,19.448 エネリー@-72.483,19.484',HT),
('xht','leogane','ポルトープランス〜レオガン線（ハイチ）','#c07a2a','abolished','キュル・ド・サック平野鉄道が造った、線路の幅762mm、長さ約36kmの線です。のちに砂糖の会社ハスコがサトウキビを運びました。1983年に線路が外されました。','ポルトープランス@-72.343,18.55 カルフール@-72.4,18.537 グレシエ@-72.52,18.543 レオガン@-72.632,18.511',HT),
('xht','manneville','ポルトープランス〜マンヌヴィル線（ハイチ）','#3a8a7a','abolished','キュル・ド・サック平野鉄道が造った、ソマートル湖へ向かう長さ約43kmの線です。のちに砂糖の会社ハスコの線になりました。','ポルトープランス@-72.343,18.55 クロワ・デ・ブーケ@-72.227,18.577 トマゾー@-72.092,18.652 マンヌヴィル@-72.02,18.63',HT),
('xbi','musongati','ウヴィンザ〜ムソンガティ線（タンザニア・ブルンジ標準軌鉄道）','#2a8a3a','construction','ブルンジで最初の鉄道です。タンザニアの中央線のウヴィンザから、国境のマラガラシ川をこえ、ニッケルの鉱山があるムソンガティまで約240kmを、線路の幅1435mmの電化された線で結びます。2025年8月に起工の式があり、2026年12月に本線の工事が始まりました。','ウヴィンザ@30.387,-5.103 カスル@30.103,-4.575 マラガラシ（国境）@30.2,-4.15 ルタナ@30.0,-3.93 ムソンガティ@30.08,-3.74',[W('Uvinza–Musongati–Gitega Railway','Uvinza–Musongati–Gitega_Railway'),['Daily News（2026年12月）','https://dailynews.co.tz/tanzania-begins-construction-of-240km-sgr-line-from-kigoma-to-burundi/']]),
('xbi','gitega','ムソンガティ〜ギテガ線（計画）','#6aaa6a','planned','ムソンガティから、ブルンジの首都ギテガまで約46kmを延ばす計画です。その先は、コンゴ民主共和国の東へつなぐことも考えられています。','ムソンガティ@30.08,-3.74 ギテガ@29.93,-3.427',[W('Tanzania–Burundi Standard Gauge Railway','Tanzania–Burundi_Standard_Gauge_Railway')]),
('xye','aden-lahej','アデン鉄道（マアッラ〜シェイク・オスマン〜ラヘジ）','#a0602a','abolished','イエメンの南の港アデンから、北のラヘジの方へのびていた、線路の幅1000mmの鉄道です。第一次世界大戦の時に、イギリス軍がインドの線路と機関車を使って造り、のちに人も運びました。1929年に廃止になりました。イエメンで走った鉄道は、これだけです。','マアッラ@45.01,12.79 シェイク・オスマン@44.985,12.885 ダル・アミール付近@44.94,12.96 ラヘジ@44.882,13.057',[W('Aden','Aden'),W('Lahej','Lahej')]),
('xrw','isaka-kigali','イサカ〜キガリ線（計画・ルワンダ）','#2a7aba','planned','ルワンダで最初の鉄道になる計画です。タンザニアのイサカから、国境のルスモを通って首都キガリまで、線路の幅1435mmの線を引きます。いまは調べる段階で、工事の時期は決まっていません。','イサカ@32.93,-3.9 カハマ@32.6,-3.835 ニャカナジ付近@31.23,-3.07 ルスモ（国境）@30.785,-2.385 キブンゴ付近@30.53,-2.16 キガリ@30.12,-1.97',[['アフリカ連合 PIDA（中央回廊の標準軌鉄道）','https://www.au-pida.org/prospectus/brochure-onepage.php?id=60']]),
('xtd','cameroon-west','ンガウンデレ〜ガルア〜マルア〜ンジャメナ線（西まわりの案・計画）','#c0502a','planned','カメルーンの鉄道の終点ンガウンデレから、チャドの首都ンジャメナまで延ばす約997kmの計画です。2026年6月にカメルーンがこの道すじを選んだと伝えられましたが、チャドは「まだ決まっていない」と発表しました。','ンガウンデレ@13.583,7.327 ガルア@13.39,9.3 マルア@14.32,10.595 クセリ@15.03,12.077 ンジャメナ@15.045,12.11',CH+[['Afrik.com（2026年6月）','https://www.afrik.com/ferroviaire-cameroun-tchad-yaounde-tranche-pour-le-trace-occidental-n-djamena-dement-toute-validation']]),
('xtd','cameroon-east','ンガウンデレ〜ムンドゥ〜ボンゴル〜ンジャメナ線（東まわりの案・計画）','#d08a2a','planned','チャドの南の町ムンドゥを通る、約878kmの案です。チャドはこちらを望んでいます。ンガウンデレ〜ムンドゥ385km、ムンドゥ〜ボンゴル228km、ボンゴル〜ンジャメナ265kmです。','ンガウンデレ@13.583,7.327 クテレ（国境）@15.6,7.9 ムンドゥ@16.085,8.567 ケロ@15.806,9.31 ボンゴル@15.372,10.28 ンジャメナ@15.045,12.11',CH+[['KOACI（2024年12月）','https://www.koaci.com/article/2024/12/30/cameroun/economie/cameroun-yaounde-va-lancer-sous-peu-un-megaprojet-ferroviaire-de-3600-milliards-fcfa-vers-le-tchad_183415.html']]),
('xtd','sudan','ンジャメナ〜アベシェ〜アドレ線（スーダン方面・計画）','#8a5a9a','planned','ンジャメナから東へ、アベシェを通って、スーダンの国境のアドレまで約836kmを結ぶ計画です。2011年に中国の会社と契約しましたが、工事は進んでいません。','ンジャメナ@15.045,12.11 マサゲ@15.436,12.476 アティ@18.333,13.216 ウム・ハジェル@19.692,13.296 アベシェ@20.833,13.829 アドレ@22.2,13.467',CH),
]
N=dict(xmp='北マリアナ諸島',xpw='パラオ',xki='キリバス',xpf='フランス領ポリネシア',xnc='ニューカレドニア',xmt='マルタ',xfk='フォークランド諸島',xst='サントメ・プリンシペ',xgq='赤道ギニア',xbn='ブルネイ',xht='ハイチ',xbi='ブルンジ',xrw='ルワンダ',xtd='チャド',xye='イエメン')
if __name__=='__main__':
    c=json.load(open(R+'../config.json'));by={}
    for t in T: by.setdefault(t[0],[]).append(t)
    for r,ts in by.items():
        L=[]
        for _,i,n,col,s,x,st,src in ts:
            st=S(st);seen=set();L.append(dict(id=r+'-'+i,name=n,operator='',kind='rail',color=col,colorSource='custom',status=s,summary=x+E,paths=[dict(status=s,approx=True,coords=[q for _,q in st])],branches=[dict(title='主な地点（概略）',stations=[dict(name=a,ll=q,status=s,rank=2,note='位置は推定') for a,q in st if not(a in seen or seen.add(a))])],notes=[],sources=src,region=r))
        json.dump(L,open(f'{R}{r}.own.json','w'),ensure_ascii=False,separators=(',',':'))
        if not any(z['id']==r for z in c['regions']): c['regions'].append(dict(id=r,name=N[r],country=N[r]))
        P=[p for l in L for q in l['paths'] for p in q['coords']]
        for f in [f'{R}{r}.osm.json']:
            if os.path.exists(f): P+=[p for l in json.load(open(f)) for q in l['paths'] for p in q['coords']]
        bb=[round(v,3) for v in(min(p[0] for p in P)-.03,min(p[1] for p in P)-.03,max(p[0] for p in P)+.03,max(p[1] for p in P)+.03)]
        c['views']=[v for v in c['views'] if v[0]!=r]+[[r,N[r],bb]]
        if not any(r in v for _,v in c['viewGroups']): c['viewGroups'].append([N[r],[r]])
        print(r,len(L))
    json.dump(c,open(R+'../config.json','w'),ensure_ascii=False,indent=1)
