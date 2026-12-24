"""英語の地名をカタカナにする（ニューヨーク・サンフランシスコ・ニュージーランド・シドニー）。
順番：下の表 → uk_kana の表 → マオリ語・スペイン語らしいつづりはローマ字読み → e2k（pip install e2k）の自動変換"""
import re
from uk_kana import D as UK
X=dict(x.split('=') for x in '''Street=ストリート|St=ストリート|St.=セント|Avenue=アベニュー|Ave=アベニュー|Av=アベニュー|Road=ロード|Rd=ロード|Boulevard=ブールバード|Blvd=ブールバード|Parkway=パークウェイ|Pkwy=パークウェイ|Square=スクエア|Sq=スクエア|Place=プレイス|Lane=レーン|Drive=ドライブ|Court=コート|Center=センター|Centre=センター|Central=セントラル|Park=パーク|Beach=ビーチ|Island=アイランド|Islands=アイランズ|Bay=ベイ|Point=ポイント|Hill=ヒル|Hills=ヒルズ|Heights=ハイツ|Junction=ジャンクション|Junct=ジャンクション|Jct=ジャンクション|Bridge=ブリッジ|Bridges=ブリッジズ|River=リバー|Creek=クリーク|Valley=バレー|Falls=フォールズ|Lake=レイク|Springs=スプリングス|Terminal=ターミナル|Station=|Hall=ホール|City=シティ|Town=タウン|Village=ビレッジ|New=ニュー|North=ノース|South=サウス|East=イースト|West=ウェスト|Northern=ノーザン|Southern=サザン|Eastern=イースタン|Western=ウェスタン|Upper=アッパー|Lower=ロウアー|Old=オールド|Grand=グランド|Main=メイン|Fort=フォート|Ft=フォート|Mount=マウント|Mt=マウント|Mt.=マウント|Port=ポート|University=大学|College=カレッジ|School=スクール|Hospital=病院|Airport=空港|Museum=博物館|Zoo=動物園|Stadium=スタジアム|Market=マーケット|Yard=ヤード|Yards=ヤーズ|Line=線|Branch=支線|Subdivision=支線区|Division=地区線|Railroad=鉄道|Railway=鉄道|RR=鉄道|Rwy=鉄道|Trolley=電車|Tramway=軌道|Tram=路面電車|Secondary=二次線|Industrial=工業|Track=線路|Lead=引込線|Trail=トレイル（線路跡の道）|Mainline=本線|Loop=ループ|Spur=支線|Siding=側線|Extension=延長|and=・|&=・|of=・|the=|at=|/=・
|York=ヨーク|Jamaica=ジャマイカ|Coney=コニー|Stillwell=スティルウェル|Manhattan=マンハッタン|Brooklyn=ブルックリン|Queens=クイーンズ|Bronx=ブロンクス|Staten=スタテン|Harlem=ハーレム|Flushing=フラッシング|Astoria=アストリア|Ditmars=ディトマース|Canarsie=カナーシー|Rockaway=ロッカウェイ|Rockaways=ロッカウェイ|Far=ファー|Broadway=ブロードウェイ|Times=タイムズ|Herald=ヘラルド|Union=ユニオン|Columbus=コロンバス|Circle=サークル|Lexington=レキシントン|Madison=マディソン|Pelham=ペラム|Woodlawn=ウッドローン|Wakefield=ウェイクフィールド|Flatbush=フラットブッシュ|Bushwick=ブッシュウィック|Myrtle=マートル|Wyckoff=ワイコフ|Bedford=ベッドフォード|Nostrand=ノストランド|Schermerhorn=スカーマホーン|Hoyt=ホイト|Lefferts=レファーツ|Euclid=ユークリッド|Atlantic=アトランティック|Barclays=バークレイズ|Barclay=バークレイ|Canal=キャナル|Chambers=チェンバーズ|Fulton=フルトン|Wall=ウォール|Bowling=ボウリング|Green=グリーン|Whitehall=ホワイトホール|Houston=ハウストン|Delancey=デランシー|Essex=エセックス|Bleecker=ブリーカー|Spring=スプリング|Prince=プリンス|Bowery=バワリー|Astor=アスター|Hudson=ハドソン|Penn=ペン|Pennsylvania=ペンシルベニア|Long=ロング|Huntington=ハンティントン|Ronkonkoma=ロンコンコマ|Montauk=モントーク|Babylon=バビロン|Hempstead=ヘンプステッド|Mineola=ミネオラ|Hicksville=ヒックスビル|Syosset=サイオセット|Massapequa=マサピーカ|Patchogue=パチョーグ|Speonk=スピオンク|Yaphank=ヤップハンク|Ozone=オゾン|Croton=クロトン|Harmon=ハーモン|Poughkeepsie=ポキプシー|Peekskill=ピークスキル|Tarrytown=タリータウン|Yonkers=ヨンカーズ|Ossining=オシニング|Scarsdale=スカースデール|Tuckahoe=タッカホー|Wassaic=ワセイク|Chappaqua=チャパクア|Katonah=カトナ|Mamaroneck=ママロネック|Larchmont=ラーチモント|Rochelle=ロシェル|Rye=ライ|Albany=オールバニ|Schenectady=スケネクタディ|Syracuse=シラキュース|Rochester=ロチェスター|Buffalo=バッファロー|Niagara=ナイアガラ|Utica=ユーティカ|Saratoga=サラトガ|Rensselaer=レンセリア|Binghamton=ビンガムトン|Elmira=エルマイラ|Ithaca=イサカ|Auburn=オーバーン|Oswego=オスウィーゴ|Ogdensburg=オグデンズバーグ|Plattsburgh=プラッツバーグ|Adirondack=アディロンダック|Catskill=キャッツキル|Delaware=デラウェア|Lackawanna=ラッカワナ|Lehigh=リーハイ|Erie=エリー|Ontario=オンタリオ|Rutland=ラトランド|Montreal=モントリオール|Boston=ボストン|Tottenville=トッテンビル|George=ジョージ|Hoboken=ホーボーケン|Newark=ニューアーク|Journal=ジャーナル|Christopher=クリストファー|Exchange=エクスチェンジ|Grove=グローブ|WTC=WTC|Cortlandt=コートラント|Yankee=ヤンキー|Mets=メッツ|Willets=ウィレッツ|Woodside=ウッドサイド|Steinway=スタインウェイ|Sutphin=サットフィン|Kew=キュー|Gardens=ガーデンズ|Garden=ガーデン|Forest=フォレスト|Bergen=バーゲン|Carroll=キャロル|Gowanus=ゴワナス|Clinton=クリントン|Washington=ワシントン|Lafayette=ラファイエット|Franklin=フランクリン|Crown=クラウン|Church=チャーチ|Newkirk=ニューカーク|Sheepshead=シープスヘッド|Brighton=ブライトン|Neptune=ネプチューン|Aquarium=水族館|Greenpoint=グリーンポイント|Nassau=ナッソー|Metropolitan=メトロポリタン|Marcy=マーシー|Hewes=ヒューズ|Lorimer=ロリマー|Kosciuszko=コシチュシコ|Chauncey=チョーンシー|Halsey=ハルシー|Gates=ゲイツ|Van=バン|Siclen=シクレン|Alabama=アラバマ|Cleveland=クリーブランド|Norwood=ノーウッド|Crescent=クレセント|Cypress=サイプレス|Woodhaven=ウッドヘイブン|Fordham=フォーダム|Kingsbridge=キングスブリッジ|Mosholu=モショル|Burnside=バーンサイド|Dyckman=ダイクマン|Inwood=インウッド|Cathedral=カテドラル|Riverside=リバーサイド|Tremont=トレモント|Gun=ガン|Allerton=アラートン|Baychester=ベイチェスター|Dyre=ダイア|Nereid=ニーリード|Westchester=ウェストチェスター|Parkchester=パークチェスター|Castle=キャッスル|Zerega=ゼレガ|Buhre=ビューア|Middletown=ミドルタウン|Whitlock=ウィットロック|Elder=エルダー|Morrison=モリソン|Longwood=ロングウッド|Hunts=ハンツ|Cypress=サイプレス|Simpson=シンプソン|Freeman=フリーマン|Intervale=インターベール|Prospect=プロスペクト|Jackson=ジャクソン|Third=サード|Second=セカンド|Mott=モット
|San=サン|Francisco=フランシスコ|José=ノゼ|Jose=ノゼ|Santa=サンタ|Rosa=ローザ|Cruz=クルーズ|Clara=クララ|Oakland=オークランド|Berkeley=バークレー|Richmond=リッチモンド|Fremont=フリーモント|Millbrae=ミルブレー|Embarcadero=エンバーカデロ|Montgomery=モンゴメリー|Powell=パウエル|Civic=シビック|Mission=ミッション|Balboa=バルボア|Daly=デイリー|Colma=コルマ|Bruno=ブルーノ|Caltrain=カルトレイン|Berryessa=ベリエッサ|Milpitas=ミルピタス|Dublin=ダブリン|Pleasanton=プレザントン|Antioch=アンティオック|Pittsburg=ピッツバーグ|Concord=コンコード|Walnut=ウォルナット|Orinda=オリンダ|Rockridge=ロックリッジ|MacArthur=マッカーサー|Fruitvale=フルートベール|Coliseum=コロシアム|Leandro=レアンドロ|Hayward=ヘイワード|Palo=パロ|Alto=アルト|Mountain=マウンテン|View=ビュー|Sunnyvale=サニーベール|Cupertino=クパチーノ|Gilroy=ギルロイ|Mateo=マテオ|Redwood=レッドウッド|Menlo=メンロ|Burlingame=バーリンゲーム|Belmont=ベルモント|Hillsdale=ヒルズデール|Sacramento=サクラメント|Stockton=ストックトン|Napa=ナパ|Martinez=マルティネス|Fairfield=フェアフィールド|Suisun=スイスン|Vallejo=バレーホ|Petaluma=ペタルマ|Rafael=ラファエル|Larkspur=ラークスパー|Novato=ノバト|Wharf=ワーフ|Fisherman's=フィッシャーマンズ|Castro=カストロ|Judah=ジュダ|Taraval=タラバル|Noe=ノエ|Geary=ギアリー|Haight=ヘイト|Tenderloin=テンダーロイン|Chinatown=チャイナタウン|Moscone=モスコーニ|Alameda=アラメダ|Almaden=アルマデン|Alum=アラム|Diridon=ディリドン|Winchester=ウィンチェスター|Chynoweth=チャイノウェス|Contra=コントラ|Costa=コスタ|Del=デル|Norte=ノルテ|Pajaro=パハロ|Los=ロス|Gatos=ガトス|Altos=アルトス|Bayshore=ベイショア|Sunol=スノール|Niles=ナイルズ|Livermore=リバモア|Tracy=トレーシー|Lathrop=レイスロップ|Manteca=マンテカ|Lodi=ローダイ|Modesto=モデスト|Muni=ミュニ|Metro=メトロ
|Auckland=オークランド|Wellington=ウェリントン|Christchurch=クライストチャーチ|Dunedin=ダニーデン|Hamilton=ハミルトン|Tauranga=タウランガ|Palmerston=パーマストン|Napier=ネーピア|Hastings=ヘイスティングス|Gisborne=ギズボーン|Whangārei=ファンガレイ|Whangarei=ファンガレイ|Invercargill=インバーカーギル|Bluff=ブラフ|Picton=ピクトン|Blenheim=ブレナム|Kaikōura=カイコウラ|Kaikoura=カイコウラ|Greymouth=グレイマウス|Westport=ウェストポート|Hokitika=ホキティカ|Timaru=ティマル|Oamaru=オアマル|Ashburton=アッシュバートン|Gore=ゴア|Levin=レビン|Masterton=マスタートン|Upper=アッパー|Hutt=ハット|Porirua=ポリルア|Johnsonville=ジョンソンビル|Rotorua=ロトルア|Taupo=タウポ|Taihape=タイハペ|Ohakune=オハクネ|Marton=マートン|Feilding=フィールディング|Stratford=ストラトフォード|Plymouth=プリマス|Thames=テムズ|Rolleston=ロールストン|Lyttelton=リトルトン|Newmarket=ニューマーケット|Britomart=ブリトマート|Penrose=ペンローズ|Swanson=スワンソン|Henderson=ヘンダーソン|Papakura=パパクラ|Pukekohe=プケコヘ|Arthur's=アーサーズ|Pass=パス|Otira=オティラ|Springfield=スプリングフィールド|Middlemarch=ミドルマーチ|Taieri=タイエリ|Kingston=キングストン|Featherston=フェザーストン|Carterton=カータートン|Kinleith=キンリース
|Sydney=シドニー|Parramatta=パラマタ|Strathfield=ストラスフィールド|Redfern=レッドファーン|Burwood=バーウッド|Ashfield=アッシュフィールド|Newtown=ニュータウン|Circular=サーキュラー|Quay=キー|Wynyard=ウィンヤード|Martin=マーティン|Bondi=ボンダイ|Edgecliff=エッジクリフ|Kings=キングス|Cross=クロス|Chatswood=チャッツウッド|Hornsby=ホーンズビー|Epping=エッピング|Macquarie=マッコーリー|Castle=キャッスル|Rouse=ラウズ|Tallawong=タラワン|Bankstown=バンクスタウン|Sydenham=シデナム|Hurstville=ハーストビル|Sutherland=サザランド|Cronulla=クロヌラ|Wollongong=ウロンゴン|Kembla=ケンブラ|Penrith=ペンリス|Blacktown=ブラックタウン|Katoomba=カトゥーンバ|Lithgow=リスゴー|Campbelltown=キャンベルタウン|Macarthur=マッカーサー|Liverpool=リバプール|Cabramatta=カブラマッタ|Lidcombe=リッドカム|Auburn=オーバーン|Olympic=オリンピック|Central=セントラル|Newcastle=ニューカッスル|Gosford=ゴスフォード|Wyong=ワイオン|Maitland=メイトランド|Mascot=マスコット|Wolli=ウォーリー|Randwick=ランドウィック|Kingsford=キングスフォード|Dulwich=ダルウィッチ|Lilyfield=リリーフィールド|Lithgow=リスゴー|Glenfield=グレンフィールド|Leppington=レッピントン|Merrylands=メリーランズ|Granville=グランビル|Clyde=クライド|Kiama=カイアマ|Nowra=ナウラ|Bomaderry=ボマデリー|Moss=モス|Vale=ベール|Mittagong=ミッタゴン|Bowral=バウラル|Woy=ウォイ'''.replace('\n','').split('|'))
import os
_f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/en-places.txt';PL2={};PL1={}
def places():   # 北アメリカ・オーストラリアの地名の表を使う（make_am_overrides.py から呼ぶ）
    for l in open(_f):
        if l[0]!='#':
            for x in l.strip().split('|'):
                a,b=x.split('=',1);(PL2 if ' ' in a or '-' in a else PL1)[a]=b
    global PR;PR=re.compile(r'(?<![A-Za-z])('+'|'.join(map(re.escape,sorted(PL2,key=len,reverse=True)))+')(?![A-Za-z])');X.update(PL1)
