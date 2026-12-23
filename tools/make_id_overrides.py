"""インドネシアの日本語名の表。python3 tools/make_id_overrides.py で src/overrides/id.json に書き出す。
 T の表にない線は「Jalur Kereta Api A–B」の形から「A〜B線」「A〜B軌道」と自動で名付ける。"""
import json,re,hashlib,math
from make_sea_overrides import W,WP
import make_sea2_overrides as M2
from make_sea2_overrides import rom,YI,YV,YF,R,FU,FA
IX=dict(x.split('=') for x in '''Jakarta=ジャカルタ|Jayakarta=ジャヤカルタ|Bandung=バンドン|Yogyakarta=ジョグジャカルタ|Surabaya=スラバヤ|Semarang=スマラン|Samarang=スマラン|Solo=ソロ|Cirebon=チレボン|Purwokerto=プルウォクルト|Medan=メダン|Padang=パダン|Palembang=パレンバン|Bogor=ボゴール|Malang=マラン|Bekasi=ブカシ|Depok=デポック|Tangerang=タンゲラン|Serang=セラン|Serpong=セルポン|Merak=ムラク|Tegal=テガル|Pekalongan=プカロンガン|Brebes=ブルブス|Pemalang=プマラン|Kroya=クロヤ|Cilacap=チラチャップ|Kutoarjo=クトアルジョ|Purworejo=プルウォレジョ|Kebumen=クブメン|Gombong=ゴンボン|Klaten=クラテン|Brambanan=プランバナン|Madiun=マディウン|Kediri=クディリ|Blitar=ブリタル|Kertosono=クルトソノ|Bangil=バンギル|Pasuruan=パスルアン|Probolinggo=プロボリンゴ|Jember=ジュンブル|Banyuwangi=バニュワンギ|Ketapang=クタパン|Sidoarjo=シドアルジョ|Mojokerto=モジョクルト|Jombang=ジョンバン|Bojonegoro=ボジョネゴロ|Lamongan=ラモンガン|Gresik=グルシック|Cepu=チェプ|Gambir=ガンビル|Juanda=ジュアンダ|Manggarai=マンガライ|Jatinegara=ジャティネガラ|Tebet=テベット|Kota=コタ|Pasar=パサール|Tanah=タナ|Senen=スネン|Barat=西|Timur=東|Lama=旧|Baru=バル|Besar=ブサール|Merah=メラ|Kemayoran=クマヨラン|Gede=グデ|Sukabumi=スカブミ|Cianjur=チアンジュル|Garut=ガルット|Tasikmalaya=タシクマラヤ|Ciamis=チアミス|Pangandaran=パンガンダラン|Wonosobo=ウォノソボ|Magelang=マゲラン|Ambarawa=アンバラワ|Kedungjati=クドゥンジャティ|Rembang=レンバン|Demak=ドゥマック|Kudus=クドゥス|Tuban=トゥバン|Situbondo=シトゥボンド|Bondowoso=ボンドウォソ|Ponorogo=ポノロゴ|Slahung=スラフン|Wonogiri=ウォノギリ|Sragen=スラゲン|Ngawi=ガウィ|Nganjuk=ガンジュック|Binjai=ビンジャイ|Belawan=ブラワン|Siantar=シアンタル|Kisaran=キサラン|Tebing=トゥビン|Tinggi=ティンギ|Rantau=ランタウ|Prapat=プラパット|Besitang=ブシタン|Bukittingi=ブキッティンギ|Bukit=ブキット|Sawahlunto=サワルント|Solok=ソロック|Singkarak=シンカラック|Pariaman=パリアマン|Naras=ナラス|Payakumbuh=パヤクンブ|Muaro=ムアロ|Muara=ムアラ|Pekanbaru=プカンバル|Lahat=ラハット|Lubuk=ルブック|Linggau=リンガウ|Prabumulih=プラブムリ|Kertapati=クルタパティ|Baturaja=バトゥラジャ|Kotabumi=コタブミ|Tanjungkarang=タンジュンカラン|Tanjung=タンジュン|Tanjungbalai=タンジュンバライ|Panjang=パンジャン|Tarahan=タラハン|Enim=エニム|Maros=マロス|Barru=バル|Mandai=マンダイ|Makassar=マカッサル|Takalar=タカラール|Airport=空港|Bandara=空港|Internasional=国際|International=国際|Terminal=ターミナル|Universitas=ウニフェルシタス|Indonesia=インドネシア|Pancasila=パンチャシラ|Stadium=スタジアム|Sudirman=スディルマン|City=シティ|Karet=カレット|Kebayoran=クバヨラン|Lebak=ルバック|Bulus=ブルス|Blok=ブロック|Senayan=スナヤン|Istora=イストラ|Mandiri=マンディリ|Bendungan=ブンドゥンガン|Hilir=ヒリル|Setiabudi=スティアブディ|Dukuh=ドゥク|Atas=アタス|Bundaran=ブンダラン|HI=HI|Harmoni=ハルモニ|Glodok=グロドック|Kelapa=クラパ|Gading=ガディン|Velodrome=ベロドローム|Equestrian=エクエストリアン|Boulevard=ブールバード|Utara=北|Selatan=南|Mall=モール|Sea=シー|World=ワールド|Beach=ビーチ|Pool=プール|Marina=マリーナ|Taman=タマン|Mini=ミニ|Kampung=カンプン|Rambutan=ランブータン|Rumah=ルマ|Pelabuhan=港|Banda=バンダ|Aceh=アチェ|Lhokseumawe=ロクスマウェ|Bireuen=ビルン|Sigli=シグリ|Langsa=ランサ|Idi=イディ|Kwanyar=クワニャル|Kalianget=カリアングット|Bangkalan=バンカラン|Kamal=カマル|Kamalpier=カマル桟橋|Rangkasbitung=ランカスビトゥン|Labuan=ラブアン|Saketi=サクティ|Bayah=バヤ|Anyer=アニェル|Anyerkidul=アニェル・キドゥル|Kidul=キドゥル|Krenceng=クルンチェン|Cilegon=チレゴン|Karawang=カラワン|Cikampek=チカンペック|Purwakarta=プルワカルタ|Padalarang=パダララン|Cimahi=チマヒ|Gubeng=グブン|Pasarturi=パサールトゥリ|Wonokromo=ウォノクロモ|Tawang=タワン|Poncol=ポンチョル|Balapan=バラパン|Jebres=ジュブレス|Lempuyangan=ルンプヤンガン|Purwosari=プルウォサリ|Halim=ハリム|Karangasem=カランガスム|Nguling=グリン|Ngebruk=グブルック|Priuk=プリオク|Priok=プリオク|Jati=ジャティ|Kereta=鉄道|Api=|Stasiun=|Halte=|Eks=旧|ex=旧|Former=旧|Station=|Railway=|Bank=銀行|Kuala=クアラ|Pondok=ポンドック|Rawa=ラワ|Duri=ドゥリ|Angke=アンケ|Kemiri=クミリ|Ceper=チュペル|Kwitang=クウィタン|Kebon=クボン|Thamrin=タムリン|Monas=モナス|Fatmawati=ファトマワティ|Cipete=チペテ|Raya=ラヤ|Haji=ハジ|Nawi=ナウィ|Pertokimia=ペトロキミア|Mangga=マンガ|Kranggan=クランガン|Kandangan=カンダンガン|Pare=パレ|Kampar=カンパル|Glenmore=グレンモア|Kleine=クライネ|Boom=ボーム|Gudang=グダン|Karees=カレース|Hengelo=ヘンゲロー|Asrama=アスラマ|Studio=スタジオ|Trem=路面電車|Tram=路面電車|Soekarno=スカルノ|Hatta=ハッタ|Tjepiring=チュピリン|Pegangsaan=プガンサアン|Cempaka=チュンパカ|Semut=スムット|Secang=スチャン|Ciwidey=チウィデイ|Cijulang=チジュラン|Banjar=バンジャル|Cikajang=チカジャン|Kalisat=カリサット|Panarukan=パナルカン|Lumajang=ルマジャン|Malaka=マラカ|Majalaya=マジャラヤ|Bangung=バングン|Purba=プルバ|Kuala=クアラ|Tidar=ティダール|Grabag=グラバグ|Gundih=グンディ|Gambringan=ガンブリンガン|Brumbung=ブルンブン|Prupuk=プルプック|Kasugihan=カスギハン|Pl=島|Perkebunan=農園|Perkalongan=プカロンガン|Wonopringgo=ウォノプリンゴ|Telaga=トゥラガ|Tebet=テベット|Legok=レゴック|Leles=レレス|Menes=メネス|Sepanjang=スパンジャン|Sengon=センゴン|Serdang=スルダン|Roxy=ロクシー|Kemayoran=クマヨラン'''.replace('\n','').split('|'))
ID={**{k:v for k,v in {'JK':''}.items() if v}}
FN=dict(x.split('=') for x in '''Madu Candhya=マドゥ・チャンディヤ|Dukuh Atas Bank Syariah Indonesia=ドゥク・アタス|Dukuh Atas BNI=ドゥク・アタス|Bundaran HI Bank Jakarta=ブンダランHI|Lebak Bulus Bank Syariah Indonesia=ルバック・ブルス|Fatmawati Indomaret=ファトマワティ|Cipete Raya TUKU=チペテ・ラヤ|Blok A VISA=ブロックA|Blok M BCA=ブロックM|ASEAN Headquarters=ASEAN本部|Senayan Mastercard=スナヤン|Istora Mandiri=イストラ|Setiabudi Astra=スティアブディ|BNI City=BNIシティ|Boulevard Utara Summarecon Mall=ブールバード北|Tegalluar Summarecon=テガルアール|Garuda Dempo=ガルーダ・デンポ|Jakarta International Stadium=ジャカルタ国際スタジアム|Adi Soemarmo=アディスマルモ空港|Kualanamu=クアラナム空港|Bandara Internasional Minangkabau=ミナンカバウ国際空港|Yogyakarta International Airport=ジョグジャカルタ国際空港|Bandara Soekarno Hatta=スカルノ・ハッタ空港|Bandara=空港|Stasiun Kereta Api Bandara=空港鉄道駅|Stasiun Trem Gamplong Studio=ガンプロン・スタジオ|DJKA=DJKA（鉄道総局）|RSUD=RSUD（病院）|Kampung Bandan=カンプン・バンダン|Metland Telagamurni=メトランド・トゥラガムルニ|Eks Stasiun Beran=旧ブラン|Eks Halte Mlati=旧ムラティ停留所|Former Eastern Purwokerto Railway Station=旧プルウォクルト東|Stasiun Banyuwangi Lama=旧バニュワンギ|Simpang Padang Tarab (Eks)=旧シンパン・パダンタラブ|Depo Lokomotif Cipinang=チピナン機関区|Kleine Boom=クライネ・ボーム|Sea World=シー・ワールド|Ijo=イジョ|Solo Balapan=ソロ・バラパン|Universitas Indonesia=インドネシア大学|Universitas Pancasila=パンチャシラ大学|ex Pondok Leungsir=旧ポンドック・ルンシル|Jakarta Kota=ジャカルタ・コタ|Muaro=ムアロ|Kota Padang=コタ・パダン'''.replace('\n','').split('|'))
YZ={**YI,**M2.I0('bl:ブ+l gl:グ+l pl:プ+l sl:ス+l sr:ス+r gr:グ+r cl:チ+l ml:ム+l mr:ム+r st:ス+t sw:ス+w dh:d wl:ウ+l wr:ウ+r dr:ドゥ+r jr:ジュ+r')}
def ik(k,join='・'):
    k=k.strip()
    if k in FN: return FN[k]
    k=re.sub(r"\s*\(.*?\)|['’]",'',k);o=[]
    k=re.sub('oe','u',k);k=re.sub('Tj','C',k);k=re.sub('tj','c',k);k=re.sub('Dj','J',k);k=re.sub('dj','j',k)
    for w in re.split(r'[\s\-]+',k):
        if not w: continue
        if w in IX: x=IX[w]
        elif re.fullmatch(r'[A-Z\d]+',w): x=w
        else:
            z=re.sub(r'^ng(?=[aeiou])','g',re.sub('kh','k',w.lower()))
            z=re.sub(r'^((?:[kgpstbcd][lr]|[bcdgjklmnprst]))e(?=[^aeiou])(?=.*[aeiou])',r'\1u',z)   # 語の最初の弱い e はウの段
            x=rom(z,YZ,{**YV,'eu':('u',''),'uu':('u','ー')},{**YF,'nk':'ンク'})
            if x is None: x=rom(re.sub(r'([bdgkpst])([lrw])','\\1u\\2',z),YZ,YV,YF)   # 子音が3つ続くもの
            if x: x=re.sub('ッ([クプ])(?=[ァ-ヶ])',r'\1',re.sub('ット(?=[ァ-ヶ])','ト',x)).replace('スシ','ッシ')
        if x is None: return None
        if x: o.append(x)
    s=join.join(o);s=re.sub('・(?=[0-9]|港)','',s).replace('LRT・','').replace('ムマ','ンマ');s=re.sub('・(旧|西|東|北|南)(?=・|$)',r'\1',s);s=re.sub('^旧・','旧',s)
    return re.sub('ム(?=[バビブベボパピプペポ])','ン',re.sub('(^|[・〜])ック',r'\1ク',s))
