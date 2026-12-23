"""イギリス（eng sct wls nir）の src/overrides/<地域>.json を作る。駅名・路線名のカタカナは uk_kana.py"""
import json,os,re,sys,hashlib,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from uk_kana import D
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
W=lambda t,u:[t,u]
km=lambda c:sum(math.hypot((p[0]-q[0])*math.cos(math.radians(p[1])),p[1]-q[1])*111.32 for p,q in zip(c,c[1:]))
def kana(s,strict=True):
    """すべての言葉が辞書にあるときだけカタカナにする。strict=False なら、分からない言葉は英語のまま残す"""
    q=re.split(r"[\s\-–]+",s.strip());o=[]
    for w in q:
        b=w.strip(".,");k=D.get(b) or D.get(b.capitalize()) if b else None
        if not k:
            if strict: return None
            o.append(w);continue
        o.append(k)
    r='';p=False
    for x in o:
        e=bool(re.match('[A-Za-z0-9]',x));r+=('・' if r and not(e or p) and not re.search('^(空港|大学|病院|停留所)$',x) else ' ' if r and (e or p) else '')+x;p=e
    return r
TY=[(r'Main Line$','本線'),(r'Light Railway( Company)?$','軽便鉄道'),(r'Narrow Gauge Railway$','狭軌鉄道'),(r'Suburban Railway$','近郊鉄道'),(r'Union Railway$','連合鉄道'),(r'Military Railway$','軍用鉄道'),(r'Quarry (Railway|Tramway|Line)$','採石場の鉄道'),(r'Quarry Branch( Line)?$','採石場の支線'),(r'Colliery (Railway|Line|Tramway)$','炭鉱鉄道'),(r'Colliery Branch( Line)?$','炭鉱の支線'),(r'(Colliery|Collieries)$','炭鉱の線'),(r'Mineral (Railway|Line|Branch|Tramway)$','鉱山鉄道'),(r'Ironstone Railway$','鉄鉱山の鉄道'),(r'Joint Railway$','共同鉄道'),(r'Joint Line$','共同線'),(r'Direct Railway$','直通鉄道'),(r'Branch Railway$','支線'),(r'(Goods|Freight) (Branch|Line)( Line)?$','貨物線'),(r'Branch( Line)?$','支線'),(r'(Railway )?(Path|Walkway|Trail|Greenway|Railway Walk)$','線の跡の道'),(r'(Wagonway|Waggonway)$','馬車軌道'),(r'(Tramway|Tramroad)$','軌道'),(r'Extension( Railway| Line)?$','延長線'),(r'Loop( Line)?$','ループ線'),(r'Relief Line$','の緩行線'),(r'Avoiding Line$','の迂回線'),(r'(Curve|Chord|Spur|Link|Link Line|Line Link)$','の短絡線'),(r'(Sidings?|Loops)$','の側線'),(r'Test Track$','試験線'),(r'(Railway|Railroad)( Company)?$','鉄道'),(r'Lines?$','線'),(r'Canal$','運河の軌道')]
def line(n):
    n=re.sub(r'^(GS ?& ?WR?|G\.S\. & W\.Railway,|GSWR|MGWR|M\.G\.W\.R|M&GW|GNR|GN|Great Southern and Western( Railway)?|IÉ)\s+(?=\S)','',n).strip('() ')
    n=re.sub(r'^(NEM\d|MGE|SRS [\d.]+|Strategic Rail Route \d+)\s*:?\s*','',n);n=re.sub(r'\s*\((trackage|Goods Line|[^)]*(Via Arrival|planned)[^)]*)\)|\s*[Tt]rackage$|\bM&GN$','',n).strip();n=re.sub(r'^(Dart [ABC]) - ','',n);n=n.replace(' And ',' and ').replace('Trackage','').strip();n=re.sub(r'\bJn\b|\bJcn\b|\bJuction\b','Junction',n)
    n=re.sub(r'\s*\((Ireland|Leicester|Sutton|North Fife|Proof House Junction)\)','',n);n=re.sub(r'(Railway) [-–] ',r'\1 ',n)
    ex='';m=re.search(r'\s*\(([^)]+)\)\s*$',n)
    if m:
        ex=m[1];n=n[:m.start()].strip();v=re.match('[Vv]ia (.+)',ex);ex=f'（{kana(v[1],False)}経由）' if v else f'（{line(ex)}）'
    v=re.search(r'\s+via\s+(.+?)(\s+[Ll]ine)?$',n)
    if v: ex=f'（{kana(v[1],False)}経由）'+ex;n=n[:v.start()]+(' Line' if v[2] else '')
    n=re.sub(r'\bbranch line$','Branch',n);n=re.sub(r'\bline$','Line',n);n=re.sub(r'\bbranch$','Branch',n)
    t=''
    for p,j in TY:
        m=re.search(p,n)
        if m and m.start()>0: t=j;n=n[:m.start()].strip();break
    j2=lambda x:kana(re.sub(r'\s+Junction$',' Junction',x),False)
    ends=re.split(r'\s+to\s+|\s*(?:=>|→)\s*|\s+[-–—]\s+|(?<=[a-z])–(?=[A-Z])',n)
    if len(ends)==1 and re.fullmatch(r'[A-Z][a-z]+-[A-Z][a-z]+( upon Trent)?',n) and not re.search('Cross|Mid|Saint|Ellesmere',n): ends=n.split('-',1)
    out=[]
    for e in ends:
        p=re.split(r'\s*,\s*|\s+(?:and|&)\s+',e);out.append('・'.join(j2(x) for x in p if x))
    s='〜'.join(out)
    if t[:1]=='の' or not t: s=s+t
    else: s=s+(' ' if re.search('[A-Za-z0-9.)]$',s) else '')+t
    s=re.sub(r'・? ?Line\b','線',s);s=re.sub(r' ?Railway( Company)?( \(アイルランド\))?','鉄道',s);s=re.sub(r' ?Branch\b','支線',s)
    return s+ex