PR=None
_e=None;NS=set('Street|Avenue|Ave|St|Boulevard|Road'.split('|'))
def mao(w):
    """マオリ語などのローマ字読み"""
    s=w.lower()
    for a,b in(('ā','aー'),('ē','eー'),('ī','iー'),('ō','oー'),('ū','uー')): s=s.replace(a,b)
    T={'':'ア イ ウ エ オ','k':'カ キ ク ケ コ','m':'マ ミ ム メ モ','n':'ナ ニ ヌ ネ ノ','p':'パ ピ プ ペ ポ','r':'ラ リ ル レ ロ','t':'タ ティ トゥ テ ト','w':'ワ ウィ ウ ウェ ウォ','h':'ハ ヒ フ ヘ ホ','wh':'ファ フィ フ フェ フォ','ng':'ンガ ンギ ング ンゲ ンゴ'};o='';i=0
    while i<len(s):
        m=re.match('(wh|ng|[kmnprtwh]|)([aeiou])(ー?)',s[i:])
        if not m: return None
        o+=T[m[1]].split()['aiueo'.index(m[2])]+m[3];i+=m.end()
    return o
def word(w,maori=False):
    global _e
    k=w.strip("’'\"().,")
    if k in X: return X[k]
    if maori and (z:=mao(k)): return z
    if k in UK: return UK[k]
    if k.capitalize() in X and k.isupper() and len(k)>3: return X[k.capitalize()]
    if re.fullmatch(r'\d+(st|nd|rd|th)',k): return k
    if re.fullmatch(r"[A-Z\d.&#]+",k) or re.fullmatch(r'\d.*',k): return k
    if k.endswith("'s") or k.endswith('’s'): return (word(k[:-2]) or '')+'ズ'
    if _e is None:
        from e2k import C2K
        _e=C2K()
    try: return _e(re.sub('[^a-z]','',k.lower().translate(str.maketrans('āēīōūéñ','aeiouen')))) or None
    except Exception: return None