IW=WP('Rail transport in Indonesia','Rail_transport_in_Indonesia');HI=WP('History of rail transport in Indonesia','History_of_rail_transport_in_Indonesia')
NA=W('インドネシアの廃線の一覧','https://p2k.stekom.ac.id/ensiklopedia/Daftar_jalur_kereta_api_nonaktif_di_Indonesia');RA=W('Bisnis.com（復活させる13の線・2025年9月）','https://ekonomi.bisnis.com/read/20250930/98/1916069/daftar-13-jalur-kereta-yang-akan-direaktivasi-djka-kemenhub');KU=W('Kumparan（廃線の復活の計画）','https://kumparan.com/kumparanbisnis/pemerintah-mau-aktifkan-lagi-jalur-ka-yang-mati-salah-satunya-semarang-rembang-25y2ZNzauk2')
RE='国の計画で、復活させたい線の1つに入っています。'
JK='Jalur [Kk](?:ereta [Aa]pi|A) '
T=[('Kereta Cepat Jakarta–Bandung|Jalur Kereta Cepat.*','ジャカルタ〜バンドン高速鉄道「ウーシュ（Whoosh）」','#c0232c','東南アジアで最初の本格的な高速鉄道です。ジャカルタのハリムからバンドンの近くのテガルアールまでの約142kmを、最高時速350kmで走ります。中国の技術とお金で造られ、2023年10月に営業を始めました。',[IW,FA],'東のスラバヤまで延ばす計画がありますが、造るときの借金の問題で遅れています。'),
(JK+'Bogor–Padalarang.*|'+JK+'Padalarang.Kasugihan','ボゴール〜バンドン〜カスギハン線','#1f6e5a','ボゴールからスカブミ、チアンジュル、バンドン、タシクマラヤを通って南の海の側のカスギハンへ向かう山の線です。1880年代から1894年にかけて造られました。1882年完成のランペガン・トンネルや、深い谷をこえる鉄橋があります。',[IW]),
(JK+'Jakarta Kota–Cikampek.*|'+JK+'Jakarta-Cikampek','ジャカルタ・コタ〜チカンペック〜パダララン線','#1a4a9a','ジャカルタから東へ、ブカシ、カラワン、チカンペックを通り、南へ曲がって山を登りバンドンの方へ向かう幹線です。チカンペックから先は1906年に開業しました。谷をまたぐ大きな鉄橋と、国でいちばん長い鉄道トンネルの1つのササクサアット・トンネルがあります。',[IW]),
(JK+'Cikampek–Cirebon–Kroya|'+JK+'Prupuk.*|'+JK+'Prupuk-Kroya.*','チカンペック〜チレボン〜クロヤ線','#8a3a8a','チカンペックから、港町のチレボンを通り、南へ曲がってプルウォクルト、クロヤへ向かう幹線です。1910年代に、ジャカルタとジョグジャカルタを近い道で結ぶために造られました。',[IW]),
(JK+'Semarang–Cirebon|'+JK+'Tegal–Semarang.*|Jalur Trem Semarang–Cirebon','スマラン〜チレボン線（北の海岸線）','#2a7ab0','ジャワ海の岸に近い所を、テガル、プカロンガンを通って走る線です。1890年代に、サトウキビや人を運ぶ蒸気の軌道として始まり、のちに幹線に造り直されました。',[IW]),
(JK+'Gundih–Gambringan.*|'+JK+'Brumbung–Gambringan|Trase Lama.*Gambringan.*','スマラン〜ガンブリンガン〜スラバヤ・パサールトゥリ線','#2a5ab0','スマランの近くから東へ、チェプ、ボジョネゴロを通ってスラバヤのパサールトゥリ駅へ向かう、北回りの幹線です。',[IW]),
(JK+'Semarang–Yogyakarta|'+JK+'Samarang–Tanggung|'+JK+'Gundih–Solo Balapan|1890 Diversion Line','スマラン〜ソロ〜ジョグジャカルタ線（インドネシアで最初の鉄道）','#a02a2a','1864年6月にスマランで工事が始まり、1867年8月10日にスマラン〜タングンの約25kmが開業した、インドネシアで最初の鉄道です。1872〜73年に、王宮のある古い都のソロとジョグジャカルタまで通じました。',[IW,HI]),
(JK+'Solo Balapan–Wonokromo','ソロ〜マディウン〜スラバヤ線','#b0702a','ソロから、鉄道の車両の工場があるマディウン、クルトソノ、モジョクルトを通って、スラバヤのウォノクロモへ向かう南回りの幹線です。',[IW]),
(JK+'Cilacap–Yogyakarta|'+JK+'Cilacap–Maos|Trase Lama Jalur Kereta Api Kroya–Kutoarjo','チラチャップ〜クロヤ〜ジョグジャカルタ線','#2a8a4a','南の海の港チラチャップから、クロヤ、クトアルジョを通ってジョグジャカルタへ向かう線です。1887年に開業しました。',[IW]),
(JK+'Surabaya–Bangil–Kalisat','スラバヤ〜バンギル〜カリサット線','#3a7a5a','スラバヤから東へ、パスルアン、プロボリンゴ、ジュンブルを通る線です。スラバヤ〜パスルアンは1878年に開業した、オランダ領東インドの国鉄（SS）の最初の線です。',[IW]),
(JK+'Kalisat–Ketapang','カリサット〜クタパン線（バニュワンギ方面）','#3a7a5a','ジュンブルの東のカリサットから、山をこえて、バリ島へ渡る船が出るクタパンへ向かう線です。ムラワン・トンネルのある山の区間の景色が知られています。1903年ごろに開業しました。',[IW]),
('Bangil–Kertosono railway|Trase Lama Jalur Kereta Api Kertosono-Bangil','バンギル〜マラン〜ブリタル〜クルトソノ線','#7a5a2a','バンギルから、高原の街マラン、ブリタル、クディリをまわってクルトソノへ向かう線です。1879年にマランまで開業しました。',[IW]),
(JK+'Tanah Abang.Merak.*|.*Tanah Abang - Rangkasbitung|Jaur Kereta Api Stasiun Merak Lama|'+JK+'Stasiun Merak Lama','タナアバン〜ランカスビトゥン〜ムラク線','#5a9a2a','ジャカルタのタナアバンから西へ、ランカスビトゥン、セランを通って、スマトラ島へ渡る船が出るムラクへ向かう線です。1900年前後に造られました。ランカスビトゥンまでは通勤電車が走ります。',[IW]),
(JK+'Jakarta Kota–Bogor','ジャカルタ・コタ〜ボゴール線','#d0342c','ジャカルタの古い街のコタから、ガンビル、マンガライ、デポックを通って、植物園のあるボゴールへ向かう線です。1873年に開業しました。日本から来た中古の通勤電車がたくさん走っています。',[IW]),
(JK+'Duri–Tangerang','ドゥリ〜タンゲラン線','#8a5a2a','ジャカルタの西のタンゲランへ向かう通勤線です。スカルノ・ハッタ空港への電車も途中まで通ります。1899年に開業しました。',[IW]),
('Jalur Kereta Api Bandara Soekarno-Hatta','スカルノ・ハッタ空港線（ジャカルタ）','#2a9a9a','ジャカルタの国際空港へ行く線です。2018年1月に開業しました。',[IW]),
(JK+'(Jakarta Kota–Tanjung Priuk|Tanjung Priuk–Kemayoran)','タンジュンプリオク線（ジャカルタ）','#e0609a','ジャカルタの港タンジュンプリオクへ向かう線です。1925年に、オランダ領東インドで最初の電車が、タンジュンプリオク〜ジャティネガラを走り始めました。',[IW]),
(JK+'(Kampung Bandan–Angke–Duri|Duri–Tanah Abang|Tanah Abang–Manggarai|Manggarai.Jatinegara)','ジャカルタの環状の線（ドゥリ・タナアバン・マンガライ・ジャティネガラ）','#d9a000','ジャカルタの真ん中をまわる通勤線の、西と南の側です。日本から来た中古の電車がたくさん走ってきました。',[IW]),
(JK+'Citayam.Nambo','チタヤム〜ナンボ線','#d0342c','ボゴール線のチタヤムから分かれて、セメント工場のあるナンボへ向かう支線です。2015年に旅客列車が復活しました。'),
('Bekasi Line.*|Cibubur Line.*|LRT Jabodebek','LRTジャボデベック（ジャカルタ近郊）','#1a7a3a','ジャカルタの中心のドゥクアタスから、東のブカシ方面と、南のチブブール方面へ走る、運転士のいない高架の電車です。2023年8月28日に開業しました。車両はインドネシア製です。',[IW,WP('Cibubur Line','Cibubur_Line')],'チブブールからボゴールへ延ばす計画があります。'),
('Lin Selatan.*|LRT Jakarta.*','LRTジャカルタ（クラパガディン〜マンガライ）','#d0342c','ジャカルタの東を走る小さな高架の電車です。2019年12月に開業しました。2026年9月16日に、ベロドロームから通勤電車の乗りかえの中心マンガライまで延びました。',[FU,W('mapa-metro（ジャカルタLRT）','https://mapa-metro.com/en/indonesia/jakarta/jakarta-lrt-map.htm')]),
('North-South Line.*|MRT North-South Line.*|MRT Jakarta Jalur Utara-Selatan','MRTジャカルタ南北線','#0a5a9a','日本の援助と技術で造られた、インドネシアで最初の地下鉄です。2019年3月24日に、ルバックブルス〜ブンダランHIが開業しました。',[FU,IW],'北へ延ばす工事が進んでいます。モナスまでが2027年末、古い街のコタまでが2029年末の開業をめざしています。'),
('MRT Jakarta Jalur Timur-Barat','MRTジャカルタ東西線（計画）','#e07a1a','ジャカルタを東西につらぬく計画の線です。日本の援助で進められています。',[IW]),
('LRT Palembang.*','LRTパレンバン（南スマトラ）','#b0302a','インドネシアで最初のLRTです。2018年の夏、アジア競技大会に合わせて、空港とジャカバリンの競技場を結んで開業しました。',[IW]),
('Kalayang.*','スカルノ・ハッタ空港の中の電車（カラヤン）','#6a8aa0','空港のターミナルの間を走る、自動運転の電車です。2017年に走り始めました。'),
('Jalur kereta api Trans-Sulawesi|'+JK+'Labakkang–Mangilu|Percabangan menuju Pelabuhan Makassar','トランス・スラウェシ鉄道（マカッサル〜パレパレ）','#2a6a8a','スラウェシ島の南で、マカッサルの近くから、マロス、バルを通って北のパレパレへ向かう新しい線です。ジャワやスマトラとちがい、線路の幅は日本の新幹線と同じ1,435mmです。2022年11月から一部で列車が走っています。',[WP('Trans-Sulawesi Railway','Trans-Sulawesi_Railway'),IW],'マカッサルの街とパレパレまでの残りを造り、将来は島の北のマナドまで延ばす計画です。'),
('Jalur kereta api Pasarbutung–Takalar','マカッサル〜タカラール軌道','#7a5a3a','スラウェシ島で最初の鉄道です。1922年に開業し、利用が少なくて1930年に廃止されました。',[IW]),
# スマトラ
(JK+'Lhokseumawe-Bireuen|Krueng Geukueh.*','アチェの新しい線（チュット・ムティア号）','#2a8a5a','スマトラ島の北の端のアチェ州で、昔の軌道に代えて造られた、線路の幅1,435mmの新しい線です。ほかの線とはつながっていません。',[IW]),
('Segmen (?!Besitang).*','アチェ軌道（バンダアチェ〜ランサ〜ブシタン）','#8a4a2a','スマトラ島の北の端のバンダアチェから、東の海ぞいをランサ、ブシタンへ向かった、線路の幅75cm、長さ約500kmの軌道です。1870年代に、オランダ軍がアチェ戦争の物を運ぶために造り始めました。1970年代から順に廃止されました。',[IW]),
(JK+'(Medan–Tebing Tinggi|Tebing Tinggi–Kisaran|Kisaran–Rantau Prapat|Medan.Besitang|Belawan–Medan|Pangkalan Brandan-Besitang)|Segmen Besitang–Pangkalan Susu|Trase Jalur KA Pangkalanbrandan.*','北スマトラの幹線（ブシタン〜メダン〜ランタウプラパット）','#1f5a9a','スマトラ島でいちばん大きな街メダンのまわりの線です。オランダのデリ鉄道会社が、タバコやゴム、油ヤシの農園のために1886年から造りました。',[IW],'アチェや南のリアウへつなぐ、トランス・スマトラ鉄道の工事と計画があります。'),
(JK+'Rantau Prapat–Kotapinang','ランタウプラパット〜コタピナン線（建設中）','#1f5a9a','北スマトラの線を南へ延ばす、トランス・スマトラ鉄道の区間です。'),
(JK+'Tebing Tinggi–Siantar','トゥビンティンギ〜シアンタル線','#5a7a2a','トバ湖へ行く途中の街プマタンシアンタルへ向かう支線です。',[IW]),
(JK+'(Pulau Aie–Padang Panjang|Bukit Putus–Padang|Lubuk Alung–Padang Panjang|Lubuk Alung–Naras|Bandara Internasional Minangkabau)','西スマトラの線（パダン〜ルブックアルン〜ナラス）','#a0502a','西スマトラのパダンから、海ぞいのパリアマン、ナラスや、空港へ向かう線です。山の側のカユタナム〜パダンパンジャンは、滝のそばを歯車の線路で登るアナイ谷の区間で、いまは列車が走っていません。',[IW]),
(JK+'Padang Panjang.Sawahlunto','パダンパンジャン〜サワルント線（歯車の山の鉄道）','#8a3a1a','サワルントの炭鉱の石炭を港へ運ぶために、1890年代に造られた線です。一部は歯車の線路です。炭鉱が終わり、2000年代の初めに列車が止まりました。サワルントの炭鉱と鉄道は、2019年に世界遺産になりました。',[IW]),
(JK+'Padang Panjang.Payakumbuh.Limbanang','パダンパンジャン〜ブキッティンギ〜リンバナン線','#6a4a8a','高原の街ブキッティンギ、パヤクンブを通ってリンバナンへ向かった線です。歯車の線路の区間がありました。1970年代までに廃止されました。',[NA]),
(JK+'Bukit Putus–Indarung','ブキットプトゥス〜インダルン線（セメント）','#6a6a7a','パダンのセメント工場へ行く貨物線です。'),
(JK+'Muaro Kalaban.*','プカンバル鉄道（ムアロ〜プカンバル・日本軍の「死の鉄道」）','#8a2a2a','第二次世界大戦のとき、日本軍がスマトラ島の真ん中のジャングルに造った、約220kmの鉄道です。連合軍の捕虜と、ジャワ島などから集められた「ロームシャ」が働かされ、数万人が亡くなったとされます。1945年8月15日、戦争が終わった日にほぼ完成し、すぐに使われなくなりました。',[WP('Pekanbaru Railway','Pakan_Baroe_Railway')]),
(JK+'(Kertapati–Prabumulih|Panjang.Prabumulih|Kilometertiga–Tarahan)|Jalur Percabangan (Simpang-)?Indralaya','南スマトラ線（パレンバン〜プラブムリ〜ランプン）','#2a4a8a','パレンバンのクルタパティから、プラブムリ、バトゥラジャを通って、島の南の端のランプンの港へ向かう線です。1914年から1927年にかけて造られました。山の炭鉱から港へ、60両もつながった長い石炭列車が走ります。',[IW]),
(JK+'(Lubuk Linggau–Prabumulih|Muara Enim–Tanjung Enim)','プラブムリ〜ルブックリンガウ線・タンジュンエニム支線','#4a6a3a','プラブムリから西へ、ムアラエニム、ラハットを通ってルブックリンガウへ向かう線と、大きな炭鉱のあるタンジュンエニムへの支線です。',[IW]),
('Ex MMS Gold Mining Rail.*','ルボンタンダイ金山鉄道（モレック）','#a0803a','ブンクル州の山の中の金山の村ルボンタンダイへ行く、線路の幅60cmの小さな鉄道です。オランダの時代に造られ、1948年に村の人が復活させました。いまも「モレック」という小さな車両が、村の人を運びます。',[IW]),
# ジャワの支線・廃線
(JK+'Cibatu.Cikajang','チバトゥ〜ガルット〜チカジャン線','#6a7a2a','チバトゥから、火山に囲まれたガルットへ向かう線です。1889年に開業し、1983年に廃止されましたが、ガルットまでが2022年3月に復活しました。ガルットの先の、標高1,246mのチカジャン駅は、インドネシアの鉄道でいちばん高い駅でした。',[IW]),
(JK+'Banjar.Cijulang','バンジャル〜チジュラン線（廃線）','#2a7a9a','バンジャルから、海のリゾートのパンガンダランを通ってチジュランへ向かった、約83kmの線です。1910〜20年代に開業し、1980年代の初めに廃止されました。長さ約1,116mのウィルヘルミナ・トンネルと、高い鉄橋が残っています。',[RA,W('detik（廃線の長さ・2017年）','https://finance.detik.com/berita-ekonomi-bisnis/3501896/rencana-hidupkan-1600-km-rel-mati-di-jawa')],None,None),
(JK+'(Bandung|Cikudapateuh)–Ciwidey','バンドン〜チウィデイ線','#7a5a8a','バンドンから南の高原のチウィデイへ、茶やゴムを運んだ線です。1920年代に開業しました。1972年に大きな脱線事故があり、1982年ごろに廃止されました。',[W('JawaPos（西ジャワの復活の計画）','https://www.jawapos.com/berita-daerah/2504150361/dedi-mulyadi-akan-hidupkan-lagi-kereta-api-lokal-di-jawa-barat-ini-daftar-rutenya-ada-bandung-ciwidey-yang-legendaris')]),
(JK+'Dayeuhkolot–Majalaya','ダユーコロット〜マジャラヤ線','#8a7a5a','バンドンの南の、織物の町マジャラヤへ向かった支線です。1922年に開業し、第二次世界大戦のとき、日本軍がレールを外したとされます。',[NA]),
(JK+'Rancaekek–Tanjungsari','ランチャエケック〜タンジュンサリ線','#8a5a6a','バンドンの東から、タンジュンサリへ向かった線です。1921年に開業し、第二次世界大戦のとき、日本軍がレールを外したとされます。大学の近くに、高い石の橋が残っています。',[NA,KU]),
(JK+'Rangkasbitung–Labuan','ランカスビトゥン〜ラブアン線','#4a7a5a','ランカスビトゥンから、パンデグランを通って西の海の町ラブアンへ向かった56kmの線です。1906年に開業し、1980年代に廃止されました。',[W('detik（廃線の長さ・2017年）','https://finance.detik.com/berita-ekonomi-bisnis/3501896/rencana-hidupkan-1600-km-rel-mati-di-jawa')]),
(JK+'Saketi–Bayah','サクティ〜バヤ線（日本軍の石炭の鉄道）','#8a2a4a','第二次世界大戦のとき、日本軍が、南の海に近いバヤの石炭を運ぶために造った約90kmの線です。1942年に工事を始め、1944年に開業しました。ジャワ島の各地から集められた「ロームシャ」がたくさん亡くなりました。戦後まもなく使われなくなりました。',[W('detik（廃線の長さ・2017年）','https://finance.detik.com/berita-ekonomi-bisnis/3501896/rencana-hidupkan-1600-km-rel-mati-di-jawa')]),
(JK+'Krenceng–Anyerkidul','クルンチェン〜アニェルキドゥル線','#5a6a8a','チレゴンの近くから、西の海の製鉄所やアニェルの方へ向かった線です。製鉄所の側は貨物列車が使います。',[NA]),
(JK+'Cirebon-Kadipaten','チレボン〜カディパテン線','#9a6a3a','チレボンから西へ、製糖工場のあるカディパテンへ向かった47kmの軌道の線です。',[KU]),
('Jalur Trem Jatibarang–(Indramayu|Karangampel)','ジャティバラン〜インドラマユ・カランアンペル軌道','#4a8a9a','幹線のジャティバランから、海に近いインドラマユと、カランアンペルへ向かった2つの軌道です。',[NA]),
(JK+'Purwokerto–Wonosobo|Jalur Trem Maos–Purwokerto Timur|'+JK+'Banjarsari–Purbalingga','スラユ谷の軌道（マオス〜プルウォクルト〜ウォノソボ）','#7a8a2a','セラユ川の谷を、マオスからプルウォクルト、バンジャルヌガラを通って、高原の町ウォノソボへ登った軌道です。1890年代から1917年にかけて造られ、1970年代の終わりに廃止されました。',[KU]),
(JK+'Kedungjati–Ambarawa–Secang','クドゥンジャティ〜アンバラワ〜スチャン線（アンバラワ鉄道博物館）','#2a6a3a','クドゥンジャティから、軍隊の町アンバラワを通ってスチャンへ向かった線です。1873年にアンバラワまで開業し、1976年に廃止されました。アンバラワ駅は鉄道博物館になり、蒸気機関車などの観光列車が、湖ぞいのトゥンタンや、歯車の線路の山の駅ブドノの方へ走ります。',[W('Tirto（廃線の歴史）','https://tirto.id/jalur-jalur-mati-kereta-api-bNz4'),WP('Kedungjati railway station','Kedungjati_railway_station')]),
(JK+'(Yogyakarta–Secang|Secang–Parakan)','ジョグジャカルタ〜マゲラン〜パラカン線','#a0602a','ジョグジャカルタから、マゲランの街の中を通ってスチャンへ、さらにタバコの産地のトゥマングン、パラカンへ向かった線です。ボロブドゥール遺跡の近くを通りました。1970年代に廃止されました。',[NA]),
(JK+'Yogyakarta–Palbapang–Sewugalur|'+JK+'Yogyakarta–Palbapang–Sewugalur?|'+JK+'Yogyakarta.Palbapang.*|Jalur kereta api Ngabean–Pundong','ジョグジャカルタの南の線（パルバパン・スウガルル・プンドン）','#6a8a5a','ジョグジャカルタから南へ、砂糖の工場が並ぶバントゥルの方へ向かった線です。一部は第二次世界大戦のとき日本軍がレールを外し、残りも1970年代までに廃止されました。',[NA]),
('Jalur Trem (Jurnatan–Rembang|Demak–Purwodadi–Blora|Rembang–Blora–Cepu|Purwodadi–Gundih|Kradenan–Wirosari)|Jalur trem Kudus–Mayong–Pecangaan|Jalur Trem Mayong.*','スマラン〜ジュワナ軌道の線（スマラン・ドゥマック・レンバン・ブロラ）','#8a6a1a','オランダの会社（スマラン・ジュワナ蒸気軌道、SJS）が、スマランから東の、ドゥマック、クドゥス、レンバン、ブロラの方へ広げた軌道です。1880年代から造られ、チーク材や砂糖、人を運びました。1980年代の後半までに廃止されました。',[NA,KU],'スマラン〜レンバンは、復活させたい線の1つに入っています。'),
(JK+'Rembang–Bojonegoro','レンバン〜ジャティロゴ〜ボジョネゴロ線','#7a6a8a','北の海のレンバンから、ジャティロゴを通ってボジョネゴロへ向かった線です。',[NA]),
('Jalur Trem Madiun–Slahung|Jalur Trem Ponorogo–Badegan','マディウン〜ポノロゴ〜スラフン軌道','#a04a6a','マディウンから南へ、伝統の踊りで知られるポノロゴを通ってスラフンへ向かった軌道です。1907年ごろに開業し、1980年代に廃止されました。',[KU]),
(JK+'(Kwanyar - Kalianget|Kamalpier - Bangkalan - Kwanyar|Kamalpier - Kwanyar|Telang - Kwanyar)','マドゥラ島の軌道（カマル〜カリアングット）','#2a8a8a','スラバヤの向かいのマドゥラ島を、西のカマルの港から、東のカリアングットの港まで横切った軌道です。1900年前後に造られ、島の塩を運びました。1980年代に廃止されました。',[NA]),
(JK+'Kalisat–Panarukan|'+JK+'Situbondo–Panji','カリサット〜ボンドウォソ〜パナルカン線','#5a5a9a','カリサットから、ボンドウォソ、シトゥボンドを通って、タバコや砂糖を船に積む港のパナルカンへ向かった線です。1897年に開業し、2004年ごろに列車が止まりました。ボンドウォソ駅は鉄道の博物館になっています。',[NA]),
('Jalur Trem (Malang.*|Kepanjen–Gondanglegi|Blimbing–Tumpang|Gondanglegi–Dampit|Sedayu–Turen)','マランの蒸気軌道（MS）','#8a7a2a','高原の街マランのまわりの、ディノヨ、トゥンパン、ダンピットなどへ走った軌道です。コーヒーや砂糖を運びました。',[NA]),
('Jalur Trem (Jombang–Kediri|Pare.*|Pulorejo–Kandangan|Kediri–Wates|Gurah–Kawarasan|Brenggolo–Plosoklaten)|'+JK+'Papar–Pare|Jalan Pare','クディリの蒸気軌道（KSM・ジョンバン〜パレ〜クディリ）','#6a5a3a','クディリ、パレ、ジョンバンのまわりの、製糖工場や町を結んだ軌道です。',[NA]),
('Jalur Trem (Krian–Ploso|Gemekan–Ngoro|Mojokerto.*)|'+JK+'.*Japanan.*|.*KA .*Japanan.*','モジョクルトの蒸気軌道（OJS・クリアン〜プロソ〜ゴロ〜ジャパナン）','#4a6a8a','モジョクルトのまわりの、製糖工場や町を結んだ、東ジャワ蒸気軌道（OJS）の線です。',[NA]),
('Jalur Trem Uap Surabaya','スラバヤの路面電車','#a03a3a','1889年に蒸気で始まり、1923年から電車も走った、スラバヤの軌道の跡です。1970年代までになくなりました。',[NA]),
(JK+'(Klakah–Lumajang–Pasirian|Lumajang–Balung|Rambipuji–Balung)|Jalur Trem Balung–Ambulu','ルマジャン〜パシリアン・バルン・アンブル線','#3a8a6a','クラカから、ルマジャンを通ってパシリアンへ、また東のバルンやアンブルへ向かった線です。',[NA]),
('Bekas Jalur Rel (Rogojampi-Benculuk|KA Kabat-Banyuwangi)|Bekas rel Kabat-Banyuwangi|Jalur Trem Rogojampi.*','ロゴジャンピ〜ブンチュルック線・旧バニュワンギ線','#7a4a5a','ジャワ島の東の端で、ロゴジャンピから南のブンチュルックへ向かった線と、いまの線に変わる前の、バニュワンギの街の駅へ向かった線です。',[NA]),
('Bekas Jalur Rel Lori Perhutani.*|Cepu .*|Percabangan Perhutani Cepu|Perhutani.*','チェプの森林鉄道','#5a7a3a','チーク材の産地チェプの森から、木を運んだ鉄道です。古い蒸気機関車が残り、一部で観光列車が走ります。',[IW]),
(JK+'Kutoarjo.Purworejo','クトアルジョ〜プルウォレジョ線','#7a7a5a','クトアルジョから、プルウォレジョの町へ向かった短い支線です。',[NA]),
(JK+'(Purwosari–Wonogiri|Wonogiri–Baturetno)','ソロ〜ウォノギリ〜バトゥルトノ線','#9a5a2a','ソロのプルウォサリから、街の大通りの真ん中を通って、南のウォノギリへ向かう線です。先のバトゥルトノへの区間は、ガジャムンクル・ダムの湖に沈み、1970年代に廃止されました。',[NA]),
('.*Boyolali.*','ソロ〜ボヨラリ軌道','#8a5a8a','1892年に馬が引く軌道としてソロで始まり、のちに蒸気でボヨラリへ走った線です。',[IW]),
(JK+'Babat.Merakurak|'+JK+'Merakurak . Babat|'+JK+'Tuban.*','ババット〜トゥバン〜ムラクラック線','#3a5a7a','ババットから、海の古い町トゥバンへ向かった線です。',[NA]),
('Jalur Trem Babat–Jombang','ババット〜ジョンバン軌道','#6a3a3a','ババットから南へ、山をこえてジョンバンへ向かった軌道です。第二次世界大戦のころに一部がなくなり、残りも1980年代の初めまでに廃止されました。',[NA]),
(JK+'Bandara Adisumarmo','ソロ空港線（アディスマルモ）','#2a9a9a','ソロ・バラパン駅と空港を結ぶ線です。2019年12月に開業しました。'),
(JK+'Bandara Internasional Yogyakarta','ジョグジャカルタ国際空港線','#2a9a9a','街から西へ約40km離れた、海に近い新しい国際空港へ行く線です。2021年に開業しました。'),
(JK+'Bandara Internasional Kualanamu','クアラナム空港線（メダン）','#2a9a9a','メダンの国際空港へ行く線です。2013年7月に開業した、インドネシアで最初の空港鉄道です。',[IW]),
(JK+'Tegal–Prupuk','テガル〜プルプック線','#4a8a5a','北の海岸のテガルと、内陸のプルプックを結ぶ線です。'),
(JK+'Sidoarjo–Tarik','シドアルジョ〜タリク線','#7a5a4a','スラバヤの南をまわる近道の線です。戦争のころに外されましたが、一部が直されました。',[KU]),
(JK+'(Surabaya .*|Kalimas–Sidotopo)|Sepur Simpang Kalimas.*|Shortcut Surabaya.*|'+JK+'Segitiga Mesigit','スラバヤの街の中の線・港の線','#7a8090','スラバヤの駅どうしや、カリマスの港、車両の基地を結ぶ線です。'),
(JK+'Kandangan.*|'+JK+'(Pertokimia|Petrokimia).*|Jalur Kereta Petrokimia.*|'+JK+'Cligir.*|'+JK+'Babakanjawa.*|Percabangan ke Lapangan Udara.*','カンダンガン〜グルシック線','#5a5a6a','スラバヤの西の、肥料やセメントの工場のある港町グルシックへ向かう線です。昔はスマリの方まで続いていました。',[NA]),
('Jalur Trem (Cikampek–Cilamaya|Karawang–Rengasdengklok)|Jalur trem segmen.*','カラワンの軌道（ワダス〜チラマヤ・レンガスデンクロック）','#8a6a5a','ジャカルタの東の米どころの、カラワンやチカンペックから海の方へ向かった、線路の幅60cmの軌道です。',[NA]),
(JK+'Binjai–Kuala|'+JK+'Medan–Batu|'+JK+'Lubuk Pakam–Bangung Purba|Jalur Simpang Dolok Ilir|Rel bekas Tanjungbalai.*','デリ鉄道の支線（北スマトラの廃線）','#7a4a3a','メダンのまわりの農園や町へ向かった、デリ鉄道の支線の跡です。',[NA]),
(JK+'Tanjung Prio.k?-Cikarang|'+JK+'Linkar Timur.*','ジャカルタの貨物の計画線（チカラン方面）','#7a7a8a','ジャカルタの東の工業地帯と港を結ぶ計画の線です。'),
('Jalur Dwiganda.*','ブカシ〜チカラン複々線（計画）','#7a7a8a','通勤電車と長距離列車を分けるために、線路を4本に増やす区間です。'),
('Bali Railway Project','バリ島一周鉄道（計画）','#1a8a7a','いま鉄道のないバリ島を1周する構想です。',[IW]),
('Bali LRT','バリLRT・地下鉄（計画）','#1a8a7a','空港とリゾートのスミニャックの方を結ぶ計画です。2024年に始まりの式がありましたが、開業のめどは確かめられていません。',[IW]),
('Relokasi.*','シドアルジョ〜グヌンガンシル線（泥をよける計画線）','#8a8a5a','2006年から泥がふき出し続けているシドアルジョの現場をよけて、線路を移す計画です。'),
('Kereta Wisata Ancol|Jalur Trem Gamplong.*|Kereta Lori CIMTROP|Aeromovel.*|Indramayu Monorail|Inclinator|Jakarta Tram Display|Tram Rasuna.*|Test Track.*','観光用・試験用の小さな鉄道（インドネシア）','#8a7ab0','遊園地や公園、映画の撮影所などの、小さな鉄道をまとめたものです。'),
('Rencana Rel KA|Konstruksi Rel.*|Shortcut Cibungur.*|'+JK+'Cipatat–Sasaksaat|Terusan.*','そのほかの計画線（インドネシア）','#8a8a9a','登録されている短い計画線をまとめたものです。')]
SU='サトウキビを運んだ鉄道・トロッコの跡'
SB=[('西ジャワ',[104.6,-9,108.6,-5]),('中部ジャワ',[108.6,-9,111.3,-5]),('東ジャワ',[111.3,-9,116,-5])]
LO=r".*(?:PG|Pg|pg|[Ll]ori|Lorry|Lorr|[Dd]ecau|Pabrik Gula|Suikerfabriek|SF Padokan).*"
CE=r'(?!.*Perhutani|.*CIMTROP|Cepu|.*PLTA)'
D1=dict(name='製糖工場のサトウキビ鉄道（ジャワ）',color='#8a7a1a',text='畑から工場へサトウキビを運ぶ、線路の幅60〜70cmほどの小さな鉄道です。ジャワ島には昔たくさんありました。東ジャワのスンボロなどの工場の線が、使われている線として登録されています。')
RAW=[dict(name='ジャカルタの路面電車',operator='バタビア電気軌道',color='#a03a3a',status='abolished',text='1869年に馬が引く車で始まり、1881年に蒸気、1899年には電車が走りました。独立のあと、街の景色に合わないとして、1960年代の初めまでになくなりました。地図では、古い街のコタとカンプンムラユを結んだ線だけを描いています。線と駅の位置はおおよそです。',src=[IW],stations=[['パサールイカン（海の側）',[106.811,-6.126]],['コタ',[106.8145,-6.137]],['ハルモニ',[106.8205,-6.1655]],['パサールスネン',[106.844,-6.176]],['クラマット',[106.849,-6.19]],['マトラマン',[106.858,-6.207]],['カンプンムラユ',[106.866,-6.2245]]]),
dict(name='ジャカルタ〜スラバヤ高速鉄道（計画）',operator='',color='#c0232c',status='planned',text='ジャカルタ〜バンドン高速鉄道を、東のスラバヤまで延ばす計画です。ウーシュの借金の問題で遅れています。通る道は決まっていません。線と駅の位置はおおよそです。',src=[FA],stations=[['テガルアール（バンドン）',[107.716,-6.985]],['クルタジャティ',[108.16,-6.66]],['プルウォクルト',[109.23,-7.45]],['ジョグジャカルタ',[110.3,-7.83]],['ソロ',[110.82,-7.53]],['マディウン',[111.52,-7.62]],['スラバヤ',[112.72,-7.33]]]),
dict(name='バリクパパンの石油の鉄道',operator='',color='#6a5a4a',status='abolished',text='カリマンタン（ボルネオ島のインドネシア側）で最初の鉄道です。油田の町バリクパパンのまわりを走り、1950年に廃止されました。位置はおおよそで、線の形は分かっていません。',src=[IW],stations=[['バリクパパン',[116.81,-1.265]],['山の側',[116.85,-1.235]]])]
def auto(k):
    q=re.sub(r'^(Trase Lama |Eks |Ex |Bekas |Terusan )*','',k);tr='Trem' in q or 'trem' in q
    m=re.match(r'Jalur (?:Kereta [Aa]pi|kereta api|KA|Trem|trem|Ex|Rel KA) (.*)$',q)
    if not m: return None
    z=[x for x in re.split(r'\s*[–]\s*|\s+-\s+|(?<=[a-z])-(?=[A-Z])',m[1].replace(' (rencana)','')) if x]
    if len(z)<2: return None
    y=[ik(x) for x in z]
    return None if None in y else '〜'.join(y)+('軌道' if tr else '線')