WP=lambda t,u:W(t+' - Wikipedia','https://en.wikipedia.org/wiki/'+u)
BE=WP('Beeching cuts','Beeching_cuts')
TB='ロンドン地下鉄（チューブ）の'
def tube(p,n,c,t): return (p,'ロンドン地下鉄 '+n,c,TB+'路線です。'+t)
# 正規表現（全体に一致）, 日本語名, 色, 説明[, 出典[, 予定]]
M=[('West Coast Main Line|Gretna Junction? to Glasgow Central \\(via Beattock\\)|Gretna Jn to Glasgow Central \\(via Beattock\\)|Trent Valley Line|Basford Hall Independent Lines|Liverpool Lime Street - Birmingham \\(Slow Lines\\)','西海岸本線（West Coast Main Line）','#c0304a','ロンドンのユーストン駅から、バーミンガム、クルー、プレストン、カーライルを通ってグラスゴーへ向かう、イギリスで最もいそがしい幹線の一つです。1830年代のロンドン・バーミンガム鉄道やグランド・ジャンクション鉄道などがつながってできました。カーブで車体をかたむける列車が走ります。'),
('East Coast (Main|Relief) Line','東海岸本線（East Coast Main Line）','#1d3a7a','ロンドンのキングズ・クロス駅から、ピーターバラ、ヨーク、ニューカッスルを通ってエディンバラへ向かう幹線です。1938年7月、グランサムの南の下り坂で、蒸気機関車「マラード号」が時速約203kmを出し、蒸気機関車の世界記録になりました。'),
('Midland Main Line.*','ミッドランド本線（Midland Main Line）','#8a2b3a','ロンドンのセント・パンクラス駅から、レスター、ダービー、ノッティンガムを通ってシェフィールドへ向かう幹線です。'),
('Great Western Main Line|Paddington to Reading|Reading-Didcot','グレート・ウェスタン本線（Great Western Main Line）','#0a4a2a','ロンドンのパディントン駅から、レディング、スウィンドンを通ってブリストルへ向かう幹線です。技術者のブルネルが設計し、1841年に全線が開業しました。はじめは線路の幅が2,140mmもある広い線路で、1892年に今の1,435mmにそろえられました。'),
('Paddington to Penzance|Reading to Taunton Line|Reading–Taunton Line','レディング〜トーントン線（ロンドン〜ペンザンスの近道）','#2a5a3a','ロンドンから、ブリストルを通らずにデヴォンやコーンウォールへ向かう近道の線です。'),
('Great Eastern Main Line|SRS 07.01 Liverpool Street – Shenfield','グレート・イースタン本線（Great Eastern Main Line）','#2b5a9a','ロンドンのリバプール・ストリート駅から、チェルムスフォード、コルチェスター、イプスウィッチを通ってノリッジへ向かう幹線です。'),
('South West Main Line','サウス・ウェスタン本線（South West Main Line）','#2b6a4a','ロンドンのウォータールー駅から、サウサンプトン、ボーンマスを通ってウェイマスへ向かう幹線です。'),
('(South ?[Ee]astern|South Eastern|Old Southeastern) Main Line','サウス・イースタン本線（South Eastern Main Line）','#2a6a6a','ロンドンからトンブリッジ、アシュフォードを通ってドーバーへ向かう幹線です。'),
('Chatham Main Line.*','チャタム本線（Chatham Main Line）','#3a6a8a','ロンドンのヴィクトリア駅から、チャタム、ファヴァーシャムを通ってドーバーやラムズゲートへ向かう幹線です。'),
('Brighton Main Line.*|BML2','ブライトン本線（Brighton Main Line）','#4a7a2a','ロンドンから、ガトウィック空港を通って海辺の街ブライトンへ向かう幹線です。1841年に全線が開業しました。'),
('Chiltern Main Line.*','チルターン本線（Chiltern Main Line）','#3a4a8a','ロンドンのメリルボーン駅からバンベリーを通ってバーミンガムへ向かう幹線です。'),
('West of England Line','ウェスト・オブ・イングランド線（ベイジングストーク〜エクセター）','#5a7a3a','ベイジングストークから、ソールズベリーを通ってエクセターへ向かう線です。'),
('West of England Line#x',None,None,None),
('Cornish Main Line','コーンウォール本線（Cornish Main Line）','#8a6a1a','プリマスからイングランドの西の端のペンザンスへ向かう線です。プリマスの西では、ブルネルが設計して1859年に開業したロイヤル・アルバート橋で、テイマー川を渡ります。'),
('Bristol to Exeter Line','ブリストル〜エクセター線','#2a6a5a','ブリストルとエクセターを結ぶ幹線です。1844年に全線が開業しました。'),
('South Devon Main Line','南デヴォン本線（エクセター〜プリマス）','#2a6a7a','エクセターからプリマスへ向かう幹線です。ドーリッシュでは、海のすぐそばの堤防の上を走ります。2014年2月の嵐で堤防がくずれ、2か月ほど不通になりました。'),
('Channel Tunnel Rail Link','ハイスピード1（HS1・英仏海峡トンネル連絡線）','#6b3a9a','ロンドンのセント・パンクラス駅と英仏海峡トンネルを結ぶ、イギリスで最初の本格的な高速鉄道です。2003年に一部が、2007年11月に全線が開業しました。パリやブリュッセルへ行くユーロスターと、ケント州への快速列車が走ります。'),
('Channel Tunnel / Tunnel sous la Manche.*','英仏海峡トンネル（ユーロトンネル）','#6b3a9a','ドーバー海峡の下をくぐって、イギリスのフォークストンとフランスのカレーの近くを結ぶ、長さ約50kmのトンネルです。1994年に開業しました。ユーロスターのほか、車を載せる列車や貨物列車が走ります。'),
('HS2.*|High Speed 2.*|Colne Valley Viaduct.*','ハイスピード2（HS2・建設中）','#d0406a','ロンドンとバーミンガムを結ぶために造っている高速鉄道です。はじめはマンチェスターやリーズまで延びる計画でしたが、2023年にバーミンガムより北は取りやめになりました。',[W('HS2（2026年5月の議会への報告）','https://www.miragenews.com/hs2-report-to-parliament-may-2026-update-1676370/'),W('英国議会 決算委員会（HS2とユーストン）','https://publications.parliament.uk/pa/cm5902/cmselect/cmpubacc/611/report.html')],'最初に開業するオールド・オーク・コモン〜バーミンガムは、2036年5月〜2039年10月の見込みです。ユーストンまでの全線は、2040年5月〜2043年12月の見込みです。'),
('Crossrail','エリザベス線（クロスレール）','#6950a1','ロンドンの地下を東西につらぬき、西のレディングやヒースロー空港と、東のシェンフィールドやアビー・ウッドを結ぶ線です。2022年5月24日に開業しました。地図では、新しく造った地下の区間を描いています。'),
('East West Rail.*','イースト・ウェスト・レール（オックスフォード〜ケンブリッジ）','#c0702a','1967年に旅客列車がなくなった、オックスフォードとケンブリッジを結ぶ線をよみがえらせる計画です。',[WP('East West Rail','East_West_Rail'),W('WooSee（2026年12月）','https://woosee.pro/en/east-west-rail-oxford-milton-keynes-delay/')],'最初のオックスフォード〜ブレッチリーは、2024年10月に工事が終わりましたが、旅客列車の開業日はまだ決まっていません。ベッドフォード〜ケンブリッジは2030年代の計画です。'),
('Oxford to Bicester Line|Varsity Line','オックスフォード〜ブレッチリー〜ベッドフォード線','#c0702a','オックスフォードから東へ、ビスター、ブレッチリーを通る線です。大学の街のケンブリッジまで続いていたので「ヴァーシティ（大学）線」と呼ばれました。',[WP('East West Rail','East_West_Rail')]),
('Settle-Carlisle Line','セトル〜カーライル線（Settle–Carlisle）','#7a2b4a','ヨークシャーの丘をこえてカーライルへ向かう、イギリスで最も景色がよいといわれる線です。1870年代に造られ、24のアーチが並ぶリブルヘッド高架橋が有名です。1980年代に廃止されそうになりましたが、反対の運動が広がり、1989年4月に残ることが決まりました。',[WP('Settle–Carlisle line','Settle%E2%80%93Carlisle_line'),W('英国議会の議事録（1989年4月11日）','https://api.parliament.uk/historic-hansard/written-answers/1989/apr/11/settle-carlisle-railway')]),
('Tyne Valley Line','タイン・バレー線（ニューカッスル〜カーライル）','#3a7a6a','ニューカッスルとカーライルを結び、イングランドの東と西の海岸をつなぐ線です。1838年に全線が開業しました。'),
('Cumbrian Coast Line|Carnforth Barrow and Carlisle Line|Furness Line','カンブリア海岸線・ファーネス線','#2a7a8a','カーンフォースからバロー、ホワイトヘイヴンを通ってカーライルへ、湖水地方のまわりの海辺を走る線です。'),
('Cotswold Line','コッツウォルド線','#8a7a2a','オックスフォードから、コッツウォルズの丘を通ってウスター、ヘレフォードへ向かう線です。'),
('Blyth and Tyne Line.*','ノーサンバーランド線（ニューカッスル〜アシントン）','#3a6a3a','炭鉱のための線で、1964年に旅客列車がなくなりましたが、2024年12月に60年ぶりに旅客列車が復活しました。2026年3月29日にベドリントン駅が開業して、予定の6駅がそろいました。',[W('Rail Business Daily（2026年12月）','https://news.railbusinessdaily.com/2026-delivers-decade-high-for-new-railway-station-openings/')]),
('St Andrews Junction to Kings Norton Line','キャンプ・ヒル線（バーミンガム）','#8a4a2a','バーミンガムの南を走る線です。1941年に駅が閉じて、長いあいだ貨物列車や特急だけが通っていましたが、2026年4月7日にキングズ・ヒースなど3駅が開業し、80年以上たって普通列車が復活しました。',[W('International Railway Journal（2026年4月）','https://www.railjournal.com/passenger/commuter-rail/new-stations-open-in-britains-west-midlands/')]),
('Dartmoor Line','ダートムーア線（エクセター〜オークハンプトン）','#5a6a3a','1972年に定期の旅客列車がなくなりましたが、2021年11月に復活した線です。'),
('Hope Valley Line','ホープ・バレー線（シェフィールド〜マンチェスター）','#4a7a4a','ピーク地方の谷を通って、シェフィールドとマンチェスターを結ぶ線です。'),
('Tees Valley Line|Darlington and Saltburn Line','ティーズ・バレー線（ダーリントン〜ソルトバーン）','#7a5a2a','1825年9月27日に開業した、蒸気機関車を使う世界で最初の公共の鉄道、ストックトン・ダーリントン鉄道の流れをくむ線です。'),
('Liverpool to Manchester Line.*','リバプール〜マンチェスター線（最初の都市間鉄道）','#9a3a2a','1830年9月15日に開業した、時刻表にそって機関車だけで客を運ぶ、世界で最初の都市間の鉄道です。スティーブンソンの機関車「ロケット号」が、この線の機関車を選ぶ競技で優勝しました。'),
('Island Line','アイランド線（ワイト島）','#c04a2a','ワイト島のライドの桟橋からシャンクリンへ向かう短い線です。トンネルが低いので、ロンドン地下鉄で使われた電車を直して走らせています。'),
('Relief line Leicester–Meadow Lane','レスター〜メドウ・レーンの緩行線',None,None),('Dudding Hill Freight Link','ダディング・ヒル貨物連絡線（ロンドン）',None,'ロンドンの北西で、幹線どうしをつなぐ貨物列車の線です。'),('Southampton W10 gauge corridor','サウサンプトンの貨物の通り道',None,'サウサンプトン港の背の高いコンテナを載せた貨物列車が通れるように、広げた区間です。'),('Reading Main Line','ウォータールー〜レディング線','#5a6a9a','ロンドンのウォータールー駅から、ステインズ、アスコットを通ってレディングへ向かう線です。'),
('Merseyrail.*Northern.*|Northern Line','マージーレール（リバプール近郊） ノーザン線','#0a6ab0','リバプールの近郊の電車です。サウスポート、オームスカーク、ハンツ・クロスなどへ向かいます。'),('Merseyrail.*','マージーレール（リバプール近郊） ウィラル線','#0a9a5a','リバプールの地下を輪のように走り、マージー川の下をくぐって、対岸のウィラル半島へ向かう電車です。川の下のトンネルは1886年に開業しました。'),
('North London Line','ノース・ロンドン線（オーバーグラウンド マイルドメイ線）','#437ec1','ロンドンの北を東西に走る線です。2024年11月から、ロンドン・オーバーグラウンドの6つの線に名前が付き、この線は「マイルドメイ線」になりました。'),
('Gospel Oak to Barking Line','ゴスペル・オーク〜バーキング線（オーバーグラウンド サフラジェット線）','#5bb972','ロンドンの北東を走る線です。2024年11月から、女性の参政権の運動にちなんで「サフラジェット線」と呼ばれます。'),
('East London line','イースト・ロンドン線（オーバーグラウンド ウィンドラッシュ線）','#ef4d5e','テムズ川の下を、1843年にブルネル親子が完成させたテムズ・トンネルでくぐる線です。船の通る川の下をくぐった、世界で最初のトンネルです。いまはロンドン・オーバーグラウンドの「ウィンドラッシュ線」の一部です。'),
('West London Line',None,'#437ec1',None),
('Northern City Line','ノーザン・シティ線','#5a7a9a','ロンドンのムーアゲートからフィンズベリー・パークへ向かう地下の線です。1904年に、普通の大きさの電車が走れる地下鉄として開業しました。'),
('Thameslink Trunk Route','テムズリンク（ロンドンの都心を南北につらぬく線）','#c04a8a','ロンドンの都心を南北につらぬき、ベッドフォードやケンブリッジと、ブライトンなどを直通で結ぶ列車が走ります。1988年に始まりました。'),
tube('Bakerloo line','ベーカールー線','#b36305','1906年に開業しました。'),tube('Central line','セントラル線','#e32017','1900年に開業しました。都心を東西に走ります。'),tube('Circle line','サークル線','#d9a800','都心を輪のように走る線です。2009年から、輪の途中からハマースミスへ延びる形になりました。'),tube('District line','ディストリクト線','#00782a','1868年に開業しました。'),tube('Hammersmith & City line','ハマースミス&シティ線','#d87a92','1863年1月10日に開業した世界で最初の地下鉄、メトロポリタン鉄道の区間を通ります。'),tube('Jubilee line','ジュビリー線','#8a9299','エリザベス女王の即位25年にちなんだ名前で、1979年に開業しました。'),tube('Metropolitan line','メトロポリタン線','#9b0056','世界で最初の地下鉄、メトロポリタン鉄道の流れをくむ線です。都心のパディントン〜ファリンドンが1863年1月10日に、蒸気機関車で開業しました。'),tube('Northern line','ノーザン線','#222222','1890年に開業した、世界で最初の、深い所を走る電気の地下鉄（シティ・南ロンドン鉄道）をふくむ線です。2021年9月にバタシー・パワー・ステーションまで延びました。'),tube('Piccadilly line','ピカデリー線','#1c3f94','1906年に開業しました。ヒースロー空港へ行けます。'),tube('Victoria line','ヴィクトリア線','#0098d4','1968年に開業しました。はじめから自動運転で走っています。'),
('DLR.*|Docklands Light Railway','ドックランズ・ライト・レイルウェイ（DLR）','#00afad','ロンドンの東の、昔の港の地区を走る無人運転の電車です。1987年に開業しました。'),
('London Trams.*','ロンドン・トラム（クロイドン）','#5fb526','ロンドンの南のクロイドンとウィンブルドンのあたりを走る路面電車です。2000年に開業しました。'),
('Metrolink.*','マンチェスター・メトロリンク','#d9a020','マンチェスターの街と近郊を走る路面電車です。1992年に開業し、イギリスで最も大きな路面電車の網になりました。'),
('Yellow Line|Green Line|Metro|Tyne and Wear Metro','タイン・アンド・ウィア・メトロ（ニューカッスル）','#d9b000','ニューカッスル、サンダーランドのあたりを走る都市鉄道です。1980年に開業しました。'),
('West Midlands Metro.*|Midland Metro.*','ウェスト・ミッドランズ・メトロ（バーミンガム）','#2a5ab0','バーミンガムとウルヴァーハンプトンを結ぶ路面電車です。1999年に、廃止された鉄道の跡を使って開業しました。'),
('Supertram.*','シェフィールド・スーパートラム','#d07a1a','シェフィールドの路面電車です。1994年に開業しました。2018年からは、路面電車がそのまま鉄道の線路に入ってロザラムへ行く「トラム・トレイン」も走っています。'),
('NET Line.*|Nottingham Express Transit.*','ノッティンガム・エクスプレス・トランジット（路面電車）','#0a8a5a','ノッティンガムの路面電車です。2004年に開業し、2015年に南へ延びました。'),
('Blackpool Tramway.*','ブラックプールの路面電車','#a03a8a','海辺の行楽地ブラックプールを走ります。1885年に開業した、イギリスで最も古い電気の路面電車です。'),
('Seaton Tramway','シートン・トラム','#6a8a3a','廃止された鉄道の支線の跡を走る、小さな2階建ての路面電車です。'),
('Edinburgh Trams','エディンバラ・トラム','#8a1a3a','エディンバラ空港から街の中心を通って、ニューヘイヴンの港へ向かう路面電車です。2014年に開業し、2023年に港まで延びました。'),
('Subway (Outer|Inner) Circle|Glasgow Subway','グラスゴー地下鉄','#e06a1a','グラスゴーの街を輪のように走る、15駅の小さな地下鉄です。1896年に開業しました。ロンドン、ブダペストに続く、世界で3番目に古い地下鉄です。'),
('West Highland Line|Craigendoran Jn to Fort William|Crianlarich to Oban','ウェスト・ハイランド線','#4a6a3a','グラスゴーから、荒れ野のラノッホ・ムーアをこえてフォート・ウィリアム、マレイグ、オーバンへ向かう、景色のよい線です。1894年にフォート・ウィリアムまで、1901年にマレイグまで開業しました。コンクリートの大きな曲がったグレンフィナン高架橋は、ハリー・ポッターの映画で知られます。'),
('Far North Line.*','ファー・ノース線（インヴァネス〜サーソー・ウィック）','#3a5a7a','インヴァネスから、イギリスの最も北の駅のサーソーとウィックへ向かう線です。1874年に全線が開業しました。'),
('Kyle of Lochalsh Line','カイル・オブ・ロハルシュ線','#5a7a8a','ディングウォールから、スカイ島の対岸のカイル・オブ・ロハルシュへ向かう、景色のよい線です。1897年に全線が開業しました。'),
('Highland Main Line','ハイランド本線（パース〜インヴァネス）','#3a6a4a','パースから、ハイランドの山をこえてインヴァネスへ向かう線です。ドルモフター峠は標高452mで、イギリスの普通の鉄道で最も高い所です。'),
('Borders Railway','ボーダーズ鉄道（エディンバラ〜ツイードバンク）','#2a6a9a','1969年に廃止されたウェイヴァリー線の北側の約48kmを造り直して、2015年9月に開業した線です。'),
('Waverley Line|Waverley Route|Edinburgh to Carlisle Line','ウェイヴァリー線（エディンバラ〜カーライル）','#8a4a2a','エディンバラから、ボーダーズ地方のガラシールズやホーイックを通ってカーライルへ向かった幹線です。1862年に全線が開業し、作家ウォルター・スコットの小説の名前で呼ばれました。1969年1月に廃止され、北側だけが2015年に復活しました。',[WP('Waverley Route','Waverley_Route'),BE]),
('Levenmouth Railway','レーヴェンマス線','#3a7aa0','1969年に旅客列車がなくなった支線を直して、2024年6月に復活した線です。'),
('(Edinburgh|Dundee) (to|-) (Aberdeen|Dundee)( Branch)? Line|Dundee to Aberdeen Line','エディンバラ〜ダンディー〜アバディーン線','#2a5a8a','エディンバラから北へ向かう幹線です。1890年に開業した赤い鉄の大きなフォース橋（世界遺産）と、テイ橋を渡ります。最初のテイ橋は1879年12月28日の嵐で列車ごと落ち、いまの橋は1887年にできた2代目です。'),
('Stirling, Alloa and Kincardine Railway','スターリング〜アロア〜キンカーディン線',None,'2008年に復活した線です。'),
('Welsh Highland Railway','ウェルシュ・ハイランド鉄道','#8a2a2a','カーナーヴォンからスノードン山のふもとを通ってポースマドッグまで約40kmを走る、イギリスで最も長い保存鉄道です。線路の幅は約60cmです。1937年に止まりましたが、2011年に全線が復活しました。'),
('Ffestiniog Railway','フェスティニオグ鉄道','#8a5a1a','スレート（石の板）を山から港へ運ぶために1836年に開業した、線路の幅約60cmの鉄道です。いまは観光の蒸気機関車が走ります。'),
('Talyllyn(?: Railway)?','タリスリン鉄道','#6a4a2a','スレートを運ぶために1865年に開業しました。1951年に、ボランティアが引きついで走らせる、世界で最初の保存鉄道になりました。'),
('Snowdon Mountain Railway','スノードン登山鉄道','#3a5a3a','ウェールズで最も高いスノードン山（1,085m）の頂上の近くまで登る、イギリスでただ一つの歯車を使う登山鉄道です。1896年に開業しました。'),
('Vale of Rheidol Railway','ライドル渓谷鉄道','#7a5a2a','アベリストウィスから山の中のデヴィルズ・ブリッジへ向かう、線路の幅約60cmの保存鉄道です。1902年に開業しました。'),
('Cambrian Line','カンブリア線','#6a7a2a','シュルーズベリーから、ウェールズの中を通って海辺のアベリストウィスやプルヘリへ向かう線です。バーマスでは、木の橋で河口を渡ります。'),
('North Wales Coast Line','北ウェールズ海岸線','#2a6a8a','クルーやチェスターから、ウェールズの北の海辺を通ってホリーヘッドへ向かう線です。ホリーヘッドからはダブリン行きの船が出ます。'),
('South Wales Main Line|Gloucester to Newport Line','南ウェールズ本線','#a03a2a','ブリストルの近くから、1886年に開業したセヴァーン・トンネルで川をくぐり、カーディフ、スウォンジーへ向かう幹線です。'),
('Heart of Wales Line','ハート・オブ・ウェールズ線','#7a6a3a','スウォンジーとシュルーズベリーを、ウェールズの山の中を通って結ぶ、列車の少ない線です。'),
('Welsh Marches Line','ウェルシュ・マーチズ線','#5a5a8a','ニューポートから、ヘレフォード、シュルーズベリーを通る、ウェールズとの境に近い線です。'),
('North York(shire)? Moors Railway','ノース・ヨークシャー・ムーアズ鉄道（保存鉄道）','#8a3a3a','1965年に廃止された線を、1973年に蒸気機関車の走る保存鉄道としてよみがえらせたものです。'),
('Severn Valley Railway#a','セヴァーン渓谷鉄道（保存鉄道）','#3a6a2a','キダーミンスターとブリッジノースの間の約26kmを、蒸気機関車が走る保存鉄道です。1963年に旅客列車がなくなりましたが、1970年から少しずつよみがえりました。'),
('West Somerset Railway','西サマセット鉄道（保存鉄道）','#4a6a2a','トーントンの近くからマインヘッドまで約32kmを走る保存鉄道です。1971年に廃止され、1976年に復活しました。'),
('Bluebell Railway','ブルーベル鉄道（保存鉄道）','#3a4a9a','サセックスを走る保存鉄道です。1960年に、普通の幅の鉄道では世界で早いうちに、ボランティアの手で旅客列車を走らせ始めました。'),
('Romney, Hythe and Dymchurch Railway','ロムニー・ハイス&ディムチャーチ鉄道','#2a7a5a','ケントの海辺を約22km走る、線路の幅38cmの小さな鉄道です。1927年に開業しました。実物の3分の1の大きさの蒸気機関車が、時速40kmほどで走ります。'),
('Ravenglass and Eskdale Railway','レイヴングラス&エスクデール鉄道','#5a7a2a','湖水地方の西を走る、線路の幅38cmの小さな鉄道です。1875年に鉄鉱石を運ぶ線として開業しました。'),
('Old Dalby Test Track',None,'#7a7a8a','廃止された線を使った、新しい電車の試験線です。ロンドン地下鉄の電車なども走ります。'),
('Great Central Main Line|Great Central Railway( London Extension)?|Marylebone to Claydon.*','グレート・セントラル本線','#7a2a2a','シェフィールドやノッティンガムからロンドンのメリルボーン駅へ、1899年に開業した、イギリスで最後にできた昔の幹線です。1966年にエイルズベリー〜ラグビーとノッティンガム〜シェフィールドが、1969年に残りのラグビー〜ノッティンガムが廃止されました。一部はHS2の線路の場所になっています。ラフバラの近くでは、保存鉄道のグレート・セントラル鉄道が蒸気機関車を走らせています。',[BE,W('Railforums（グレート・セントラル本線の廃止）','https://railforums.co.uk/goto/post?id=5086860')]),
('Somerset (&|and) Dorset (Railway|Line)|Broadstone Junction to Templecombe.*|Evercreech and Burnham Branch','サマセット・アンド・ドーセット鉄道','#2a3a8a','バースからボーンマスまで、丘をこえて走った鉄道です。1874年に全線がつながりました。1966年3月に全線が廃止され、ファンのあいだで今も語りつがれています。一部で保存鉄道が走っています。',[WP('Somerset and Dorset Joint Railway','Somerset_and_Dorset_Joint_Railway'),W('BBC（廃止から60年・AOL転載）','https://www.aol.com/articles/final-journey-railway-remembered-60-061647564.html')]),
('Woodhead [Ll]ine','ウッドヘッド線','#4a4a7a','マンチェスターとシェフィールドを、ペナイン山脈をトンネルでくぐって結んだ幹線です。1950年代に電化されましたが、1970年1月に旅客列車が、1981年7月に貨物列車もなくなり、廃止されました。トンネルには、いま送電線が通っています。',[W('Rail誌（2017年3月）','https://www.pressreader.com/uk/rail-uk/20170329/282922385262206')]),
('Peterborough to Yarmouth Line|Bourne to Sutton Bridge Line|Peterborough, Wisbech and Sutton Bridge Branch Line.*|Saxby to Bourne Line|Runton to North Walsham Line','ミッドランド・アンド・グレート・ノーザン共同鉄道','#8a7a1a','イングランド中部とノーフォークの海辺を結んだ共同の鉄道です。1959年2月末に、ほとんどの区間が一度に廃止されました。一部は保存鉄道の北ノーフォーク鉄道になっています。'),
('North Cornwall Line','ノース・コーンウォール線','#3a7a7a','ホルウィルからローンセストン、ウェイドブリッジを通ってパドストウへ向かった線です。1899年に全線が開業し、1967年までに廃止されました。'),
('Barnstaple Branch','トーントン〜バーンスタプル線','#4a7a5a','トーントンとバーンスタプルを結んだ線です。1873年に全線が開業し、1966年に廃止されました。'),
('Hull (and|&) Barnsley( Railway)?','ハル・アンド・バーンズリー鉄道','#5a4a3a','炭鉱の石炭をハルの港へ運ぶために、1885年に開業した鉄道です。'),
('Cromford and High Peak (Line|Railway)','クロムフォード・アンド・ハイ・ピーク鉄道','#6a5a4a','ピーク地方の丘をこえて、2つの運河をつないだ古い鉄道です。1831年に全線が開業しました。急な坂は、据え付けの蒸気機関とロープで車両を引き上げました。1967年に廃止され、跡は「ハイ・ピーク・トレイル」という道になっています。'),
('Didcot, Newbury and Southampton Railway|Newbury and Winchester Line','ディドコット・ニューベリー・サウサンプトン鉄道','#6a3a6a','ディドコットからウィンチェスターへ南北に走った線です。1885年から開業し、1960年代に廃止されました。'),
('Lynton and Barnstaple Railway','リントン・アンド・バーンスタプル鉄道','#7a3a2a','デヴォンの北を走った、線路の幅約60cmの鉄道です。1898年に開業し、1935年に廃止されました。一部が保存鉄道として復活しています。'),
('Canterbury and Whitstable Line','カンタベリー・アンド・ホイットスタブル鉄道','#6a2a4a','1830年5月に開業した、蒸気機関車で客を運んだごく早い時期の鉄道です。1953年までに廃止されました。'),
('Brill Tramway','ブリル軌道','#9b0056','地方の貴族が領地の荷物を運ぶために1871年に造った軌道です。のちにロンドン地下鉄のメトロポリタン鉄道の一部になり、1935年に廃止されました。'),
('Tanfield Branch|Tanfield Railway','タンフィールド鉄道',None,'1725年に、木のレールの馬車軌道として造られた線の流れをくみます。今も残る鉄道では世界で最も古いといわれ、一部を保存鉄道が走っています。'),
('Barnt Green Evesham and Ashchurch Line',None,None,None),
('Great Northern Railway Main Line','ベルファスト〜ダブリン本線（北アイルランド側）','#2a5a9a','ベルファストからポータダウン、ニューリーを通って国境をこえ、ダブリンへ向かう幹線です。線路の幅は1,600mmで、イギリス本土の1,435mmとは違います。'),
('Londonderry Line|Derry [Ll]ine','ベルファスト〜デリー（ロンドンデリー）線','#3a7a4a','ベルファストから、コールレーンを通ってデリー（ロンドンデリー）へ向かう線です。コールレーンの先では、海辺を走ります。'),
('Larne Line','ラーン線','#8a5a3a','ベルファストから港町のラーンへ向かう線です。'),('Bangor Line','バンガー線','#8a3a5a','ベルファストから海辺のバンガーへ向かう線です。1865年に全線が開業しました。'),('Portrush Branch','ポートラッシュ支線','#3a8a8a','コールレーンから行楽地のポートラッシュへ向かう線です。'),
('Londonderry and Enniskillen Railway','ロンドンデリー・アンド・エニスキレン鉄道','#6a4a7a','デリーからオマーを通ってエニスキレンへ向かった線です。1850年代に開業し、1957〜1965年に廃止されました。'),
('Belfast and County Down Railway','ベルファスト・アンド・カウンティ・ダウン鉄道','#7a2a3a','ベルファストからダウンパトリックやニューカッスルへ向かった鉄道です。バンガー線を残して、1950年に廃止されました。')]
# アイルランド共和国だけの線
IT=W('アイルランド鉄道保存協会（鉄道の歴史）','https://steamtrainsireland.com/museum-tickets/learning/irish-railway-history');NG=WP('List of narrow-gauge railways in Ireland','List_of_narrow-gauge_railways_in_Ireland');IRT=W('Irish Times（2026年11月）','https://www.irishtimes.com/ireland/2026/11/14/western-railway-investment-can-transform-economy-and-housing-in-west-of-ireland/')
MI=[('IÉ Dublin [–-] Cork|(Up|Down|Relief) (Fast|Slow|Main).*|Osberstown.*|Dan Donovan Tunnel|Mallow Viaduct','ダブリン〜コーク本線','#1a6a3a','ダブリンのヒューストン駅から、リムリック・ジャンクション、マローを通ってコークへ向かう、アイルランドの中心になる幹線です。1849年にコークまで開業しました。線路の幅は1,600mmで、アイルランドならではの広い線路です。'),
('Great Northern Railway Main Line','ダブリン〜ベルファスト本線（アイルランド側）','#2a5a9a','ダブリンのコノリー駅から、ドロヘダ、ダンドークを通って北アイルランドのベルファストへ向かう幹線です。国境をこえる特急「エンタープライズ」が走ります。ドロヘダでは、1855年に完成したボイン高架橋を渡ります。'),
('Dublin-Mullingar|Sligo Line','ダブリン〜スライゴー線','#4a7a2a','ダブリンから、マリンガー、ロングフォードを通って、北西の港町スライゴーへ向かう線です。1862年に全線が開業しました。'),
('Dublin–Rosslare railway line|Bray Hd.*','ダブリン〜ロスレア線','#2a7a8a','ダブリンから、海辺のブレイ、ウェックスフォードを通って、船の港のロスレアへ向かう線です。ブレイの先では、海のがけにそって走ります。'),
('Mayo Line','メイヨー線（アスローン〜ウェストポート）','#6a6a2a','アスローンから、西の海辺のウェストポートへ向かう線です。'),('Ballina Branch','バリナ支線',None,None),
('Athlone Branch','ポーターリントン〜アスローン線',None,None),
('Waterford and Limerick Railway','リムリック・ジャンクション〜ウォーターフォード線','#7a5a2a','リムリックとウォーターフォードを結ぶ、列車の少ない線です。1854年に全線が開業しました。'),
('South Kerry Line','マロー〜トラリー線（ケリー線）','#5a7a4a','マローから、国立公園のある観光地キラーニーを通ってトラリーへ向かう線です。1859年に全線が開業しました。'),
('Western Railway Corridor','西部鉄道回廊（リムリック〜ゴールウェイ〜スライゴー）','#a0502b','アイルランドの西を南北に結ぶ線です。もとはリムリックからスライゴーまでの約240kmを、1859〜1895年に少しずつ造りました。1960〜70年代に列車がなくなりましたが、エニス〜アセンライは2010年3月に復活しました。',[WP('Western Railway Corridor','Western_Railway_Corridor'),W('RTÉ（2026年12月）','https://www.rte.ie/news/regional/2026/1201/1601366-athenry-claremorris-rail-line/'),IRT],'アセンライ〜テューアム〜クレアモリスの約50kmも復活させることになりました。本体の工事は2028年に始まり、2030年か2031年に列車を走らせる目標です。'),
('Foynes Branch','フォインズ支線（リムリック〜フォインズ港）','#8a4a2a','リムリックからシャノン川の港フォインズへ向かう線です。2001年ごろから列車がなくなっていましたが、貨物列車のために造り直しました。',[IRT],'試運転をしていて、2027年の初めに貨物の線として開業する見込みです。','construction'),
('Limerick - Ballybrophy railway line|Ballybrophy Line','リムリック〜バリブロフィ線',None,'ニーナ、ロスクレイを通る、列車の少ない線です。'),
('Cobh Line|IÉ Cork [–-] Cobh','コーク〜コーヴ線','#3a7a7a','コークから港町のコーヴへ向かう線です。昔のコーヴ（クイーンズタウン）は、1912年にタイタニック号が最後に寄った港です。'),
('Youghal Line','コーク〜ミドルトン〜ヨール線','#5a8a6a','1963年に定期の旅客列車がなくなった線です。グラウンソーン〜ミドルトンは2009年7月に復活し、その先のヨールまでは歩く道になりました。'),
('Dublin Area Rapid Transit.*','DART（ダブリン近郊電車）','#3a9a3a','ダブリン湾にそって、北のホウスやマラハイドから、都心を通って南のブレイ、グレイストーンズへ走る電車です。1984年7月に開業しました。ピアース〜ダン・レアリーは、1834年12月17日に開業したアイルランドで最初の鉄道（ダブリン・キングズタウン鉄道）の道すじです。',[WP('Dublin and Kingstown Railway','Dublin_and_Kingstown_Railway'),W('アイルランド国鉄 Rail2050','https://www.irishrail.ie/_kontent/d2e85689-fbf9-010a-a02e-587ed94b5032/9fefc785-3b4c-49ff-8752-a384973d0e71/Rail2050.pdf')],'メイヌースやキルデア、ドロヘダの方へ電車を広げる「DART+」の計画が進んでいます。'),
('Dublin & South East Railway \\(Harcourt St. Branch\\)','ハーコート・ストリート線（廃線）','#7a2a5a','ダブリンの街の南を走った線です。1854年7月に開業し、1958年12月31日に廃止されました。45年ほどたって、跡の一部をルアスのグリーン線が走るようになりました。',[WP('Harcourt Street railway line','Harcourt_Street_railway_line')]),
('Luas Green Line.*|Luas Cross City','ルアス グリーン線（ダブリンの路面電車）','#1a9a4a','2004年6月に開業した、ダブリンの新しい路面電車です。南側は、1958年に廃止されたハーコート・ストリート線の跡を走ります。2017年12月に、都心を通ってブルームブリッジまで延びました。',[WP('Harcourt Street railway line','Harcourt_Street_railway_line')]),
('Luas Red Line.*','ルアス レッド線（ダブリンの路面電車）','#d0302a','2004年9月に開業しました。都心のコノリー駅や港から、西のタラトへ向かいます。'),
('Luas Finglas','ルアス フィングラス延長線（計画）','#1a9a4a','グリーン線を、ブルームブリッジから北のフィングラスへ延ばす計画です。'),
('Metrolink','メトロリンク（ダブリンの地下鉄・計画）','#7a4ab0','ダブリンの都心から空港を通って北のソーズへ向かう、アイルランドで最初の地下鉄の計画です。'),
('Proposed Navan Rail Line.*|Future Dublin to Navan Rail Line','ナヴァン延長線（計画）','#8a8a4a','いまの終点のM3パークウェイから、ナヴァンまで線路を延ばす計画です。昔の線は1963年に廃止されました。',[WP('M3 Parkway railway station','M3_Parkway_railway_station'),W('IrishCycle（2026年11月）','https://irishcycle.com/2026/11/12/navan-railway-reopening-plan-goes-to-second-round-of-public-consultation/comment-page-1/')],'2030〜2035年の完成をめざし、2026年の秋に2回目の意見の募集をしました。'),
('Limerick Greenway|North Kerry Line','ノース・ケリー線（リムリック〜トラリー）','#8a5a2a','リムリックから、リストウェルを通ってトラリーへ向かった、長さ約113kmの線です。1880年12月に全線が開業し、1963年に旅客列車、1978年2月に貨物列車がなくなりました。跡は「リムリック・グリーンウェイ」などの、自転車と歩く人の道になっています。',[WP('Limerick–Tralee railway line','Limerick%E2%80%93Tralee_railway_line')]),
('Lartigue Monorail','ラルティーグ・モノレール（リストウェル〜バリバニオン）','#b04a1a','三角の台の上の1本のレールに、車両をまたがせて走らせた、とても変わった蒸気機関車のモノレールです。1888年に開業し、リストウェルからバリバニオンまで約14kmを走りましたが、1924年に廃止されました。いまはリストウェルで、短い区間を復元したものが走っています。',[IT,NG]),
('West Clare Railway.*','ウェスト・クレア鉄道','#4a6a2a','エニスから大西洋の海辺のキルラッシュ、キルキーへ向かった、線路の幅914mmの鉄道です。1887年に開業し、1961年1月に廃止されました。アイルランドで最後まで残った、公共の狭い線路の鉄道でした。遅れることを歌にされたことでも知られます。',[IT,NG]),
('Tralee (and|&|to) Dingle Light (Railway|Eailway)|Tralee and Blennerville.*','トラリー・アンド・ディングル軽便鉄道','#7a3a2a','トラリーから、山をこえて西の端の港町ディングルへ向かった、約51kmの狭い線路の鉄道です。1891年に開業し、1953年に廃止されました。',[NG]),
('Schull and Skibbereen Railway','スカル・アンド・スキバリーン鉄道','#5a4a7a','南西の海辺を走った、約25kmの狭い線路の鉄道です。1886年に開業し、1947年に廃止されました。',[NG]),
('Cavan & Leitrim Railway','キャヴァン・アンド・リートリム鉄道','#6a7a3a','ドロモッドから、アリグナの炭鉱の方へ走った狭い線路の鉄道です。1887年に開業し、1959年に廃止されました。ドロモッドの駅で、短い保存鉄道が動いています。',[NG]),
('Letterkenny and Burtonport Extension Railway|Owencarrow Viaduct','レターケニー〜バートンポート線','#2a6a7a','ドニゴールの山と荒れ地を通って、西の端の漁港バートンポートへ向かった狭い線路の鉄道です。1903年に開業し、1940年代に廃止されました。1925年1月には、オーウェンカロウ高架橋で列車が強い風に吹き落とされる事故がありました。',[NG]),
('Londonderry and Lough Swilly Railway','ロンドンデリー・アンド・ロッホ・スウィリー鉄道','#3a5a8a','デリーから、バンクラナやレターケニーへ走った鉄道です。1953年に廃止されたあとも、会社は2014年までバスを走らせていました。'),
('Donegal .*|Finn Valley Railway|Strabane and Letterkenny Railway','ドニゴール鉄道（狭い線路の鉄道）','#a03a3a','ドニゴール県の街や港を結んだ、線路の幅914mmの鉄道の網です。早くからディーゼルカーを使ったことで知られます。1959年の終わりに、最後の区間が廃止されました。',[NG]),
('Westport Achill Railway','アキル支線（ウェストポート〜アキル）','#4a5a8a','ウェストポートからアキル島の手前まで、大西洋の海辺を走った線です。1895年に全線が開業し、1937年に廃止されました。跡は「グレート・ウェスタン・グリーンウェイ」という人気の道になっています。'),
('South Wexford Line|Barrow (Bridge|Viaduct)|Fishguard & Rosslare Railway','南ウェックスフォード線（ロスレア〜ウォーターフォード）','#7a4a3a','船の港のロスレアとウォーターフォードを結ぶために、1906年に開業した線です。長さ約650mのバロー橋を渡ります。2010年9月に旅客列車がなくなりました。',[W('アイルランド国鉄 Rail2050','https://www.irishrail.ie/_kontent/d2e85689-fbf9-010a-a02e-587ed94b5032/9fefc785-3b4c-49ff-8752-a384973d0e71/Rail2050.pdf')],'復活させる案があります。'),
('Farranfore–Valentia Harbour line','ヴァレンティア・ハーバー線','#3a7a5a','ケリー県の山と海の間を走り、ヨーロッパで最も西の駅といわれたヴァレンティア・ハーバーへ向かった線です。1893年に開業し、1960年に廃止されました。海の上のグリーシュ高架橋が残っています。'),
('Cork, Bandon, and South Coast Railway|Bantry (Branch|Hill.*|Pier Branch)|CB & SCR.*|Clonakilty Branch|Baltimore Extension.*|Timoleague.*|Gogginshill Tunnel|Halfway Viaduct','コーク・バンドン・アンド・サウス・コースト鉄道','#8a7a2a','コークから西へ、バンドン、バントリー、スキバリーンなどへ延びていた、約150kmの鉄道です。1961年3月に全線が廃止されました。',[WP('History of rail transport in Ireland','History_of_rail_transport_in_Ireland')]),
('Waterford Greenway|Waterford–Mallow railway line|Waterford - Mallow|Waterford (and|&) Suir Valley Railway','ウォーターフォード〜マロー線','#4a8a4a','ウォーターフォードから、ダンガーヴァン、ファーモイを通ってマローへ向かった線です。1967年に廃止されました。東側の約46kmは「ウォーターフォード・グリーンウェイ」という道になり、一部を狭い線路の保存鉄道が走ります。'),
('L&NWR - Dundalk, Newry and Greenore Branch','ダンドーク〜ニューリー〜グリーノア線','#5a6a8a','港のグリーノアへ、イギリスの鉄道会社が造った線です。イギリスのホリーヘッドへ船が出ていました。1951年に廃止されました。'),('Old Arigna.*|Arigna Valley.*','アリグナ炭鉱の線',None,None),('Tinahely old rail.*','ティナヒリーの線の跡の道',None,None),('Dublin and Kingstown.*','DART（ダブリン近郊電車）',None,None),
('Bo?rd na M[óo]na.*','ボード・ナ・モナの泥炭の鉄道','#7a5a2a','アイルランドの真ん中に広がる湿原で、燃料の泥炭を発電所などへ運んだ、線路の幅914mmの小さな鉄道です。'),
('Guinness Brewery.*','ギネスビール工場の鉄道（ダブリン）','#3a2a1a','ダブリンのギネスのビール工場の中を走った、線路の幅56cmの小さな鉄道です。'),
('Midland Great Western Railway Main Line','ミッドランド・グレート・ウェスタン鉄道 本線（マリンガー〜アスローン）','#5a5a8a','ダブリンとゴールウェイを結んだ昔の幹線です。マリンガー〜アスローンは1987年に旅客列車がなくなり、いまは自転車の道が通っています。')]
PAL='#4a6a8a #6a7a3a #8a5a3a #5a5a8a #3a7a6a #8a4a5a #7a6a2a #4a7a8a #7a4a7a #5a7a4a #9a6a3a #3a5a6a'.split()
NM=dict(eng='イングランド',sct='スコットランド',wls='ウェールズ',nir='北アイルランド',irl='アイルランド')
def make(r):
    A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};n0=n1=0
    names={}
    for l in A:
        if '登録がない' in l['name']: continue
        names.setdefault(l.get('native') or l['name'],[]).append(l)
    for k,ls in names.items():
        nm=ls[0]['name'] if ls[0].get('route') or not re.match('NEM|MGE',k) else k;st={l['status'] for l in ls};al='active' in st;len_=sum(km(p['coords']) for l in ls for p in l['paths']);v=None;key=nm if ls[0].get('route') else k
        for m in(MI if r=='irl' else M):
            p=m[0]
            if p.endswith('#a'):
                if not al: continue
                p=p[:-2]
            if p.endswith('#x'): continue
            if re.fullmatch(p,nm) or re.fullmatch(p,k):
                v={}
                if m[1]: v['name']=m[1]
                if m[2]: v['color']=m[2]
                if m[3]: v['text']=m[3]
                if len(m)>4 and m[4]: v['src']=m[4]
                if len(m)>5 and m[5]: v['future']=m[5]
                if len(m)>6: v['status']=m[6]
                break
        v=v or {};v.setdefault('name',line(nm))
        if 'color' not in v: v['color']=PAL[int(hashlib.md5(v['name'].encode()).hexdigest(),16)%len(PAL)]
        # 短い線はまとめる
        if 'text' not in v and len_<2.5:
            d=st=={'abolished'};c=st<= {'construction','planned'}
            if re.search('Sidings?|Siding|Depot|Yard|Works|Power Station|Colliery|Quarry|Dock|Mine|Factory|Terminal|Freight|Goods|Colliery|Collieries|Pit|Wharf',nm) or st=={'freight'}: v=dict(name=f'工場・炭鉱・港の短い線（{NM[r]}）',color='#7a6a6a',text='工場や炭鉱、採石場、港などへ入る短い線をまとめたものです。')
            elif c: v=dict(name=f'そのほかの建設中・計画中の線（{NM[r]}）',color='#8a8a9a',text='建設中や計画中の短い線をまとめたものです。')
            elif re.search('Curve|Chord|Spur|Loop|Link|Junction|Jn|Flyover|Viaduct|Tunnel|Bridge|Platform|^UB[ACW]|Underbridge|Up |Down |Relief|Slow|Fast|Line \\d',nm): v=dict(name=f'短絡線・駅の中の線（{NM[r]}）',color='#8a96a0',text='幹線どうしをつなぐ短い線や、駅の中の線、橋やトンネルの名前で登録された線をまとめたものです。')
            elif re.search('Miniature|Museum|Zoo|Park|Garden|Heritage|Pier|Cliff|Lift|Funicular|Tramway',nm) and al: v=dict(name=f'観光用の小さな鉄道（{NM[r]}）',color='#8a7ab0',text='公園や海辺、博物館などの小さな鉄道や、がけのケーブルカーをまとめたものです。')
            else: v=dict(name=f'短い廃線（{NM[r]}）' if d else f'そのほかの短い線（{NM[r]}）',color='#8a7a5a' if d else '#8a96a0',text='短い廃線をまとめたものです。' if d else '短い線をまとめたものです。')
        if 'text' not in v:
            j=v['name'];nk=len(re.findall('[A-Za-z]{3}',j))
            if st=={'abolished'} and r=='irl': v['text']='廃線になった線です。廃止の時期は調べていません。アイルランドでは、1930年代と、1950〜60年代に多くの線が廃止されました。'
            elif st=={'abolished'}: v['text']='廃線になった線です。廃止の時期は調べていません。イギリスでは、1960年代の「ビーチング・カット」と、その前後の時期に、多くの線が廃止されました。';v['src']=[BE]
            elif st=={'freight'}: v['text']='貨物列車のための線です。'
        if not re.search('[（(].*[A-Za-z]{3}',v['name']) and nm not in v['name'] and not v['name'].startswith(('工場・','短','そのほか','観光用')): v['nickname']=nm
        L[key]=v
        L.setdefault(k,v)
    for l in A:
        for b in l['branches']:
            for s in b['stations']:
                k=s.get('native') or s['name'];base=re.sub(r'\s*\(.*\)$|\s+(railway )?[Ss]tation$','',k);j=kana(base);n0+=1;n1+=bool(j);S[k]=dict(name=j or base)
    if r=='irl': L['名前の登録がない狭軌の鉄道（アイルランド）']=dict(name='ボード・ナ・モナの泥炭の鉄道',color='#7a5a2a',text='アイルランドの真ん中に広がる湿原で、燃料の泥炭（ピート）を発電所や工場へ運ぶ、線路の幅914mmの小さな鉄道です。発電所が泥炭を使わなくなり、2020年代の初めに大きな採掘が終わって、少しずつ外されています。地図では、データに残っている線路を描いています。')
    json.dump(dict(script='en',native='英語の表記',clipShrink=0,lines=L,stations=S,drop=[]),open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
    print(r,len(L),'駅のカタカナ',f'{n1}/{n0}')
if __name__=='__main__':
    for r in sys.argv[1:] or NM: make(r)