def name(k,maori=False):
    q=re.sub(r'\s*\(.*?\)\s*',' ',k).strip();q=re.sub(r'\s+(Railway |Train |Subway |Metro |Light Rail )?(Station|station)$','',q)
    q=re.sub(r'\b(West|East|W|E|North|South)\.? (\d+)(st|nd|rd|th) (Street|St)\b\.?',lambda m:{'W':'西','West':'西','E':'東','East':'東','North':'北','South':'南'}[m[1]]+m[2]+'丁目',q)
    q=re.sub(r'\b(\d+)(st|nd|rd|th) (Street|St)\b\.?',r'\1丁目',q);q=re.sub(r'\b(\d+)(st|nd|rd|th) (Avenue|Ave|Av)\b\.?',r'\1番街',q)
    for i,n in enumerate('First Second Third Fourth Fifth Sixth Seventh Eighth'.split(),1): q=re.sub(rf'\b{n} (Avenue|Ave)\b',f'{i}番街',q);q=re.sub(rf'\b{n} (Street|St)\b',f'{i}丁目',q)
    if PR: q=PR.sub(lambda m:' '+PL2[m[1]]+' ',q).strip()
    q=re.sub(r'\bSt\.? (?=[A-Z])','セント ',q)
    if q in X: return X[q] or None
    o=[]
    for part in re.split(r'\s*[–/—]\s*|\s+-\s+',q):
        r=[]
        for w in re.split(r'[\s\-]+',part):
            if not w: continue
            x=w if re.search('[ぁ-んァ-ヶ一-龠]',w) else word(w,maori)
            if x is None: return None
            if x: r.append(x)
        s='・'.join(r);s=re.sub('・(島|線|支線|大学|病院|空港|博物館|動物園|鉄道|本線|側線|支線区|地区線|電車|軌道)(?=・|$)',r'\1',s).strip('・');s=re.sub('・+','・',s)
        s and o.append(s)
    return '〜'.join(o) if o else None
if __name__=='__main__': print([name(x) for x in ['Coney Island–Stillwell Avenue','161st Street–Yankee Stadium','West 4th Street–Washington Square','Van Cortlandt Park–242nd Street','Rochester Subdivision','D&H Mainline','Pennsylvania and Sodus Bay','St. George','Powell & Market','Jamaica Center–Parsons/Archer','Ulster and Delaware Railroad']],[name(x,True) for x in 'Paraparaumu|Te Awamutu|Ngaruawahia|Whangārei|Papatoetoe'.split('|')])