def main():
    A=json.load(open(R+'regions/id.osm.json'));L={};S={};miss=[];ng=[];gen=[]
    PAL='#2a6a8a #8a5a2a #5a7a3a #7a4a7a #a0603a #3a6a5a #6a5a9a #8a7a3a'.split();tv={}
    for t in T: tv.setdefault(t[1],{a:b for a,b in zip(('name','color','text','src','future','status'),t[1:]) if b})
    for t,v in tv.items():
        if RA in v.get('src',[]) or KU in v.get('src',[]): v.setdefault('future',RE)
    ln={}
    for l in A: k=l.get('native') or l['name'];ln[k]=ln.get(k,0)+sum(M2.d(a,b)*111 for p in l['paths'] for a,b in zip(p['coords'],p['coords'][1:]))
    for l in A:
        k=l.get('native') or l['name']
        if '登録がない' not in l['name'] and not re.fullmatch(CE+LO,k):
            t=next((t for t in T if re.fullmatch(t[0],k)),None)
            if t: L[k]=tv[t[1]]
            else:
                n=auto(k) if ln[k]>=1.5 else None
                if n:
                    gen.append(n);tr=n.endswith('軌道');L[k]=dict(name=n,color=PAL[int(hashlib.sha1(n.encode()).hexdigest(),16)%8])
                    if l['status']=='abolished': L[k]['text']=('オランダの時代に各地に造られた、道ばたなどを走る簡単な鉄道（軌道）の1つとみられます。' if tr else '')+'OpenStreetMapに廃線として登録されています。使われた時期は、くわしく確かめられていません。';L[k]['src']=[NA]
                elif l['status']=='abolished' and not L.get(k): L[k]=dict(name='そのほかの短い廃線（インドネシア）',color='#8a7a5a',text='駅の構内や工場、港への短い線の跡をまとめたものです。')
                elif not L.get(k): L[k]=dict(name='工場・港・石炭の積みこみ所などへの短い線（インドネシア）',color='#8a96a0',text='工場、港、石炭の積みこみ所、車庫などへの短い線をまとめたものです。')
                if not n and ln[k]>4: miss.append((k,round(ln[k])))
        for b in l['branches']:
            for s in b['stations']:
                q=s.get('native') or s['name'];n=ik(q)
                if n: S[q]=dict(name=n)
                else: ng.append(q)
    for l in A:
        k=l.get('native') or l['name']
        if re.fullmatch(CE+LO,k): L[k]=dict(name=SU+'（ジャワの外）',color='#9a8a3a',text='農園などに敷かれた小さな鉄道の跡です。')
    sp=[dict(match=CE+LO,status=z,box=[95,-11,141,6],name=D1['name']) for z in('freight','active')];L[D1['name']]=D1
    for n,b in SB:
        z=f'{SU}（{n}）';sp.append(dict(match=CE+LO,status='abolished',box=b,name=z));L[z]=dict(name=z,color='#9a8a3a',text='製糖工場のまわりの畑などに敷かれた、線路の幅60〜70cmほどの小さな鉄道（ドコービル）の跡をまとめたものです。オランダの時代、ジャワ島は世界でも指折りの砂糖の産地で、工場ごとに長い線路がありました。')
    O=dict(script='en',native='現地の表記',clipShrink=0,lines=L,stations=S,drop=[],addRaw=RAW,split=sp)
    json.dump(O,open(R+'overrides/id.json','w'),ensure_ascii=False,indent=0)
    print('駅',len(S),'読めない',ng,'\n名前のない長い線',miss,'\n自動',gen);print(' / '.join(f"{k}={v['name']}" for k,v in list(S.items())[::3]))
if __name__=='__main__': main()
