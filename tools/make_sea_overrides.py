"""ベトナム（vn）とフィリピン（ph）の src/overrides/<地域>.json を作る。地名のカタカナは、つづりの規則から作る"""
import json,os,re,sys,unicodedata,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from uk_kana import D
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
W=lambda t,u:[t,u]
km=lambda c:sum(math.hypot((p[0]-q[0])*math.cos(math.radians(p[1])),p[1]-q[1])*111.32 for p,q in zip(c,c[1:]))
ROW=dict(zip('b ch d đ g h k l m n ng nh ph r s t v p w y f j z'.split(),[x.split(',') for x in 'バ,ビ,ブ,ベ,ボ|チャ,チ,チュ,チェ,チョ|ザ,ジ,ズ,ゼ,ゾ|ダ,ディ,ドゥ,デ,ド|ガ,ギ,グ,ゲ,ゴ|ハ,ヒ,フ,ヘ,ホ|カ,キ,ク,ケ,コ|ラ,リ,ル,レ,ロ|マ,ミ,ム,メ,モ|ナ,ニ,ヌ,ネ,ノ|ガ,ギ,グ,ゲ,ゴ|ニャ,ニ,ニュ,ニェ,ニョ|ファ,フィ,フー,フェ,フォ|ラ,リ,ル,レ,ロ|サ,シ,ス,セ,ソ|タ,ティ,トゥ,テ,ト|ヴァ,ヴィ,ヴ,ヴェ,ヴォ|パ,ピ,プ,ペ,ポ|ワ,ウィ,ウ,ウェ,ウォ|ヤ,イ,ユ,イェ,ヨ|ファ,フィ,フ,フェ,フォ|ハ,ヒ,フ,ヘ,ホ|ザ,ジ,ズ,ゼ,ゾ'.split('|')]))
ROW['']=['ア','イ','ウ','エ','オ'];ROW['c']=ROW['k'];V='aiueo'
def strip(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn')
ON={'ngh':'ng','ng':'ng','nh':'nh','gh':'g','gi':'d','kh':'k','ph':'ph','th':'t','tr':'ch','ch':'ch','đ':'đ','d':'d','x':'s','q':'k','c':'k'}
VX={'Mỹ':'ミー','Huế':'フエ','Cần':'カン','Thơ':'トー','Phủ':'フー','Lý':'リー','Sa':'サ','Đa':'ダ','Gia':'ザー','Phố':'フォー','Lu':'ルー','Kép':'ケップ','Quy':'クイ','Bà':'バー','Chí':'チー','Hồ':'ホー','Trì':'チー','Tho':'トー','Suối':'スオイ','Vũ':'ヴー','Lộc':'ロック','Trà':'チャー','Hà':'ハ','Lê':'レー','Sơn':'ソン','Cổ':'コー'}
def vsyl(w):
    if w in VX: return VX[w]
    s=w.lower().replace('đ','\1');m=''.join(c for c in unicodedata.normalize('NFD',s) if c not in '\u0300\u0301\u0303\u0309\u0323');m=unicodedata.normalize('NFC',m).replace('\1','đ')
    on='';
    for o in('ngh','ng','nh','gh','kh','ph','th','tr','ch','qu'):
        if m.startswith(o): on=o;break
    else:
        if m.startswith('gi') and len(m)>2 and m[2] in 'aăâeêoôơuư': on='gi'
        elif m and m[0] in 'bcdđghklmnpqrstvx': on=m[0]
    r=m[len(on):];pre=''
    if on=='qu': on='q';pre='u'
    t=re.match(r'(.*?)(ng|nh|ch|c|t|p|m|n)?$',r);v,co=t[1],t[2] or ''
    v=v.replace('ă','a').replace('â','a').replace('ê','e').replace('ô','o').replace('ơ','o').replace('ư','u')
    v=pre+v.replace('y','i')
    if not v: return None
    row=ROW[ON.get(on,on)];
    if v[0] not in V: return None
    o=row[V.index(v[0])]
    for c in v[1:]:
        if c not in V: return None
        o+='アイウエオ'[V.index(c)]
    e={'ng':'ン','n':'ン','m':'ム','c':'ック','t':'ット','p':'ップ','nh':'ン' if v[-1]=='i' else 'イン','ch':'ック' if v[-1]=='i' else 'イック','':''}[co]
    return o+e
def vkana(s):
    s=unicodedata.normalize('NFC',s)
    if s in('Sapa','Sa Pa'): return 'サパ'
    for a,b in(('Sân bay','空港'),('Công viên','公園'),('Bến xe','バスターミナル'),('Bệnh viện','病院'),('Đại học','大学'),('Sân vận động','スタジアム'),('Chợ','市場')):
        if s.startswith(a+' '): k=vkana(s[len(a)+1:]);return k and k+b
    o=[]
    for w in re.split(r'[\s\-–]+',s.strip()):
        if not w: continue
        if re.fullmatch(r'[\dA-Z.()/]+',w): o.append(w);continue
        k=vsyl(unicodedata.normalize('NFC',w))
        if not k: return None
        o.append(k)
    return ''.join(o)
PX={'College':'カレッジ','Northbound':'','Southbound':'','5th':'5番','10th':'10番','Blumentritt':'ブルーメントリット','Center':'センター','Centre':'センター','Betty':'ベティ','Gilmore':'ギルモア','Sacred':'セイクリッド','Highway':'ハイウェイ','Senate':'上院','DepEd':'教育省','Global':'グローバル','Jr':'ジュニア','Dr':'ドクター','Fort':'フォート','Triangle':'トライアングル','Terminal':'ターミナル','Yamaha':'ヤマハ','Harbor':'ハーバー','Hills':'ヒルズ','Libertad':'リベルタッド','Tandang':'タンダン','Manila':'マニラ','Quezon':'ケソン','Taft':'タフト','Cubao':'クバオ','Tutuban':'トゥトゥバン','Baguio':'バギオ','Caloocan':'カロオカン','Clark':'クラーク','Legazpi':'レガスピ','Makati':'マカティ','Buendia':'ブエンディア','Edsa':'エドサ','EDSA':'エドサ','UP':'UP','UN':'UN','Shaw':'ショー','Boulevard':'ブールバード','Ave':'アヴェニュー','Avenue':'アヴェニュー','Doroteo':'ドロテオ','Recto':'レクト','Monumento':'モニュメント','Baclaran':'バクララン','Iloilo':'イロイロ','Roxas':'ロハス','Cebu':'セブ','Jose':'ホセ','San':'サン','Santa':'サンタ','Santo':'サント','Nichols':'ニコルス','FTI':'FTI','Bicutan':'ビクタン','Lawton':'ロートン','Ninoy':'ニノイ','Aquino':'アキノ','Balintawak':'バリンタワク','Mall':'モール','Asia':'アジア','Station':'駅','Hospital':'病院','Circle':'サークル','Memorial':'メモリアル','Halt':'停留所','IRRI':'IRRI','University':'大学','De':'デ','de':'デ','del':'デル','Del':'デル','la':'ラ','La':'ラ','Los':'ロス','las':'ラス','Las':'ラス','Fernando':'フェルナンド','Pedro':'ペドロ','Cruz':'クルス','Governor':'ガバナー','Pascual':'パスクアル'}
def psyl(w):
    if w in PX: return PX[w]
    if w in D: return D[w]
    s=strip(w.replace('ñ','NY').replace('Ñ','NY')).lower().replace('ny','ñ').replace("'",'')
    s=re.sub('qu(?=[ei])','k',s);s=re.sub('gu(?=[ei])','g',s);s=re.sub('c(?=[ei])','s',s).replace('ch','C').replace('c','k').replace('ph','f').replace('ll','L').replace('z','s').replace('th','t').replace('sh','s').replace('x','ks')
    s=re.sub(r'(.)\1(?=[aeiou])',r'\1',s) if not re.search('oo|aa',s) else s
    o='';i=0;T={'b':'b','d':'đ','f':'f','g':'g','h':'h','j':'j','k':'k','l':'l','m':'m','n':'n','p':'p','r':'r','s':'s','t':'t','v':'b','w':'w','y':'y','ñ':'nh','C':'ch'}
    while i<len(s):
        c=s[i];n=s[i+1:i+2]
        if s[i:i+2]=='ng' and (i+2>=len(s) or s[i+2] not in V) : o+='ン';i+=2;continue
        if c in V: o+='アイウエオ'[V.index(c)];i+=1;continue
        if c=='L' and n and n in V: o+=['リャ','リ','リュ','リェ','リョ'][V.index(n)];i+=2;continue
        if c in T and n and n in V: o+=ROW[T[c]][V.index(n)];i+=2;continue
        if c=='y': o+='イ';i+=1;continue
        if c=='w': o+='ウ';i+=1;continue
        if c=='m' and n in('b','p'): o+='ン';i+=1;continue
        q={'n':'ン','m':'ム','k':'ック' if i==len(s)-1 else 'ク','t':'ット' if i==len(s)-1 else 'ト','p':'ップ' if i==len(s)-1 else 'プ','s':'ス','l':'ル','r':'ル','b':'ブ','d':'ド','g':'グ','f':'フ','h':'','j':'','v':'ブ','ñ':'ニ','C':'チ','L':'ル'}.get(c)
        if q is None: return None
        o+=q;i+=1
    return o
def pkana(s):
    s=re.sub(r'^(North|South)bound - |\s*[,/].*$','',s);o=[]
    for w in re.split(r'[\s\-–]+',s.strip()):
        b=w.strip('.,')
        if not b: continue
        if re.fullmatch(r'[\d.A-Z]{1,4}',b) and b not in PX: o.append(b);continue
        k=psyl(b)
        if not k: return None
        o.append(k)
    return '・'.join(o).replace('・駅','駅').replace('・病院','病院').replace('・大学','大学')
WP=lambda t,u:W(t+' - Wikipedia','https://en.wikipedia.org/wiki/'+u)
FA=W('Future Southeast Asia（東南アジアの鉄道・2026年）','https://futuresoutheastasia.com/southeast-asia-railways-report-2026/');FU=W('Future Southeast Asia（都市鉄道・2026年12月）','https://futuresoutheastasia.com/urban-rail-transit-report-2026/')
RV=WP('Railways of Vietnam','Rail_transport_in_Vietnam');NHP='新しい線の計画があります。'
VN=[('Đường sắt Bắc[–-]Nam|Đường sắt Bắc Nam.*|Nha Trang Loop.*|Hầm (Babonneau|đường sắt Cổ Mã|Phước Tượng|Phú Gia|Mũi Né)|Cầu (Bình Lợi|Hàm Rồng|Mỹ Trạch|Long Đại|Hang|Ghềnh|Gò Dưa|Văn Điển|Đỏ|Bà Di|đường sắt (Ninh Đông|Bà Xếp))','南北線（統一鉄道 ハノイ〜ホーチミン）','#b02a2a','ハノイとホーチミン（サイゴン）を結ぶ、長さ1,726km、線路の幅1mの幹線です。フランスの植民地の時代に少しずつ造られ、1936年に全線がつながりました。戦争と南北の分断で断ち切られましたが、1976年12月31日に再びつながり、「統一鉄道」と呼ばれます。フエとダナンの間のハイヴァン峠は、海を見下ろす名所です。',[RV]),
('Đường sắt Hà Nội - Lào Cai.*|Cầu (Hồ Kiều 1|La Phù|la Phù)','ハノイ〜ラオカイ線（滇越鉄路 ベトナム側）','#2a6a4a','ハノイから紅河をさかのぼり、中国との国境のラオカイへ向かう線です。フランスが中国の雲南へ入るために造った滇越鉄路のベトナム側で、1906年にラオカイまで開業しました。国境の橋の向こうは、雲南省の河口から昆明へ続きます。',[WP('Kunming–Haiphong railway','Kunming%E2%80%93Haiphong_railway'),FA],'これとは別に、普通の幅（1,435mm）の新しいラオカイ〜ハノイ〜ハイフォン線が、2025年12月19日に着工しました。'),
('Đường sắt Hà Nội - Hải Phòng.*|Cầu đường sắt Yến Xuân','ハノイ〜ハイフォン線（滇越鉄路 ベトナム側）','#2a6a8a','ハノイと港町のハイフォンを結ぶ線です。1902年に開業しました。滇越鉄路の海側の入口で、ここから線路の材料が運ばれました。',[WP('Kunming–Haiphong railway','Kunming%E2%80%93Haiphong_railway')]),
('Đường sắt Hà Nội - Đồng Đăng.*|Cầu Lục Nam','ハノイ〜ドンダン線','#7a4a2a','ハノイからランソンを通って、中国との国境のドンダンへ向かう線です。はじめは1890年代に、線路の幅60cmの小さな鉄道として、フーランチュオン（いまのバクザン）〜ランソンに造られました。いまは幅1mと1,435mmの両方の列車が走れるように、レールが3本あります。国境の向こうは、広西の憑祥から南寧へ続きます。',[RV]),
('Đường sắt Kép – Cái Lân|Cầu Do Nha','ケップ〜ハロン〜カイラン線','#5a5a8a','ケップから、海の名所のハロン湾の近くのカイラン港へ向かう、線路の幅1,435mmの線です。'),
('Đường sắt Kép – Lưu Xá','ケップ〜ルーサー線','#6a6a5a','ケップとタイグエンのルーサーを結ぶ、線路の幅1,435mmの線です。いまは、定期の列車がほとんどありません。'),
('Đường sắt Hà Nội - Quan Triều','ハノイ〜クアンチエウ線（タイグエン）','#8a6a2a','ハノイから製鉄の街タイグエンへ向かう線です。'),
('Đường sắt Quan Triều - Núi Hồng','クアンチエウ〜ヌイホン線（石炭の貨物線）','#5a4a3a','ヌイホンの炭鉱から石炭を運ぶ貨物線です。'),
('Đường sắt Bắc Hồng - Văn Điển','ハノイの外回りの線（バクホン〜ヴァンディエン）','#4a7a7a','ハノイの市街の西側を回り、紅河をタンロン橋で渡る線です。'),
('Yen Trach - Na Duong railway line','イエンチャック〜ナズオン線','#6a4a3a','ランソンの近くから、ナズオンの炭鉱へ向かう線です。'),
('Đường sắt Chí Linh - Phả Lại','チーリン〜ファライ線','#7a7a3a','チーリンからファライの火力発電所の方へ向かう線です。'),
('Đường sắt Yên Viên - Phả Lại','イエンヴィエン〜ファライ〜ハロン線（建設中）','#5a5a8a','ハノイの近くのイエンヴィエンから、ファライを通ってハロンへ行く時間を短くするための線です。造り始めたあと、長く工事が止まっている区間があります。'),
('Đường sắt Diêu Trì–Quy Nhơn','クイニョン支線','#3a7a5a','南北線のジエウチーから、海辺の街クイニョンへ向かう短い支線です。'),
('Đường sắt Tháp Chàm [–-] Đà Lạt|Hầm số \\d|Cầu sắt Tân Mỹ','タップチャム〜ダラット線（ダラットの登山鉄道）','#a0502b','海の近くのタップチャムから、高原の避暑地ダラットへ登った、長さ84kmの線です。1908年に造り始め、1932年に全線が開業しました。けわしいゴアンムック峠では、スイスの技術で、歯車を使って登りました。戦争で壊され、1970年代に使われなくなり、レールは南北線を直すために外されました。ダラット〜チャイマットの7kmだけが、観光列車として残っています。',[WP('Da Lat–Thap Cham railway','Da_Lat%E2%80%93Thap_Cham_railway'),W('Historic Vietnam（ダラットの歯車の鉄道）','https://www.historicvietnam.com/page/27/')],'全線を復活させる計画が何度も立てられています。'),
('Đường sắt Phố Lu - Pom Hán|đường sắt Pom Hán - Tằng Lỏong','フォールー〜ポムハン・タンロン線（燐鉱石の貨物線）','#7a5a6a','ラオカイの鉱山から、肥料になる燐鉱石を運ぶ貨物線です。'),
('Đường sắt Phủ Lý – Thịnh Châu','フーリー〜ティンチャウ線（貨物線）','#6a6a6a','フーリーから、セメントの材料の石を採る所へ向かう貨物線です。'),
('Đường sắt Cầu Giát - Nghĩa Đàn','カウザット〜ギアダン線','#8a7a3a','ゲアン省のカウザットから、内陸のギアダンへ向かった約30kmの支線です。いまは列車がありません。'),
('Đường sắt Lưu Xá - Mỏ sắt Trại Cau','ルーサー〜チャイカウ鉄鉱山の線','#6a5a4a','タイグエンの製鉄所へ、鉄鉱石を運んだ線です。'),
('Suối Tiên - Bến Thành|(Đường sắt đô thị số 1 Thành phố Hồ Chí Minh|Tuyến metro số 1).*','ホーチミン地下鉄 1号線','#1a62b0','都心のベンタイン市場から東のスオイティエンへ、19.7kmを走ります。日本の協力で造られ、2024年12月22日に開業しました。ホーチミンで最初の都市鉄道です。',[WP('Ho Chi Minh City Metro Line 1','Ho_Chi_Minh_City_Metro_Line_1')]),
('Tuyến 2A.*|Đường sắt đô thị 2A.*','ハノイ都市鉄道 2A号線','#0a8a4a','都心のカットリンから南西のハドンの方へ走る高架の線です。2021年11月6日に開業した、ベトナムで最初の都市鉄道です。'),
('Tuyến 3: .*|Đường sắt đô thị 3 Hà Nội.*','ハノイ都市鉄道 3号線','#c0302a','西のニョンから都心のハノイ駅へ向かう線です。高架のニョン〜カウザイが2024年8月8日に開業しました。',[FU],'残りの地下の約4km・3駅は、2027年の完成をめざして建設中です。'),
('HCMC Metro Tuyến 2.*|Đường sắt đô thị số 2 Thành phố Hồ Chí Minh.*|Nhánh ra vào Depot Tham Lương','ホーチミン地下鉄 2号線（建設中）','#d07a1a','ベンタイン〜タムルオンと、ベンタイン〜トゥーティエムの地下鉄です。',[WP('HCMC Metro Line 2','HCMC_Metro_Line_2')],'ベンタイン〜タムルオンは2026年1月に本体の工事が始まり、2030年の完成をめざしています。'),
('Đường sắt đô thị Bến Thành-C[ầâ]u? ?.*|Đường sắt đô thị Bến Thành-Cần Giờ','ベンタイン〜カンゾー線（建設中）','#2a8aa0','ホーチミンの都心から、マングローブの森を通って海辺のカンゾーへ向かう、約54kmの速い線です。2025年12月に着工しました。',[W('VIR（2026年4月）','https://vir.com.vn/construction-begins-on-hanoi-quang-ninh-high-speed-railway-line-150474.html'),FU],'2028年の開業をめざしています。'),
('Đường sắt tốc độ cao Hà Nội - Quảng Ninh','ハノイ〜クアンニン高速鉄道（建設中）','#c02a6a','ハノイとハロン湾のあるクアンニン省を、最高時速350kmで結ぶ高速鉄道です。2026年4月に着工しました。民間のヴィングループの会社が造っています。',[W('VIR（2026年4月）','https://vir.com.vn/construction-begins-on-hanoi-quang-ninh-high-speed-railway-line-150474.html')]),
('Đường sắt cao tốc Bắc - Nam','南北高速鉄道（計画）','#c02a6a','ハノイとホーチミンを結ぶ、長さ1,541km、最高時速350kmの高速鉄道の計画です。2024年11月に国会が決めました。',[W('Viet Nam News（2025年4月）','https://vietnamnews.vn/politics-laws/1716431/gov-t-sets-deadline-to-break-ground-on-north-south-high-speed-railway-by-the-end-of-2026.html'),FA],'2026年12月に着工する目標でしたが、2027年の終わりに延びたと伝えられています。'),
('Đường sắt đô thị [Ss][ốô] (\\d+)(?: Hà Nội.*)?','ハノイ都市鉄道の新しい線（建設中）','#5a7a9a','ハノイで造っている都市鉄道をまとめたものです。2026年6月22日に、5つの線の着工の式が開かれました。',[FU]),
('LRT Phú Quốc|Đường sắt đô thị LRT Phú Quốc|Đường sắt đô thị Giai đoạn 2','フーコック島のLRT（建設中）','#2a9a8a','南の海のリゾートの島、フーコック島の空港と街を結ぶ電車です。2027年にこの島で開かれるAPECの会議に向けて造っています。'),
('MRT2|LRT2|HCMC Metro Tuyến 6.*|Đường sắt đô thị Thành phố Hồ Chí Minh.*|Đường sắt Thủ Thiêm-Long Thành','ホーチミンの都市鉄道の計画線','#7a8aa0','ホーチミンとそのまわりに計画されている都市鉄道をまとめたものです。新しいロンタイン空港へ向かう線もあります。'),
('Đường sắt Thành phố Hồ Chí Minh - (Cần Thơ|Tây Ninh)','ホーチミン〜カントー・タイニン線（計画）','#7a8a5a','ホーチミンから、メコンデルタのカントーへ向かう線と、カンボジアの方のタイニンへ向かう線の計画です。1958年に廃止されたミトー線より先まで行きます。'),
('Tàu ho[ảà] leo núi.*|Tàu hỏa leo núi.*','サパのムオンホア登山電車','#9a7a3a','サパの街から、インドシナで最も高いファンシーパン山へ登るロープウェイの駅まで走る、観光のケーブルカーです。')]
VL='この線は資料をもとにした、おおよその位置です。'
RAWV=[dict(name='サイゴン〜ミトー線（ベトナムで最初の鉄道）',operator='フランス領コーチシナの鉄道',color='#8a2b4a',status='abolished',text='サイゴンからメコンデルタの街ミトーへ走った、長さ約70km、線路の幅1mの線です。1885年7月に開業した、ベトナムで最初の鉄道です。1958年に廃止されました。跡の多くは道路になっています。'+VL,src=[RV],stations=[['サイゴン',[106.695,10.771]],['チョロン',[106.655,10.752]],['アンラック',[106.613,10.722]],['ビンディエン',[106.59,10.70]],['ゴーデン',[106.522,10.657]],['ベンルック',[106.487,10.638]],['タンアン',[106.412,10.535]],['タンヒエップ',[106.342,10.447]],['チュンルオン',[106.334,10.386]],['ミトー',[106.363,10.357]]]),
dict(name='サイゴン〜ロクニン線',operator='フランス領インドシナの鉄道',color='#6a6a2b',status='abolished',text='南北線のジーアンで分かれ、ゴムの木の農園が広がるロクニンまで約130kmを走った線です。1930年代の初めに開業し、ゴムを運びました。カンボジアまで延ばす計画もありました。戦争で1960年ごろに使われなくなりました。'+VL,src=[RV],future='ホーチミン〜ロクニンを復活させ、カンボジアへつなぐ計画があります。',stations=[['ジーアン',[106.767,10.907]],['トゥーザウモット',[106.655,10.985]],['ベンカット',[106.592,11.155]],['バウバン',[106.62,11.275]],['チョンタイン',[106.632,11.425]],['タンカイ',[106.613,11.533]],['アンロック（ホンクアン）',[106.605,11.65]],['ロクニン',[106.592,11.845]]]),
dict(name='タンアップ〜ソムクック線（ラオスへの未成線）',operator='フランス領インドシナの鉄道',color='#7a5a8a',status='abolished',text='南北線のタンアップから西へ、山をこえてラオスのタケクへ向かうはずだった鉄道のうち、1933年に開業した最初の約18kmです。その先は、ロープウェイで荷物を運んでいました。全線はできないまま、戦争で使われなくなりました。'+VL,src=[WP('Tân Ấp station','T%C3%A2n_%E1%BA%A4p_station')],future='ラオスのビエンチャンとベトナムのヴンアン港を結ぶ新しい鉄道の計画があります。',stations=[['タンアップ',[105.854,18.034]],['ソムクック',[105.76,17.93]]]),
dict(name='ドンダン〜ナサム線',operator='フランス領インドシナの鉄道',color='#7a6a4a',status='abolished',text='ドンダンから北西のナサムまで約17km延びていた線です。1920年代に開業し、その先のカオバンへ延ばす計画がありました。戦争のあいだに使われなくなりました。'+VL,src=[RV],stations=[['ドンダン',[106.70,21.945]],['ナサム',[106.61,22.055]]]),
dict(name='トゥーラン〜ファイフォ線（ダナン〜ホイアン）',operator='フランス領インドシナの軌道',color='#4a7a8a',status='abolished',text='港町のトゥーラン（ダナン）と、昔の貿易の町ファイフォ（ホイアン）を結んだ、約35kmの小さな鉄道です。1905年に開業し、砂や台風の害が多く、1916年ごろに廃止されました。'+VL,src=[RV],stations=[['ダナン',[108.222,16.075]],['五行山',[108.258,16.0]],['ホイアン',[108.328,15.88]]]),
dict(name='ハノイの路面電車',operator='ハノイ軌道会社',color='#a03a3a',status='abolished',text='フランス人の会社が1901年に走らせ始めた路面電車です。ホアンキエム湖のほとりから、ハドン、カウザイ、ブオイ、イエンフー、バックマイへ延びていました。1991年までに全部なくなりました。いまの2A号線は、ハドンへの電車の道すじとほぼ同じです。'+VL,stations=[['ボーホー（ホアンキエム湖）',[105.852,21.032]],['カットリン',[105.83,21.029]],['タイハー',[105.82,21.01]],['ガートゥーソー',[105.82,21.003]],['ハドン',[105.777,20.972]]])]
LM='マニラの都市鉄道の'
PR_=WP('Philippine National Railways','Philippine_National_Railways');ST=WP('List of Philippine National Railways stations','List_of_Philippine_National_Railways_stations')
PH=[('PNR South Main Line.*|PNR Metro Commuter Line|South Main Line|PNR Legazpi Wye|Naga Wye|TGI Express|PNR Ragay.*|Philippine National Railways?','南本線（マニラ〜レガスピ・PNR）','#b05a1a','マニラから南のビコル地方のレガスピへ向かう、線路の幅1,067mmの線です。1938年にレガスピまで全線がつながりました。富士山のような形のマヨン山のふもとまで、寝台列車も走りました。台風の被害や橋の流失がくり返し起こり、直通の列車は2012年ごろから止まっています。',[PR_,WP('Rail transportation in the Greater Manila Area','Rail_transportation_in_the_Greater_Manila_Area')],'マニラの近くの通勤列車は、新しい南北通勤鉄道を造るため2024年に止まりました。地図では線路のある所を現役の色で描いていますが、列車が走るのはビコル地方などの一部だけです。'),
('PNR North Main Line.*|PNR Main Line North|PNR Santibañez Line|Bacnotan Line|Old Alignment|PNR San Fernando (Junction|Spur Line)|PNR Metro North Commuter Line','北本線（マニラ〜ダグパン〜サンフェルナンド・PNR）','#8a2b2b','マニラから北へ向かった、フィリピンで最初の鉄道です。1892年11月24日に、マニラ〜ダグパンの195kmが開業しました。のちにサンフェルナンド（ラ・ウニオン州）などへ延びました。1980年代に北の端から廃止が進み、1983年にダグパンより北、1988年にタルラックより北、1997年までに残りも止まりました。',[ST,W('Inquirer（フィリピンの鉄道の歴史）','https://newsinfo.inquirer.net/984438/in-the-know-history-of-railroads-in-ph/amp')],'マニラ〜クラークの区間は、南北通勤鉄道として造り直しています。'),
('PNR Cagayan Valley.*|Abandoned Cagayan.*','カガヤン・バレー延長線（未成線）','#7a5a8a','サンホセから北へ、カガヤン・バレーへ向かうはずだった線です。1960年代に工事をしましたが、列車が走ることはありませんでした。',None,None,'unbuilt'),
('Abandoned PNR Matnog.*','マトノグ延長線（未成線）','#7a5a8a','ルソン島の南の端のマトノグ港まで、鉄道を延ばすはずだった線です。完成しませんでした。',None,None,'unbuilt'),
('PNR Cabanatuan.*','カバナトゥアン支線','#6a7a2a','北本線から東へ分かれて、米どころのカバナトゥアンへ向かった線です。'),
('Old PNR Aringay-Baguio Line|PNR Asin Tunnel.*','アリンガイ〜バギオ線（未成線）','#7a5a8a','海の近くのアリンガイから、高原の避暑地バギオへ登るはずだった線です。1910年代にトンネルなどを造りましたが、第一次世界大戦のころに中止されました。',None,None,'unbuilt'),
('MRR/PNR Arayat Line.*','アラヤット線','#5a7a5a','サンフェルナンドの近くから、アラヤットの方へ向かった支線です。'),
('Old ILCO.*','ILCOの木材の鉄道','#4a7a3a','木材の会社が、山から丸太を運び出すために造った鉄道の跡です。'),
('(PNR )?Tabaco Line','タバコ線','#8a6a3a','レガスピの近くから、マヨン山のふもとを通って港町のタバコへ向かった線です。'),
('PNR del Carmen.*|PASUDECO.*|PNR Cojuangco.*|PNR Cambaog.*|PNR Calumpit.*|PNR Saluysoy.*|PNR Plaridel.*|Calinog.*','砂糖工場などへの支線','#7a7a5a','砂糖の工場や精米所へ入る支線の跡をまとめたものです。'),
('PNR Malvar.*','マルバール〜サンパブロ線','#6a5a8a','バタンガス州のマルバールとサンパブロを結んだ線です。'),
('(Manila Railroad Company|PNR) Naic Line','ナイク線（カビテ州）','#8a4a6a','マニラの南から、カビテ州のナイクへ向かった線です。1930年代に廃止されました。'),
('MRR Antipolo Line|MERALCO Pasig Line|Shoe Avenue','アンティポロ線・パシグ線（マニラの東）','#5a6a9a','マニラから東へ、お参りの人が集まる教会のあるアンティポロや、パシグの方へ向かった線です。一部は道路になっています。'),
('PNR Batangas Line.*|Calamba - Batangas Railway','バタンガス線','#3a7a8a','カランバから南の港町バタンガスへ向かった線です。',None,'復活させる計画があります。'),
('PNR Carmona.*','カルモナ支線','#7a7a2a','サンペドロからカルモナへ向かった短い支線です。1970年代に、引っ越した人たちの通勤のために造られました。'),
('Panay Railway|Panay.*','パナイ鉄道（イロイロ〜ロハス）','#2a7a4a','パナイ島のイロイロとロハスを結んだ、長さ117kmの鉄道です。アメリカの会社が造り、1907年に開業しました。1980年代の中ごろに営業をやめました。線路の跡に、多くの家が建っています。',[W('Inquirer（フィリピンの鉄道の歴史）','https://newsinfo.inquirer.net/984438/in-the-know-history-of-railroads-in-ph/amp'),WP('Panay Railways','Panay_Railways')],'復活させる計画があります。'),
('Bais.*','バイスの砂糖工場の鉄道（ネグロス島）','#9a7a2a','ネグロス島のバイスで、サトウキビを工場へ運ぶ小さな鉄道です。1910年代の終わりに始まりました。'),
('LRT Line 1','マニラLRT 1号線','#0a8a3a','1984年12月に開業した、東南アジアで最初の高架の電車（LRT）です。2024年11月16日に、南のドクター・サントスまで延びました。',[WP('Build! Build! Build!','Build!_Build!_Build!'),FU],'カビテ州までさらに延ばす工事の計画があります。'),
('LRT Line 2.*','マニラLRT 2号線','#7a3a9a','レクトから東のアンティポロへ走る線です。2003年に開業し、2021年7月にアンティポロまで延びました。日本製の大きな電車が走ります。'),
('MRT Line 3.*|MRT Line 31','マニラMRT 3号線','#d0a01a','大きな環状道路のエドサ通りの上を走る線です。1999年12月に開業しました。日本の会社が、直す工事をしました。'),
('MRT Line 7.*|Tandang Sora|Don Antonio|Batasan|Manggahan|Doña Carmen|Regalado Avenue|Mindanao Avenue|Quirino|North Avenue|University Avenue|Quezon Memorial Circle','マニラMRT 7号線（建設中）','#c0302a','ケソン市のノース・アヴェニューから、北のサンホセ・デル・モンテへ向かう、24kmの線です。OpenStreetMapには線路ができた区間が現役として登録されていますが、まだ開業していません。',[FU,W('Philstar（2026年1月）','https://www.philstar.com/nation/2026/01/25/2503357/mrt-7-pnr-commuter-project-may-open-2027')],'2027年6月に一部が開業し、2028年に全線が完成する予定です。','construction'),
('Metro Manila Subway','マニラ首都圏地下鉄（建設中）','#1a4ab0','フィリピンで最初の本格的な地下鉄です。長さ33km、17駅で、日本の協力で造っています。',[FU],'一部を2028年に開業し、2031年の終わりに全体を完成させる目標です。','construction'),
('(PNR )?North[-–]South Commuter Railway','南北通勤鉄道（NSCR・建設中）','#a0302a','北のクラーク空港から、マニラを通って南のカランバまで147kmを結ぶ、新しい高架の鉄道です。昔の北本線・南本線の場所を使い、日本の協力で造っています。',[FA,FU],'最初のマランダイ（バレンズエラ）〜マロロスは、2027年の終わりに開業する予定です。'),
('PNR South Long Haul','南長距離鉄道（計画）','#8a8a4a','カランバからビコル地方へ、新しい線路を造り直す計画です。'),('PNR North East Long Haul','北東長距離鉄道（計画）','#8a8a4a','マニラの北から、カバナトゥアンを通ってカガヤン・バレーへ向かう計画です。'),
('Subic-Clark Railway','スービック〜クラーク鉄道（計画）','#6a8a9a','スービック湾の港とクラークを結ぶ貨物の鉄道の計画です。いまは、マニラやバタンガスまで延ばす計画になっています。',[WP('Build! Build! Build!','Build!_Build!_Build!')]),
('Mindanao Railway.*','ミンダナオ鉄道（計画）','#6a8a5a','ミンダナオ島を回る鉄道の計画です。最初の区間はダバオの近くです。'),
('MRT Line 11|LRT Line 11|LRTA Line 2 West Extension','マニラの都市鉄道の計画線','#7a8aa0','マニラの都市鉄道の、計画されている線や延長をまとめたものです。')]
RAWP=[dict(name='セブ鉄道（ダナオ〜セブ〜アルガオ）',operator='フィリピン鉄道会社',color='#a0602a',status='abolished',text='セブ島の東の海辺を、北のダナオから南のアルガオまで約92km走った鉄道です。パナイ鉄道と同じアメリカの会社が造り、1900年代の終わりに開業しました。第二次世界大戦の1942年に止まり、復活しませんでした。線と駅の位置はおおよそです。',src=[W('The Philippine Railway System（ResearchGate）','https://researchgate.net/profile/Glenn-Orbon/publication/319263143_The_Philippine_Railway_System/links/599eea63aca272dff134fa0a/The-Philippine-Railway-System.pdf')],stations=[['ダナオ',[124.025,10.522]],['コンポステラ',[124.008,10.455]],['リロアン',[123.998,10.40]],['マンダウエ',[123.942,10.325]],['セブ',[123.90,10.294]],['タリサイ',[123.848,10.245]],['ナガ',[123.757,10.209]],['サンフェルナンド',[123.708,10.163]],['カルカル',[123.64,10.105]],['シボンガ',[123.617,10.018]],['アルガオ',[123.607,9.88]]])]
CF=dict(vn=(VN,vkana,'ベトナム',RAWV,'ベトナム語の表記'),ph=(PH,pkana,'フィリピン',RAWP,'現地の表記'))
def make(r):
    T,K,C,RAW,NT=CF[r];A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};n0=n1=0;miss=[]
    for l in A:
        k=l.get('native') or l['name']
        if '登録がない' in l['name']: continue
        for m in T:
            if re.fullmatch(m[0],k) or re.fullmatch(m[0],l['name']):
                m=list(m)+[None]*7;v={a:b for a,b in zip(('name','color','text','src','future','status'),m[1:7]) if b};break
        else:
            t=sum(km(p['coords']) for p in l['paths'])
            if t>3: miss.append((k,round(t),l['status']))
            if l['status']=='abolished': v=dict(name=f'短い廃線（{C}）',color='#8a7a5a',text='短い廃線をまとめたものです。')
            elif l['status'] in('construction','planned'): v=dict(name=f'そのほかの建設中・計画中の線（{C}）',color='#8a8a9a',text='建設中や計画中の短い線をまとめたものです。')
            else: v=dict(name=f'駅の中の線・専用線（{C}）',color='#8a96a0',text='駅の中の線や、工場・港などへの短い線をまとめたものです。')
        L[k]=v;L[l['name']]=v
    for l in A:
        for b in l['branches']:
            for s in b['stations']:
                k=s.get('native') or s['name'];k0=re.sub(r'^(North|South)bound - LRT-1 ','',k).replace('(10th) ','');q=re.sub(r'^(Ga|Trạm dừng tránh tàu|Trạm|Station)\s+','',re.sub(r'\s*\(.*\)$|\s+(MRT|LRT|PNR|railway|[Ss]tation|[Ss]topover).*$','',k0));q=re.sub(r'^(Ga|ga)\s+','',q);j=K(q) if not re.search('[ぁ-んァ-ン一-龥]',q) else q;n0+=1;n1+=bool(j);S[k]=dict(name=j or q)
    json.dump(dict(script='en',native=NT,clipShrink=0,lines=L,stations=S,drop=[],dropStations=sorted(k for k in S if re.match(r'S\d',k)),addRaw=RAW),open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
    print(r,'駅',f'{n1}/{n0}','表にない線',miss)
    print(' / '.join(f"{k}={v['name']}" for k,v in list(S.items())[::max(1,len(S)//70)]))
if __name__=='__main__':
    for r in sys.argv[1:] or CF: make(r)
