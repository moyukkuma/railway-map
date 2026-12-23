"""ラオス・ミャンマー・マレーシア・シンガポールの日本語名の表。python3 tools/make_sea2_overrides.py la mm my sg で src/overrides/ に書き出す。
 WAY は「町の位置を順にたどる」線の表。線路の上の最短の道を探して見本の線を作り、localize.py の assign が、名前のない線をいちばん近い見本に割り当てる。"""
import json,re,sys,os,math,heapq
from make_sea_overrides import ROW,W,WP,V
R=os.path.dirname(os.path.abspath(__file__))+'/../src/'
# ---- 読み ----
def rom(s,I,VW,F):
    """つづり→カタカナ。I=子音, VW=母音（カナの段, 続き）, F=語の終わりの子音"""
    s=re.sub("[^a-z]",'',s.lower());o='';i=0
    while i<len(s):
        m=re.match('('+'|'.join(sorted(I,key=len,reverse=True))+')?('+'|'.join(sorted(VW,key=len,reverse=True))+')',s[i:])
        if not m: return None
        c,v=m[1] or '',VW[m[2]];r=I.get(c,('',''));i+=len(m[0]);a='aiueo'.index(v[0]);o+=r[1]+ROW[r[0]][a]+v[1]
        m=re.match('('+'|'.join(sorted(F,key=len,reverse=True))+')(?![aeiou])',s[i:])
        if m: o+=F[m[1]];i+=len(m[0])
    return o
I0=lambda t:{a:((b.split('+')+[''])[1],b.split('+')[0]) if '+' in b else (b,'') for a,b in (x.split(':') for x in t.split())}
ROW['sh']=['シャ','シ','シュ','シェ','ショ'];ROW['jj']=['ジャ','ジ','ジュ','ジェ','ジョ']
for a,b in(('py','ピ'),('my','ミ'),('by','ビ'),('ly','リ')): ROW[a]=[b+'ャ',b,b+'ュ',b+'ェ',b+'ョ']
MI=I0('ky:ch ch:ch gy:jj j:jj ngy:ン+jj yw:ユ+w thw:トゥ+w dw:ドゥ+w kwy:ク+w hng:ng sw:ス+w hsw:ス+w hl:ハ+l hm:フ+m hn:フ+n hp:p ht:t hs:s kh:k th:t ng:g ny:nh hny:nh kw:ク+w sw:ス+w shw:シュ+w kyw:チュ+w mw:ム+w hmw:フム+w tw:トゥ+w pw:プ+w nw:ヌ+w ngw:ング+w gw:グ+w hlw:フル+w hpw:プ+w khw:ク+w bw:ブ+w lw:ル+w sh:sh py:py phy:py hpy:py by:by my:my hmy:my hly:ly ly:ly zw:ズ+w ph:p k:k g:g t:t d:đ n:n b:b p:p m:m y:y r:r l:l w:w s:s z:z h:h v:v f:f')

MV={k:tuple(v.split('/')) for k,v in (x.split(':') for x in 'aung:a/ウン auk:a/ウッ aing:a/イン aik:a/イッ ain:e/イン eik:e/イッ ein:e/イン oke:o/ウッ one:o/ウン own:o/ウン ohn:o/ウン on:o/ウン ite:a/イッ ine:a/イン ar:a/ー ee:i/ー oo:u/ー oe:o/ー aw:o/ー ae:e/ー ay:e/ー ei:e/イ ai:a/イ ue:u/ー or:o/ー ou:o/ウ oi:o/イ a:a/ e:e/ i:i/ o:o/ u:u/'.split())}
MF={'ng':'ン','nt':'ン','ck':'ッ','nn':'ン','n':'ン','m':'ン','k':'ッ','t':'ッ','p':'ッ','s':'ッ','r':'ー','y':'イ','w':'ウ','l':'ル','h':''}
MX=dict(x.split('=') for x in '''Yangon Central=ヤンゴン中央|Mandalay=マンダレー|Bago=バゴー|Mawlamyine=モーラミャイン|Moke Ta Ma=モッタマ|Moke Ta Ma Old=モッタマ旧駅|Taungoo=タウングー|Ketumati=ケートゥマディ|Napyitaw Central=ネーピードー|Pyinmana=ピンマナー|Thazi=タージー|Pyay=ピイ|Pathein=パテイン|Hinthada=ヒンタダ|Myitkyina=ミッチーナー|Lashio=ラーショー|Pyin Oo Lwin=ピンウールウィン|Hsipaw=シーポー|Goke Hteik=ゴッテイク|Kyaukme=チャウメー|Sagaing=ザガイン|Shwe Bo=シュエボー|Monywa=モンユワ|Pakokku=パコック|Bagan=バガン|Magway=マグウェー|Meiktila=メイッティーラ|Myingyan=ミンジャン|Kalaw=カロー|Aungpan=アウンバン|Shwenyaung=シュエニャウン|Taung Gyi=タウンジー|Loikaw=ロイコー|Dawei=ダウェイ|Dawei Port=ダウェイ港|Ye=イェー|Thanbyuzayat=タンビュザヤ|Mudon=ムドン|Thaton=タトン|Kyaik Hto=チャイトー|Insein=インセイン|Pazundaung=パズンダウン|Mahlwagon=マルワゴン|Kalay=カレー|Gangaw=ガンゴー|Katha=カター|Na Bar=ナバー|Mohnyin=モーニン|Mokaung=モーガウン|Hopin=ホーピン|Pyawbwe=ピョーブエ|Yamethin=ヤメーティン|Kyaukse=チャウセー|Tatkon=タッコン|Pyuntaza=ピュンタザ|Letpandan=レッパダン|Thayarwady=ターヤーワディ|Taungdwingyi=タウンドゥインジー|Kyaukpadaung=チャウパダウン|Aung Lan=アウンラン|Thayetmyo=タイェッミョー|Minbu=ミンブー|Thilawa=ティラワ|Pagoda Road=パゴダ通り|Pyay Road=ピイ通り|Shan Road=シャン通り|Ahlone Road=アロン通り|Computer University=コンピューター大学|Dagon University=ダゴン大学|Industrial Zone- 1=工業地区1|Industrial Zone (Sehmu Zone)=工業地区|Hledan=フレーダン|Kamaryut=カマユッ|Mingaladon Zay=ミンガラドン市場|Magway Teachers Training College=マグウェー教員養成大学|Magway University of Medicine=マグウェー医科大学|Lawksawk=ロクソク|Mong Nai=モンナイ|Mongnai=モンナイ|Nansang=ナンサン|Kengtung=チャイントン|Amarapura=アマラプーラ|Tada-U=タダーウー|Paleik=パレイッ|Myo Haung=ミョーハウン|Thar Line_Yone Thar=ターラインヨンター|Bawdwin=ボードウィン|Tiger Camp=タイガーキャンプ|Namtu=ナムトゥ|Ponnagyun Train=ポンナージュン|Kyauktaw Train=チャウトー|Budalin=ブダリン|Ye-U=イェーウー|Daik-U=ダイウー|Khin U=キンウー|Bagayet=ベガイェ|Wuntho=ウントー|Kawlin=コーリン|Kanbalu=カンバルー|Naung gala=ナウンガラー|Old=旧駅|In Daw=インドー|Hanthawaddy=ハンタワディ|Nyaungdon=ニャウンドン|Yebyu=イェービュー|Kyaikto=チャイトー|Hsaik Hkawng=サイカウン|Nea Pul Gale=ネープーガレー|Nyaung Bin Thā=ニャウンビンター|Thone Taung=トンタウン|Wetlet=ウェッレッ|Kyay Mon=チェーモン|Nawng peng=ナウンペン|Nawnghkio=ナウンキョー|Hpet Ka Leik=ペッカレイッ|Hpone Kan=ポンカン|Hsawng Pyaung=サウンピャウン|Anesakhan=アニーサカン|Dalangyun=ダランジュン|Tawkyaunggyi=トーチャウンジー|Ngagattaya=ンガガッタヤ|Pyinpon Gyi=ピンポンジー|Togyaunggalay=トーチャウンガレー|Kyeemyinding=チーミンダイン|Gyobingauk=ジョービンガウッ|Bu May=ブーメイ|Oakshitpin=オウッシッピン|Kume Road=クメー通り|Ngapeyin=ンガペーイン|Road=通り|Halt=停留所|Loi Hkaw=ロイコー|Kwanhlar=クワンラー|Hsun Long=スンロン|Shan Hkai Halt=シャンカイ停留所|Shan Hkai=シャンカイ|Ye Htwat Oo=イェートゥエッウー|Ahr Lar Kat Pa=アーラーカッパ|Thambudwe Monghnyin=タンブッデー・モーニン|Nam Hkwin=ナンクウィン|Nant Hkam=ナンカン'''.replace('\n','').split('|'))
MN=dict(x.split('=') for x in 'လှေလှော်အင်း ဘူတာ=フレーローイン|ဆတ်သွားဘူတာရုံ=サットワー|၁၅ လမ်းမှတ်တိုင်=15番通り|ကော့လေးဘူတာ=コーレー|ဗိဿနိုးဘူတာ=ベイタノー|ဘူတာ=駅（名前の登録なし）|ဘူတာရုံ=駅（名前の登録なし）|မင်းဘူး=ミンブー|စကုဘူတာရုံ=サク|စကုဘူတာ=サク|ထနောင်းတော ဘူတာရုံ=タナウントー|ထနောင်းတော ဘူတာ=タナウントー|လယ်ကိုင်း ဘူတာ=レーカイン|မိုးဝန်း ဘူတာ=モーウン|ကုက္ကိုတန်း=コッコータン|ဂျုပ်ချောင်းလေးဘူတာ=ジョッチャウンレー|ဒေါသာဘူတာ=ドーター|ကျောချောင်းဘူတာ=チョーチャウン|မျက်မြှောင်ဘူတာ=ミェッミャウン'.split('|'))
def mk(k,e):
    if k in MN: return MN[k]
    e=re.sub(r'\s*\b(Train|Railway|Halt|[Ss]tation)\b\.?','',e or k).strip(' .') if (e or k) not in MX else (e or k)
    if e in MX: return MX[e]
    if re.search('[^\x00-\x7fāÀ-ÿ]',e): return None
    o=''
    for w in re.split(r'[\s\-_]+',e):
        x=MX.get(w) or ('ジー' if w=='Gyi' else 'ウー' if w in('Oo','U') else rom(w,MI,MV,MF))
        if x is None: return None
        o+=x
    return re.sub('ッ+$','ッ',re.sub('ッン','ン',o))
YI=I0('b:b c:ch d:đ g:g h:h j:jj k:k l:l m:m n:n p:p r:r s:s sy:sh t:t w:w y:y z:z f:f ch:ch kh:k ny:nh ng:g gh:g kr:ク+r pr:プ+r tr:ト+r br:ブ+r kl:ク+l v:v x:s q:k th:t ph:p')
YV={k:tuple(v.split('/')) for k,v in (x.split(':') for x in 'ai:a/イ au:a/ウ oi:o/イ ee:i/ー oo:u/ー a:a/ e:e/ i:i/ o:o/ u:u/'.split())}
YF={'ng':'ン','n':'ン','m':'ム','k':'ック','t':'ット','p':'ップ','b':'ブ','d':'ド','g':'グ','l':'ル','r':'ル','s':'ス','h':'','f':'フ','w':'ウ','y':'イ','z':'ズ','sh':'シュ','ck':'ック','ll':'ル'}
YX=dict(x.split('=') for x in '''KL Sentral=KLセントラル|KL Sentral (KJ)=KLセントラル|KL Sentral (Monorail)=KLセントラル|KLIA T1=KLIA第1ターミナル|KLIA Terminal 1 (Main Building)=KLIA 本館|KLIA Terminal 1 (Satellite Building)=KLIA サテライト|KJ15 KL Sentral / KB02 Seputeh=KLセントラル〜スプテ|Johor Bahru Sentral=ジョホールバル・セントラル|Stesen Operasi Bekok=ベコック信号場|Stesen KTMB Klang (KD14)=クラン|KA15 Tanjung Malim=タンジュンマリム|KB07 UKM=UKM（国民大学）|KA07 Kepong Sentral=クポン・セントラル|KA12 Batang Kali=バタンカリ|KB17 Pulau Sebang/Tampin=プラウスバン・タンピン|Kuala Lipis=クアラリピス|Port Klang=ポートクラン|Butterworth=バターワース|Padang Besar=パダンベサール|Gemas=グマス|Tumpat=トゥンパット|Kajang=カジャン|Kajang (KG)=カジャン|Penang International Airport=ペナン国際空港|Penang Waterfront=ペナン・ウォーターフロント|Penang Sentral=ペナン・セントラル|Phileo Damansara=フィレオ・ダマンサラ|Tun Razak Exchange (KG)=トゥンラザク・エクスチェンジ|Tun Razak Exchange (PY)=トゥンラザク・エクスチェンジ|Batu 11 Cheras=バトゥ11チェラス|Stadium Kajang=スタジアム・カジャン|KJ10 KLCC=KLCC|Abdullah Hukum=アブドゥラ・フクム|SS15=SS15|SS18=SS18|USJ7=USJ7|USJ21=USJ21|UPM=UPM（プトラ大学）|16 Sierra=16シエラ|Hospital Kuala Lumpur=クアラルンプール病院|Titiwangsa (MRT)=ティティワンサ|Kampung Batu (PY)=カンポン・バトゥ|Sungai Buloh (PY)=スンガイ・ブロー|Claremont Station=クレアモント|Middle Station=中間駅|Viaduct Station=高架橋|Lower Tunnel Station=トンネル下|Upper Tunnel Station=トンネル上|Upper Station=山頂|Stesen Bawah Bukit Bendera=ペナンヒル山麓|Seksyen 7 Shah Alam=セクション7・シャーアラム|UiTM Shah Alam=UiTM・シャーアラム|Stadium Shah Alam=スタジアム・シャーアラム|Glenmarie 2=グレンマリー2|Glenmarie=グレンマリー|BU11=BU11|Former Alor Gajah railway station=旧アロー・ガジャ|Masjid Jamek (AG SP)=マスジッド・ジャメ|Masjid Jamek=マスジッド・ジャメ|PWTC=PWTC|Plaza Rakyat=プラザ・ラクヤット|Kinrara BK5=キンララBK5|IOI Puchong Jaya=IOIプチョン・ジャヤ|FIZ South=自由工業地区南|FIZ North=自由工業地区北|SPICE=SPICE|KOMTAR=コムタ|PSR-A=シリコンアイランドA|Persiaran KLCC=プルシアランKLCC|Cochrane=コクレーン|Conlay=コンレイ|Jalan Universiti=ジャラン・ユニバーシティ|Universiti=ユニバーシティ|Raja Chulan=ラジャ・チュラン|Chow Kit=チョウキット|Chan Sow Lin=チャン・ソウリン|Phahi=パヒ|Lumat Centre=ルマット|Subang Jaya (LRT)=スバン・ジャヤ|Bukit Bintang (KG)=ブキット・ビンタン|Bukit Bintang (Monorail)=ブキット・ビンタン|Pan Malayan=パンマラヤン|Chin Teck=チンテック|Kampung (Slow) Machang=カンポン・マチャン|KTM Kuning Selatan=クニン・スラタン|Kerinchi=クリンチ|Merdeka=ムルデカ|Muzium Negara=ムジウム・ヌガラ（国立博物館）|Bukit Chagar=ブキットチャガー|KotaSAS=コタSAS|Kota Bharu=コタバル|Kuala Terengganu=クアラトレンガヌ|Kuantan Port City=クアンタン・ポートシティ|Terminal Bersepadu Gombak=ゴンバック（TBG）|Kapar=カパル|Tasek Gelugor=タセク・グルゴー|Wawasan=ワワサン|Taipan=タイパン|Kwasa Damansara=クワサ・ダマンサラ|Kwasa Sentral=クワサ・セントラル|KB15 Sungai Gadut=スンガイ・ガドゥッ|KB16 Rembau=レンバウ|Woodlands North=ウッドランズ・ノース|ERL Putrajaya/Cyberjaya=プトラジャヤ・サイバージャヤ|Wakaf Bharu=ワカフバル|KLIA T2=KLIA第2ターミナル|AG4 SP4 PWTC=PWTC|AG4/SP4 PWTC=PWTC|Slim River=スリムリバー|KD05 Jalan Templer=ジャラン・テンプラー|KA14 Kuala Kubu Bharu=クアラクブバル|KA03 Bank Negara=バンク・ネガラ|KA02 Kuala Lumpur=クアラルンプール|Alor Setar=アロースター|Ipoh=イポー|Seremban=スレンバン|KB13 Seremban=スレンバン|KC05 Batu Caves=バトゥケーブス|Taiping=タイピン|KD19 Pelabuhan Klang=ポートクラン|Kerjaya=クルジャヤ|KD14 Klang=クラン|Labis=ラビス|Kampar=カンパル'''.replace('\n','').split('|'))
YW=dict(x.split('=') for x in 'Sungai=スンガイ|Kuala=クアラ|Kampung=カンポン|Bukit=ブキット|Taman=タマン|Jalan=ジャラン|Bandar=バンダル|Baru=バル|Baharu=バル|Batu=バトゥ|Pulau=プラウ|Tanjung=タンジュン|Pasir=パシル|Seri=スリ|Sri=スリ|Sentral=セントラル|Selatan=スラタン|Utara=ウタラ|Timur=ティムル|Barat=バラット|Tengah=トゥンガ|Besar=ブサール|Petaling=プタリン|Damansara=ダマンサラ|Ampang=アンパン|Sentul=セントゥル|Subang=スバン|Klang=クラン|Shah=シャー|Alam=アラム|Kelana=クラナ|Jaya=ジャヤ|Segamat=セガマット|Kempas=ケンパス|Kluang=クルアン|Kulai=クライ|Kemayan=クマヤン|Serdang=スルダン|Besi=ブシ|Gombak=ゴンバック|Cheras=チェラス|Putrajaya=プトラジャヤ|Cyberjaya=サイバージャヤ|City=シティ|Centre=センター|Sentosa=セントーサ|Pusat=プサット|Mutiara=ムティアラ|Gelugor=グルゴー|Jelutong=ジュルトン|East=イースト|Macallum=マッカラム|Bahagia=バハギア|Paramount=パラマウント|Suntex=サンテックス|Midah=ミダ|Pertama=プルタマ|Perdana=プルダナ|Prima=プリマ|Metro=メトロ|Kepong=クポン|Jambatan=ジャンバタン|Kota=コタ|Temerloh=トゥムルロー|Dungun=ドゥングン|Kemasik=クマシック|Maran=マラン|Bentong=ベントン|Jerteh=ジュルテ|Puteh=プテ|Permaisuri=プルマイスリ|Mentakab=メンタカブ|Jerantut=ジェラントゥット|Krai=クライ|Mahligai=マーリガイ|Panjang=パンジャン|Rantau=ランタウ|Dang=ダン|Wangi=ワンギ|Merah=メラ|Melati=ムラティ|Maju=マジュ|Rampai=ランパイ|Stadium=スタジアム|Tun=トゥン|Raja=ラジャ|Uda=ウダ|Ismail=イスマイル|Sultan=スルタン|Bandaraya=バンダラヤ|Hospital=病院|Asia=アジア|Yu=ユー|Heights=ハイツ|Park=パーク|Onn=オン|Connaught=コンノート|Dr=ドクター|Gris=グリス|Beaufort=ビューフォート|Hussein=フセイン|Equine=エクイン|Conlay=コンレイ|Kuning=クニン|Tengku=トゥンク|Tembeling=トゥンベリン|Melalap=ムララップ|Jejaka=ジェジャカ|Jinjang=ジンジャン|Bangsar=バンサー|Dato=ダトー|Universiti=ユニバーシティ|Sibu=シブ|Machang=マチャン|Muhibbah=ムヒバー|Sultan=スルタン|Rakyat=ラクヤット|Nal=ナル'.split('|'))
def yk(k,e):
    if k in YX: return YX[k]
    k=re.sub(r'^([A-Z]{2}\d+[A-Z]?[ /]*)+(?=[A-Z][a-z])','',re.sub(r'\s*\((PY|KG|KJ|MRT|LRT)\)','',k))
    if k in YX: return YX[k]
    if k.endswith('PWTC'): return 'PWTC'
    if re.search('[^\x00-\x7f]',k): return None
    o=[]
    for w in re.split(r'[\s\-]+',k):
        w=w.strip("'’()");
        if not w: continue
        x=YW.get(w) or (w if re.fullmatch(r'[A-Z\d]+',w) else rom(w,YI,YV,YF))
        if x is None: return None
        o.append(x)
    return re.sub('ム(?=[バビブベボパピプペポ])','ン',re.sub('^ック','ク','・'.join(o) if len(''.join(o))>5 else ''.join(o)))
SG=dict(x.split('=') for x in '''Woodlands Train Checkpoint=ウッドランズ検問所駅|Choa Chu Kang=チョア・チュー・カン|Sungei Kadut=スンゲイ・カドゥッ|Peng Kang Hill=ペン・カン・ヒル|Nanyang Crescent=南洋クレセント|Nanyang Gateway=南洋ゲートウェイ|Tawas=タワス|Gek Poh=ゲッ・ポー|Bahar Junction=バハル・ジャンクション|Jurong Hill=ジュロン・ヒル|Jurong Pier=ジュロン・ピア|Tukang=トゥカン|Enterprise=エンタープライズ|Jurong West=ジュロン・ウェスト|Corporation=コーポレーション|Jurong East=ジュロン・イースト|Jurong Town Hall=ジュロン・タウン・ホール|Pandan Reservoir=パンダン貯水池|Hong Kah=ホン・カー|Toh Guan=トー・グアン|Bukit Batok West=ブキ・バト・ウェスト|Tengah Park=トゥンガー・パーク|Tengah Plantation=トゥンガー・プランテーション|Tengah=トゥンガー|Choa Chu Kang West=チョア・チュー・カン・ウェスト|South View=サウス・ビュー|Keat Hong=キート・ホン|Teck Whye=テック・ワイ|Phoenix=フェニックス|Bukit Panjang=ブキ・パンジャン|Senja=センジャ|Jelapang=ジェラパン|Segar=セガー|Fajar=ファジャー|Bangkit=バンキッ|Pending=ペンディン|Petir=ペティル|Punggol=プンゴル|Damai=ダマイ|Oasis=オアシス|Kadaloor=カダロール|Riviera=リビエラ|Coral Edge=コーラル・エッジ|Meridian=メリディアン|Cove=コーブ|Soo Teck=スー・テック|Sumang=スマン|Nibong=ニボン|Samudera=サムデラ|Punggol Point=プンゴル・ポイント|Teck Lee=テック・リー|Sam Kee=サム・キー|Renjong=レンジョン|Tongkang=トンカン|Layar=ラヤー|Fernvale=ファーンベール|Thanggam=タンガム|Kupang=クパン|Farmway=ファームウェイ|Cheng Lim=チェン・リム|Ranggung=ランガン|Kangkar=カンカー|Bakau=バカウ|Rumbia=ルンビア|Compassvale=コンパスベール|Sengkang=センカン|Prince Edward Road=プリンス・エドワード・ロード|Cantonment=カントンメント|Keppel=ケッペル|HarbourFront=ハーバーフロント|Telok Blangah=テロッ・ブランガー|Labrador Park=ラブラドール・パーク|Pasir Panjang=パシル・パンジャン|Haw Par Villa=ハウ・パー・ヴィラ|Kent Ridge=ケント・リッジ|one-north=ワンノース|Buona Vista=ブオナ・ビスタ|Holland Village=ホランド・ビレッジ|Farrer Road=ファーラー・ロード|Botanic Gardens=ボタニック・ガーデン|Caldecott=カルデコット|Marymount=メリーマウント|Bishan=ビシャン|Lorong Chuan=ロロン・チュアン|Serangoon=セラングーン|Bartley=バートリー|Tai Seng=タイ・セン|MacPherson=マクファーソン|Paya Lebar=パヤ・レバ|Dakota=ダコタ|Mountbatten=マウントバッテン|Stadium=スタジアム|Nicoll Highway=ニコル・ハイウェイ|Promenade=プロムナード|Esplanade=エスプラネード|Bras Basah=ブラス・バサー|Dhoby Ghaut=ドービー・ゴート|Marina Bay=マリーナ・ベイ|Bayfront=ベイフロント|Cashew=カシュー|Hillview=ヒルビュー|Hume=ヒューム|Beauty World=ビューティー・ワールド|King Albert Park=キング・アルバート・パーク|Sixth Avenue=シックス・アベニュー|Tan Kah Kee=タン・カー・キー|Stevens=スティーブンス|Newton=ニュートン|Little India=リトル・インディア|Rochor=ローチョー|Bugis=ブギス|Downtown=ダウンタウン|Telok Ayer=テロック・アヤ|Chinatown=チャイナタウン|Fort Canning=フォート・カニング|Bencoolen=ベンクーレン|Jalan Besar=ジャラン・ブサール|Bendemeer=ベンデミーア|Geylang Bahru=ゲイラン・バルー|Mattar=マター|Ubi=ウビ|Kaki Bukit=カキ・ブキ|Bedok North=ベドック・ノース|Bedok Reservoir=ベドック貯水池|Tampines West=タンピネス・ウェスト|Tampines=タンピネス|Tampines East=タンピネス・イースト|Upper Changi=アッパー・チャンギ|Expo=エキスポ|Tuas Link=トゥアス・リンク|Tuas West Road=トゥアス・ウェスト・ロード|Tuas Crescent=トゥアス・クレセント|Gul Circle=ガル・サークル|Joo Koon=ジュー・クーン|Pioneer=パイオニア|Boon Lay=ブーン・レイ|Lakeside=レイクサイド|Chinese Garden=チャイニーズ・ガーデン|Clementi=クレメンティ|Dover=ドーバー|Commonwealth=コモンウェルス|Queenstown=クイーンズタウン|Redhill=レッドヒル|Tiong Bahru=チョン・バル|Outram Park=アウトラム・パーク|Tanjong Pagar=タンジョン・パガー|Raffles Place=ラッフルズ・プレイス|City Hall=シティ・ホール|Lavender=ラベンダー|Kallang=カラン|Aljunied=アルジュニード|Eunos=ユーノス|Kembangan=ケンバンガン|Bedok=ベドック|Tanah Merah=タナ・メラ|Simei=シメイ|Pasir Ris=パシル・リス|Changi Airport=チャンギ空港|Clarke Quay=クラーク・キー|Farrer Park=ファーラー・パーク|Boon Keng=ブーン・ケン|Potong Pasir=ポトン・パシル|Woodleigh=ウッドレイ|Kovan=コバン|Hougang=ホウガン|Buangkok=ブアンコック|Punggol Coast=プンゴル・コースト|Marina South Pier=マリーナ・サウス・ピア|Somerset=サマセット|Orchard=オーチャード|Novena=ノベナ|Toa Payoh=トア・パヨ|Braddell=ブラッデル|Ang Mo Kio=アン・モ・キオ|Yio Chu Kang=イオ・チュー・カン|Khatib=カティブ|Yishun=イーシュン|Canberra=キャンベラ|Sembawang=センバワン|Admiralty=アドミラルティ|Woodlands=ウッドランズ|Marsiling=マルシリン|Kranji=クランジ|Yew Tee=ユー・ティー|Bukit Gombak=ブキ・ゴンバ|Bukit Batok=ブキ・バト|Woodlands North=ウッドランズ・ノース|Woodlands South=ウッドランズ・サウス|Springleaf=スプリングリーフ|Lentor=レンター|Mayflower=メイフラワー|Bright Hill=ブライト・ヒル|Upper Thomson=アッパー・トムソン|Napier=ネーピア|Orchard Boulevard=オーチャード・ブールバード|Great World=グレート・ワールド|Havelock=ハブロック|Maxwell=マックスウェル|Shenton Way=シェントン・ウェイ|Gardens by the Bay=ガーデンズ・バイ・ザ・ベイ|Tanjong Rhu=タンジョン・ルー|Katong Park=カトン・パーク|Tanjong Katong=タンジョン・カトン|Marine Parade=マリン・パレード|Marine Terrace=マリン・テラス|Siglap=シグラップ|Bayshore=ベイショア|VivoCity=ビボシティ|Resorts World=リゾート・ワールド|Imbiah=インビア|Beach=ビーチ|A (Airside)=A（制限エリア）|F (Airside)=F（制限エリア）|A South (Airside)=A南（制限エリア）|Mandai railway station=旧マンダイ駅|Bukit Panjang railway station=旧ブキ・パンジャン駅|A=ターミナルA|B=ターミナルB|C=ターミナルC|D=ターミナルD|E=ターミナルE|Changi Terminal 5=チャンギ・ターミナル5|Aviation Park=アビエーション・パーク|Loyang=ロヤン|Pasir Ris East=パシル・リス・イースト|Elias=エライアス|Tampines North=タンピネス・ノース|Defu=デフ|Serangoon North=セラングーン・ノース|Tavistock=タビストック|Teck Ghee=テック・ギー|Turf City=ターフ・シティ|Maju=マジュ|West Coast=ウェスト・コースト|Jurong Lake District=ジュロン・レイク・ディストリクト|Sungei Bedok=スンゲイ・ベドック|Woodlands North RTS=ウッドランズ・ノース|Bedok South=ベドック・サウス|Xilin=シーリン'''.replace('\n','').split('|'))
def sk(k,e):
    q=re.sub(r'\s*\((DT|EW|NS|CC|TE)\d+\)| - (West|East) Loop.*','',k);return SG.get(k) or SG.get(q)
LA=dict(zip('ທ່ານາແລ້ງ ຄໍາສະຫວາດ ວຽງຈັນ ວຽງຈັນເໜືອ ໂພນສູງ ໂພນໂຮງ ວັງຄີ ວັງວຽງ ພາຕັ້ງ ກາສີ ພູຄູນ ຊຽງເງີນ ຫຼວງພະບາງ ຫ້ວຍຫານ ເມືອງງາ ນາຄອກ ເມືອງໄຊ ນາທອງ ນາໝໍ້ ນາເຕີຍ'.split(),'タナレーン カムサワート ビエンチャン ビエンチャン北 ポンスーン ポンホーン ワンキー バンビエン パータン カーシー プークーン シエングン ルアンパバーン フアイハーン ムアンガー ナーコーク ムアンサイ ナートーン ナーモー ナートゥーイ'.split()));LA['ບໍ່ເຕັນ 磨丁']='ボーテン'
AP='線と駅の位置はおおよそです。'
# ---- ラオス ----
FA=W('Southeast Asia Railways Report（2026年）','https://futuresoutheastasia.com/southeast-asia-railways-report-2026/');FU=W('東南アジアの都市鉄道レポート（2026年12月）','https://futuresoutheastasia.com/urban-rail-transit-report-2026/')
TLA=[('ທາງລົດໄຟ ລາວ-ຈີນ','中国ラオス鉄道（ビエンチャン〜ボーテン）','#c0232c','首都ビエンチャンから、バンビエン、世界遺産の古都ルアンパバーンを通って、中国との国境のボーテンへ向かう、長さ約420kmの電化された線です。中国の技術で造られ、2021年12月3日に開業しました。2023年4月からは、中国の昆明まで直通の旅客列車も走っています。山が多く、線の半分近くがトンネルです。',[WP('Boten–Vientiane railway','Boten%E2%80%93Vientiane_railway'),FA]),
('สายหนองคาย–เวียงจันทน์','タイ・ラオス線（ノーンカーイ〜ビエンチャン）','#8a5a1a','メコン川の友好橋をこえて、タイのノーンカーイとラオスを結ぶ、線路の幅1mの線です。タナレーン駅までが2009年に、ビエンチャンの街に近いカムサワート駅までが2023〜24年に開業しました。いまはバンコクからの夜行列車も着きます。',[WP('Khamsavath railway station','Khamsavath_railway_station'),WP('Thanaleng railway station','Thanaleng_railway_station')]),
('Nong Khai – Vientiane High-speed Railway','タイ中国高速鉄道（ノーンカーイ〜ビエンチャン・計画）','#c02a5a','タイの高速鉄道を、メコン川の新しい橋をこえてビエンチャンの中国ラオス鉄道へつなぐ計画です。')]
TLA+=[('-','タンアップ〜ターケーク鉄道の造りかけの跡','#6a6a4a','フランスが1920〜30年代に、ベトナムのタンアップから山をこえてメコン川のターケークへ造ろうとした鉄道の跡とみられます。お金が足りずに工事が止まり、列車は走りませんでした。')]
RLA=[dict(name='コーン島の鉄道（デット島〜コーン島）',operator='フランス領インドシナの鉄道',color='#7a4a2a',status='abolished',text='ラオスで最初の鉄道です。メコン川の大きな滝で船が通れないため、フランスが1890年代に、滝の横の島に船と荷物を運ぶ線路を造りました。のちに2つの島を結ぶ橋ができて約7kmになり、1940年代に使われなくなりました。橋と機関車が残っています。'+AP,src=[WP('Don Det–Don Khon railway','Don_Det%E2%80%93Don_Khon_railway'),WP('Boten–Vientiane railway','Boten%E2%80%93Vientiane_railway')],stations=[['デット島の船着き場',[105.916,13.983]],['デット島〜コーン島の橋',[105.919,13.961]],['コーン島の南の船着き場',[105.93,13.92]]]),
dict(name='ビエンチャン〜ブンアン鉄道（計画）',operator='',color='#2a7a8a',status='planned',text='海のないラオスから、ベトナムの海の港ブンアンへ出るための、長さ約550kmの線の計画です。ラオスの側は約450kmです。2026年3月に、国境に近いターケーク〜ムーザー峠の147kmを造る契約が結ばれました。'+AP,src=[WP('Vientiane–Vũng Áng railway','Vientiane%E2%80%93V%C5%A9ng_%C3%81ng_railway'),FA],stations=[['ビエンチャン',[102.72,17.98]],['パークサン',[103.66,18.4]],['ターケーク',[104.83,17.41]],['マハーサイ',[105.2,17.42]],['ムーザー峠（国境）',[105.77,17.67]],['ブンアン（ベトナム）',[106.4,18.08]]])]
# ---- ミャンマー ----
EQ='2025年3月28日の大地震で橋や線路が壊れました。';WAR='内戦が続いていて、列車が止まっている区間が多くあります。いまどこまで走っているかは確かめられていません。'
MW=WP('Myanma Railways','Myanma_Railways')
WMM=[('ヤンゴン環状線','#c04a2a','ヤンゴンの街のまわりを1周する、約46km、39駅の線です。1周に3時間ほどかかります。日本から来た中古の気動車が多く走り、日本の援助で信号や線路も直されました。東の川をこえて、日本などが開発した工業団地のあるティラワ港や、ダゴン大学へ行く線も、ここに含めています。',[MW],None,None),
('ヤンゴン〜マンダレー線','#1f4e9a','最大の都市ヤンゴンから、バゴー、首都ネーピードーを通って古い都マンダレーへ向かう、長さ620kmのいちばん大事な幹線です。1884年にタウングーまで、1889年にマンダレーまで開業しました。日本の援助で線路を新しくする工事が続けられてきました。'+EQ+'鉄道は約1週間後の4月4〜6日に再開したと伝えられています。',[MW,W('China.org.cn（2025年4月）','http://www.china.org.cn/world/Off_the_Wire/2025-04/06/content_117807941.htm')],[[96.178,16.786],[96.48,17.335],[96.43,18.94],[96.21,19.73],[96.06,20.85],[96.06,21.82],[96.085,21.975]],None),
('ヤンゴン〜ピイ線','#7a3a8a','ヤンゴンから北西へ、イラワジ川のほとりのピイ（プローム）へ向かう、長さ259kmの線です。1877年5月2日に開業した、ミャンマーで最初の鉄道です。',[MW],[[96.13,16.8],[96.1,16.92],[95.75,17.785],[95.28,18.83],[95.225,18.82]],None),
('バゴー〜モーラミャイン線','#2a7a6a','バゴーから、金色の岩で知られるチャイトー、モッタマを通って、海辺の街モーラミャインへ向かう線です。1907年に工事が始まりました。昔はモッタマから船で川を渡りましたが、2008年にできたタンルウィン橋で線路がつながりました。',[MW],[[96.48,17.345],[96.84,17.46],[97.36,16.92],[97.6,16.535],[97.625,16.455]],None),
('モーラミャイン〜イェー〜ダウェイ線','#3a8a4a','モーラミャインから南へ、タンビュザヤ、イェーを通ってダウェイへ向かう線です。イェー〜ダウェイの約160kmは1994〜98年に造られました。この工事では、村の人が無理に働かされたことが国際的に問題になりました。タンビュザヤは泰緬鉄道の終点だった所です。',[MW],[[97.63,16.45],[97.727,15.968],[97.855,15.25],[98.18,14.6],[98.2,14.06],[98.285,13.77]],WAR),
('マンダレー〜ミッチーナー線','#b05a1a','マンダレーから、ザガイン、シュエボー、ナバーを通って、北の果てのカチン州の街ミッチーナーへ向かう線です。1891年にシュエボー、1898年にミッチーナーまで開業しました。1934年にイラワジ川のアバ鉄橋ができて、南の線とつながりました。2025年3月の大地震でアバ鉄橋が落ちました。',[MW,WP('Ava Bridge','Ava_Bridge'),WP('Mandalay–Myitkyina Railway','Mandalay%E2%80%93Myitkyina_Railway')],[[96.085,21.96],[95.98,21.88],[95.7,22.58],[96.18,24.26],[97.0,25.36],[97.4,25.38]],WAR),
('ナバー〜カター〜バモー線','#8a7a2a','ミッチーナー線のナバーから、イラワジ川の港町カターへ向かう支線です。1895年に開業しました。カターは、作家ジョージ・オーウェルが警察官として暮らし、小説「ビルマの日々」の舞台にした町です。東のバモーへ延ばす工事は、途中で止まっています。',[MW],[[96.18,24.26],[96.34,24.18],[97.0,24.15],[97.26,24.22]],None),
('ラーショー線（マンダレー〜ゴッテイク〜ラーショー）','#a02a4a','マンダレーから、高原の避暑地ピンウールウィン、シーポーを通って、シャン州のラーショーへ登る線です。深い谷をこえるゴッテイク鉄橋は1901年に完成した、ミャンマーでいちばん高い鉄道の橋です。2025年8月に爆発で壊れたと伝えられています。ラーショーから中国との国境のムセへ延ばす計画があります。',[MW,WP('Goteik viaduct','Goteik_viaduct')],[[96.085,21.955],[96.12,21.925],[96.46,22.04],[96.86,22.35],[97.74,22.98]],WAR),
('カロー線（タージー〜シュエニャウン）','#4a7a2a','タージーからシャン高原へ登り、避暑地のカロー、アウンバンを通って、インレー湖に近いシュエニャウンへ向かう山の線です。スイッチバックや、線路が輪を描いて自分の上をこえるループ線があります。',[MW],[[96.06,20.85],[96.48,20.65],[96.63,20.66],[96.94,20.77]],None),
('シュエニャウン〜タウンジー〜モンナイ〜チャイントン線','#7a5a9a','シュエニャウンから、シャン州の中心の街タウンジーへ登り、南東のナンサン、モンナイ、チャイントンの方へ延ばそうとした線です。タウンジーから先は、造りかけのままか、使われなくなった所が多いとみられます。',None,[[96.94,20.77],[97.04,20.86],[97.25,20.45],[97.72,20.88],[97.88,20.5],[97.91,20.4]],WAR),
('シュエニャウン〜ロクソク線','#5a8a9a','シュエニャウンから北へ、ロクソク（ヤッサウッ）へ向かう線です。',None,[[96.94,20.77],[96.88,21.25]],None),
('アウンバン〜ロイコー線','#9a6a3a','カロー線のアウンバンから南へ、ピンラウンを通って、カヤー州の中心の街ロイコーへ向かう線です。1990年代に造られました。',None,[[96.63,20.66],[96.78,20.1],[97.22,19.67]],WAR),
('タージー〜ミンジャン線','#5a5aa0','タージーから西へ、湖の街メイッティーラを通ってイラワジ川に近いミンジャンへ向かう線です。',[MW],[[96.06,20.85],[95.86,20.88],[95.38,21.41],[95.39,21.465]],None),
('マンダレー〜ミンジャン〜バガン線','#c07a2a','マンダレーの南のパレイッから、ミンジャンを通って、数千の仏塔が立つ世界遺産のバガンへ向かう線です。',[MW],[[96.06,21.82],[95.83,21.77],[95.73,21.53],[95.39,21.465],[95.38,21.4],[95.18,21.3],[94.97,21.12]],None),
('ピンマナー〜タウンドゥインジー〜バガン線','#6a8a2a','ピンマナーから北西へ、タウンドゥインジー、ナッマウ、チャウパダウンを通ってバガンへ向かう線です。南の区間はイギリスの時代からあり、チャウパダウンから先は1970年から少しずつ延びました。',[MW],[[96.21,19.73],[95.76,19.65],[95.57,19.87],[95.54,20.0],[95.42,20.35],[95.21,20.82],[94.97,21.12]],None),
('チャウパダウン〜チーニ線','#9a5a8a','バガン線のチャウパダウンから西へ、イラワジ川のほとりの油田の町の方へ向かう線です。1970年10月に、長さ36kmで開業しました。',[MW],[[95.11,20.8],[94.87,20.88],[94.81,20.88]],None),
('ピイ〜アウンラン〜サットワー線','#3a6a8a','ピイの近くから、イラワジ川の東の岸を北へ、アウンランを通ってサットワーへ向かう線です。ヤンゴンとバガンを結ぶ道になっています。',None,[[95.28,18.83],[95.22,19.36],[95.57,19.87]],None),
('タウンドゥインジー〜マグウェー線','#8a4a7a','タウンドゥインジーから、イラワジ川のほとりの街マグウェーへ向かう線です。',None,[[95.54,20.0],[95.05,20.03],[94.95,20.13]],None),
('ピョーブエ〜ナッマウ〜カンピャー線','#a0803a','ピョーブエから西へ、ナッマウを通ってイラワジ川に近いカンピャーへ向かう線です。全体の長さは約152kmで、西の約50kmは工事中とされています。',[MW],[[96.06,20.6],[95.42,20.35],[95.1,20.26],[94.95,20.18]],None),
('マンダレー〜モンユワ〜イェーウー線','#2a8a8a','ザガインから西へ、チャウンウー、モンユワを通り、北へまわってイェーウー、キンウーでミッチーナー線に合う線です。',[MW],[[95.98,21.9],[95.285,21.95],[95.14,22.12],[95.42,22.76],[95.63,22.77]],WAR),
('チャウンウー〜パコック線','#7a8a5a','モンユワ線のチャウンウーから南へ、イラワジ川のほとりのパコックへ向かう線です。',None,[[95.285,21.95],[95.19,21.6],[95.07,21.36]],None),
('パコック橋の線（パコック〜チョーズィ）','#5a6a7a','イラワジ川にかかる、ミャンマーでいちばん長い橋のパコック橋（約3.5km、2012年開通）を渡って、バガンの側の線とつなぐ線です。',None,[[95.07,21.36],[95.18,21.3]],None),
('パコック〜ガンゴー〜カレー線','#9a4a3a','パコックから西の山をこえて、ガンゴー、カレー（カレーミョ）へ向かう線です。いくつものトンネルがあります。インドとの国境の方へ延ばす構想もありました。',None,[[95.07,21.36],[94.48,21.6],[94.15,22.17],[94.04,23.19]],WAR),
('イラワジ川西岸線（パコック〜ミンブー〜チャンギン）','#4a5a9a','パコックから、イラワジ川の西の岸を南へ、ミンブーやオウッシッピンを通ってチャンギンへ向かう、2000年代に造られた線です。2008年3月にチャンギン〜オウッシッピン、2009年3月にその北が開業しました。',[MW],[[95.05,21.35],[94.84,21.26],[94.65,20.78],[94.87,20.18],[95.1,19.9],[95.0,18.69],[95.25,18.335]],None),
('パテイン〜ヒンタダ〜チャンギン線','#2a6a4a','デルタの大きな街パテインから、ヒンタダを通って、北のチャンギンへ向かう線です。',[MW],[[94.74,16.78],[95.03,17.03],[95.46,17.65],[95.36,17.67],[95.24,17.77],[95.25,18.335]],None),
('レッパダン〜ターラーワー線','#a05a6a','ピイ線のレッパダンから、イラワジ川の渡し場のターラーワーへ向かう支線です。昔はここから、線路の付いた船で列車ごと対岸のヒンタダの方へ渡りました。',None,[[95.75,17.785],[95.47,17.72]],None),
('パテイン〜ニャウンドン〜ヤンゴン線','#6a4a2a','パテインの近くからエインメー、ニャウンドンを通って、ヤンゴンの西のフラインターヤーへ、川をこえてまっすぐ行くために造られた線です。全体は約155kmで、ヤンゴンの側の約57kmはまだできていないとされます。',[MW],[[94.92,16.9],[95.65,17.03],[95.46,17.6]],None),
('ニャウンドン〜フラインターヤーの造りかけの線','#6a4a2a','パテイン〜ヤンゴンの近道のうち、ヤンゴンの側の造りかけの区間とみられます。',[MW],[[95.67,16.99],[95.8,16.95],[96.015,16.878]],None),
('ミンブー〜アン〜シットウェー線','#4a8a7a','ミンブーから、西のアラカン山脈をこえて、ベンガル湾の港町シットウェーへ向かう計画の、長さ約414kmの線です。両端の約87kmだけができています。シットウェーの側は、ほかの線とつながっていない離れた線です。',[MW],None,WAR),
('ピイ〜タウングー線（造りかけ）','#8a6a8a','ピイとタウングーを東西に結ぶために造られた線で、両端だけができています。',None,[[95.28,18.83],[95.52,18.92],[95.7,18.99]],None),
('ヤンゴン東側の新線（タンリン〜バゴー・建設中）','#d07a2a','ヤンゴンの東の川をこえて、海に近い平野をまわり、バゴーの東で本線に合う線です。OpenStreetMapに建設中として登録されています。',None,[[96.262,16.765],[96.6,17.0],[96.51,17.36]],None),
('マンダレー〜マダヤー線','#9a8a4a','マンダレーから北へ、マダヤーへ向かう短い支線です。',None,[[96.085,21.98],[96.11,22.21]],None),
('タトン〜パアンの線（廃線）','#a03a5a','タトンから、カレン州の中心の街パアンの方へ向かう線の跡とみられます。',None,[[97.36,16.92],[97.6,16.87]],None),
('ピュンタザ〜マダウッ線','#7a7a9a','本線のピュンタザの近くから、シッタウン川のほとりのマダウッへ向かう短い支線です。',None,[[96.71,17.97],[96.85,17.92]],None),
('ニャウンカーシェー〜パウンドーティ線','#5a7a5a','バゴーを通らずに、マンダレーの方とモーラミャインの方を結ぶ近道の線です。',None,[[96.65,17.76],[96.84,17.47]],None),
('フレーローイン線','#8a5a5a','本線のダーベインから北へ、山のふもとのフレーローインの方へ向かう線です。',None,[[96.37,17.035],[96.27,17.166],[96.23,17.262]],None),
('ラーショー〜ムセ線（造りかけ）','#a02a4a','ラーショーから、中国との国境のムセへ延ばすために造りかけた所とみられます。',None,None,None),
('タッコン〜ピンラウン線','#7a6a4a','タッコンから東の山へ、ピンラウンの炭鉱の方へ向かう線です。',None,None,None)]
TMM=[('Rail Route \\(Circular Clockwise\\)|ရန်ကုန်မြို့ပတ်.*','ヤンゴン環状線'),('တပ်ကုန်း-ပင်လောင်းရထားလမ်း','タッコン〜ピンラウン線'),('လှေလှော်အင်း ရထားလမ်း','フレーローイン線'),
('Burma Mines Railway|名前の登録がない狭軌の鉄道（ミャンマー）','ボードウィン鉱山鉄道（ナムヤオ〜ナムトゥ〜ボードウィン）','#7a5a3a','ラーショー線のナムヤオから、銀・鉛・亜鉛の鉱山の町ナムトゥ、ボードウィンへ登る、線路の幅61cmの小さな鉄道です。1906〜08年ごろに開業しました。のちにアメリカの大統領になるフーバーが、若いころに開発に加わった鉱山です。',[MW]),
('Siam Railway|Burma railway','泰緬鉄道の廃線（ミャンマー側・タンビュザヤ〜スリーパゴダ峠）','#8a2a2a','第二次世界大戦のとき、日本軍がタイとビルマを結ぶために造った泰緬鉄道の、ミャンマー側の区間です。1943年10月に全線がつながりました。連合軍の捕虜とアジアの各地の多くの人が働かされて亡くなりました。1947年2月までに廃止されました。タンビュザヤには、捕虜の墓地と記念館があります。',[WP('Burma Railway','Burma_Railway')]),
('Yangon Tram|名前の登録がない路面電車（ミャンマー）','ヤンゴンの路面電車（ストランド通り）','#b0591d','港の貨物線を直して、2016年1月に走り始めた路面電車です。広島電鉄の古い電車が使われました。利用が少なく、半年ほどで止まりました。',[MW],None,'abolished'),
('Diversion route 1978-2002','本線の昔のまわり道（1978〜2002年）','#6a7a8a','OpenStreetMapに、1978〜2002年のまわり道として登録されている跡です。'),
('New Taungoo ByPass Railway','タウングーのまわり道の線（建設中）','#1f6e9a','タウングーの街をよけて通る新しい線で、OpenStreetMapに建設中として登録されています。'),
('Pyay - Taungoo Railway','ピイ〜タウングー線（造りかけ）'),('Mongnai - Kengtung Railway','シュエニャウン〜タウンジー〜モンナイ〜チャイントン線'),
('Main Line|Circular Railway|ရန်ကုန်-မန္တလေး.*','ヤンゴン〜マンダレー線'),('Lashio Line|Mandalay-Lashio.*','ラーショー線（マンダレー〜ゴッテイク〜ラーショー）'),('Kalaw-Thazi.*','カロー線（タージー〜シュエニャウン）'),('Kalaw-Lawksawk.*','シュエニャウン〜ロクソク線'),('Shwenyaung.*|ရွှေညောင်.*','シュエニャウン〜タウンジー〜モンナイ〜チャイントン線'),('Mandalay to.*|မန္တလေး-.*|မြစ်ကြီးနား-.*','マンダレー〜ミッチーナー線'),('ကသာ.*','ナバー〜カター〜バモー線'),('Mottama.*','バゴー〜モーラミャイン線'),
('From Mandalay|.*တံတား|damaged RR bridge','橋などの短い線（ミャンマー）','#8a96a0','橋の部分などが、別の名前で登録されている短い線をまとめたものです。')]
RMM=[dict(name='中国ミャンマー鉄道（ムセ〜マンダレー〜チャウピュー・計画）',operator='',color='#c0232c',status='planned',text='中国の雲南省の瑞麗から、国境のムセ、ラーショー、マンダレー、マグウェーを通って、インド洋の港チャウピューへ出る計画です。2026年6月の発表では、マンダレー〜チャウピューの調査が、争いで安全でないため一部で止まっています。'+AP,src=[W('Development Media Group（2026年7月）','https://www.dmediag.com/news/scdmt.html')],stations=[['ムセ',[97.905,23.99]],['ラーショー',[97.75,22.94]],['ピンウールウィン',[96.47,22.03]],['マンダレー',[96.08,21.93]],['マグウェー',[94.95,20.15]],['アン',[94.03,19.78]],['チャウピュー',[93.55,19.43]]])]
MMATCH='Circular Railway|Main Line|Lashio Line|Mandalay.*|Kalaw.*|ရွှေညောင်.*|Shwenyaung.*|ရန်ကုန်-မန္တလေး.*|မန္တလေး-.*|မြစ်ကြီးနား-.*|Mottama.*|ကသာ.*|名前の登録がない(鉄道|廃線|計画・建設中の線|引込線・専用線)（ミャンマー）'
# ---- マレーシア ----
KT=WP('Keretapi Tanah Melayu','Keretapi_Tanah_Melayu');RM=W('Malaysia Rail Map 2026','https://rummah.my/explore/rail')
WMY=[('KTM西海岸線（パダンベサール〜クアラルンプール〜ジョホールバル）','#1a3f8a','タイとの国境のパダンベサールから、イポー、クアラルンプール、グマスを通って、シンガポールの向かいのジョホールバルへ、マレー半島の西側を縦につらぬく幹線です。電化と複線化が北から進み、2014年に北の区間が、2025年にはグマス〜ジョホールバルが新しくなって、電車の特急ETSが端から端まで走れるようになりました。',[KT,WP('KTM West Coast railway line','KTM_West_Coast_railway_line')],[[100.32,6.662],[100.47,5.37],[100.73,4.85],[101.07,4.6],[101.61,3.4],[101.686,3.134],[101.79,2.98],[102.0,2.66],[102.61,2.58],[103.6,1.66],[103.765,1.462]],None),
('KTMバターワース支線','#3a6ab0','西海岸線のブキットメルタジャムから、ペナン島への船が出るバターワースへ向かう支線です。',[KT],[[100.465,5.368],[100.368,5.392]],None),
('KTMポートクラン線','#d0342c','クアラルンプールから、マレーシアで最大の港のポートクランへ向かう線です。1886年にクランまで開業した、クアラルンプールで最初の鉄道です。いまは通勤電車のKTMコミューターが走ります。',[KT],[[101.686,3.134],[101.6,3.085],[101.45,3.045],[101.395,3.0]],None),
('KTMバトゥケーブス支線','#d0342c','クアラルンプールの北、大きな洞窟の中のヒンドゥー教の寺院で知られるバトゥケーブスへ向かう支線です。',[KT],[[101.69,3.17],[101.69,3.19],[101.681,3.237]],None),
('KTMスバン空港支線（スカイパーク線）','#b0702a','スバンジャヤから、昔の国際空港のスバン空港へ向かう支線です。もとは飛行機の燃料を運ぶ貨物線でした。2018年に旅客列車が走り始めましたが、2023年に止まりました。',[KT],[[101.588,3.084],[101.577,3.09],[101.556,3.13]],None),
('KTM東海岸線（グマス〜クアラリピス〜トゥンパット）','#2a7a3a','グマスから、マレー半島の真ん中の森をぬけて、東の海の側のトゥンパットへ向かう、長さ約530kmの線です。「ジャングル鉄道」とも呼ばれます。1931年に全線がつながりました。第二次世界大戦のとき、日本軍が線路の一部を外して泰緬鉄道へ運び、直ったのは戦後です。',[KT],[[102.612,2.585],[102.4,2.81],[102.34,3.48],[102.36,3.94],[102.05,4.18],[101.95,4.5],[102.2,5.53],[102.16,6.04],[102.17,6.2]],None),
('スンガイゴーロク連絡線（パシルマス〜ランタウパンジャン）','#6a8a3a','パシルマスから、タイとの国境のランタウパンジャンへ向かい、橋でタイのスンガイコーロクにつながる線です。いまは旅客列車が走っていません。',[KT],[[102.14,6.035],[101.975,6.022]],None),
('タンジュンプルパス港線','#6a6a7a','ジョホールバルの近くから、コンテナの大きな港タンジュンプルパスへ向かう貨物線です。',[KT],[[103.67,1.565],[103.55,1.365]],None),
('パシルグダン港線','#7a6a5a','クンパスバルから、パシルグダン港へ向かう貨物線です。',[KT],[[103.72,1.54],[103.92,1.45]],None),
('ポートディクソン線','#a05a3a','スレンバンから、海辺のポートディクソンへ向かった線です。1891年に開業しました。旅客列車は1970年代に、貨物列車は2009年になくなりました。線路は一部に残っています。',[W('Malaysia Traveller（マレーシアの廃線の旅）','https://www.malaysia-traveller.com/Great-Malaysian-Railway-Journeys.html'),KT],[[101.945,2.718],[101.795,2.521]],None),
('タンピン〜マラッカ線','#8a3a6a','タンピンから、世界遺産の港町マラッカへ向かった線です。1905年ごろに開業しました。第二次世界大戦のとき、日本軍が泰緬鉄道に使うためにレールを外し、戦後も直されませんでした。',[KT],[[102.231,2.461],[102.22,2.38],[102.241,2.2]],None),
('テロッアンソン線（タパーロード〜テルッインタン）','#7a4a2a','タパーロードから、川の港町テルッインタン（昔のテロッアンソン）へ向かった、約30kmの線です。1894年9月17日、開業したばかりのこの線で、列車が野生の象にぶつかって脱線したと伝えられています。1991年に廃止されました。',[W('New Straits Times（鉄道の昔話）','https://www.nst.com.my/amp/news/nation/2021/06/698091/glimpse-our-rich-railway-past'),W('Malaysia Traveller（マレーシアの廃線の旅）','https://www.malaysia-traveller.com/Great-Malaysian-Railway-Journeys.html')],[[101.189,4.168],[101.037,4.02],[101.012,4.012]],None),
('イポー〜トロノー線','#8a6a2a','イポーから、すずの鉱山の町トロノーへ向かった線です。20世紀の初めに開業し、第二次世界大戦のころになくなったとみられます。',None,[[101.064,4.584],[100.983,4.419]],None),
('クラン〜クアラスランゴール線','#6a5a8a','クランから海ぞいを北へ、カパルを通ってクアラスランゴールの方へ向かった線の跡です。1930年代に廃止されたとみられます。',None,[[101.378,3.094],[101.32,3.225],[101.266,3.329]],None),
('バハウ〜クアラピラー線','#5a7a4a','東海岸線のバハウから、クアラピラーへ向かった支線の跡です。第二次世界大戦のころに廃止されたとみられます。',None,[[102.373,2.804],[102.254,2.758]],None),
('ポートウェルド線（マレーシアで最初の鉄道）','#b02a2a','すずの町タイピンから、海の港ポートウェルド（いまのクアラスペタン）へすずを運んだ、約13kmの線です。1885年6月1日に開業した、マレーシアで最初の鉄道です。1972年に廃止されました。跡の一部だけが登録されています。',[KT],None,None),
('クルテ〜クアンタン港線','#6a7a3a','石油の基地のあるクルテから、クアンタン港へ、石油から作る製品を運ぶために2000年代に造られた、ほかの線とつながらない貨物線です。いまは使われていません。',None,[[103.437,4.573],[103.415,4.434],[103.388,4.266],[103.373,4.14],[103.412,3.974]],None)]
EC=[W('Business Today（2026年12月）','https://www.businesstoday.com.my/2026/12/04/prime-minister-to-officiate-launch-of-ecrl-on-dec-12/'),W('RaillyNews（2026年12月）','https://raillynews.com/2026/12/malaysia-ecrl-gombak-kota-bharu-passenger-services-port-klang-phase-two/')]
MT=WP('Rail transport in Malaysia','Rail_transport_in_Malaysia')
TMY=[('East Coast Rail Link|ECRL.*|Kapar|Terowong Serendah 2','東海岸鉄道ECRL（コタバル〜ゴンバック）','#c0232c','マレー半島の東の海ぞいのコタバルから、クアラトレンガヌ、クアンタンを通り、山をぬけてクアラルンプールの北のゴンバックへ向かう新しい線です。中国の会社が造りました。2026年12月12日に、最初の523km（16駅）が開業しました。特急で約4時間です。電車は最高時速160kmです。',EC,'西のゴンバック〜ポートクランは工事中で、2028年1月の開業をめざしています。全線で665kmになります。'),
('Laluan Keretapi Barat Sabah|Sabah State Railway','サバ州立鉄道（コタキナバル〜ビューフォート〜テノム）','#2a6aa0','ボルネオ島にある唯一の公共の鉄道です。サバ州のコタキナバルのタンジュンアルから、ビューフォートを通り、パダス川の谷をさかのぼってテノムへ向かう、約134kmの線です。1896年に、イギリスの北ボルネオ会社が工事を始めました。',[WP('Sabah State Railway','Sabah_State_Railway')]),
('ERL|KLIA Transit','KLIAエクスプレス・トランジット（空港線）','#6a2a8a','KLセントラルとクアラルンプール国際空港を、最高時速160kmで結ぶ線です。2002年4月に開業しました。直通のエクスプレスは28分で着きます。',[MT]),
('Kerteh.Kuantan Port (Railway )?Line','クルテ〜クアンタン港線'),
('Laluan Putrajaya.*|KG05A.*','MRTプトラジャヤ線（クアラルンプール）','#d8a800','クアラルンプールの地下を通り、行政の街プトラジャヤへ走る線です。2022年6月に一部が、2023年3月に全線が開業しました。',[MT]),
('Laluan Kajang.*','MRTカジャン線（クアラルンプール）','#0a7a3a','クアラルンプールで最初のMRTで、2016年12月に一部が、2017年7月に全線が開業しました。',[MT]),
('Laluan Kelana Jaya.*','LRTクラナジャヤ線（クアラルンプール）','#d0225a','双子の高いビルのペトロナスツインタワー（KLCC）を通る、自動運転の線です。1998年9月に開業しました。',[MT]),
('Shah Alam Line.*|LRT 3','LRTシャーアラム線（クアラルンプール）','#5aa0d0','バンダルウタマから、シャーアラム、クランを通ってジョハンスティアへ向かう線です。何度も延期され、2026年6月29日に開業しました。',[WP('Shah Alam line','Shah_Alam_line')],'まだ開いていない5つの駅は、2031年ごろに加わる予定です。'),
('Laluan Sri Petaling.*|Sri Petaling Line|Ampang and Sri Petaling Lines','LRTスリプタリン線（クアラルンプール）','#8a2a1a','スントゥルティムルからプトラハイツへ走る線です。1998年に開業し、2016年にいまの形になりました。',[MT]),
('Laluan Ampang.*|Ampang Line','LRTアンパン線（クアラルンプール）','#e07a1a','1996年12月に開業した、マレーシアで最初のLRTです。',[MT]),
('Laluan Monorel KL.*|KL Monorail','KLモノレール（クアラルンプール）','#7ab51d','KLセントラルから、繁華街のブキットビンタンを通ってティティワンサへ走るモノレールです。2003年8月31日に開業しました。',[MT]),
('LRT Laluan Mutiara.*','ペナンLRTムティアラ線（建設中）','#1a8a8a','ペナン島の空港の側から、世界遺産の街ジョージタウン、海をこえて本土のペナンセントラルへ向かう線です。2025年に工事が始まりました。',[FU,RM],'2026年6月の時点で、全体の約9%まで進んでいます。'),
('Johor Bahru–Singapore.*','RTSリンク（ジョホールバル〜シンガポール・建設中）','#0a8a6a','ジョホールバルのブキットチャガーと、シンガポールのウッドランズノースを約5分で結ぶ、長さ約4kmの国境をこえる電車です。',[FU,WP('Woodlands North MRT station','Woodlands_North_MRT_station')],'2027年2月に開業する予定です。'),
('MRT 3 Circle Line|Bandar Malaysia HSR Station','クアラルンプールMRT環状線・高速鉄道の駅（計画）','#7a4fb0','クアラルンプールのまわりを1周する、長さ約51kmのMRT環状線（MRT3）と、シンガポールへの高速鉄道の計画のうち、登録されている部分です。',[FU]),
('Penang Hill Railway|Kereta Api Bukit Bendera','ペナンヒル鉄道（ケーブルカー）','#a03a3a','ペナン島の山ペナンヒルへ登るケーブルカーです。1923年に開業し、2011年に新しい車両に変わりました。',[WP('Penang Hill Railway','Penang_Hill_Railway')]),
('KLIA Aerotrain.*|APM','クアラルンプール空港の中の電車（エアロトレイン）','#6a8aa0','空港の本館とサテライトを結ぶ自動運転の電車です。1998年に走り始め、2023年に故障で止まりましたが、2025年7月に新しい車両で再開しました。'),
('Melaka Monorail|Putrajaya Monorail Tunnel|Laluan Putrajaya','マラッカ・プトラジャヤのモノレール跡','#7a7a9a','マラッカの川ぞいを短いあいだ走ったモノレールと、プトラジャヤで工事が途中で止まったモノレールの跡です。'),
('Port Klang - West Port|Pelabuhan Klang - West Port','ポートクラン西港線','#6a7a8a','ポートクランから、西の新しい港へ向かう貨物線です。'),
('Ekspres.*|Shuttle.*','KTM西海岸線（パダンベサール〜クアラルンプール〜ジョホールバル）'),('Jejak.*|Bukit Malawati.*|Spacewalk|Skyglide|Kek Lok Si.*','観光用の乗り物・小さな鉄道（マレーシア）','#8a7ab0','遊園地や寺、丘の上などの、観光用の小さな乗り物をまとめたものです。'),
('Teluk Intan.*|Former Teluk Intan.*','テロッアンソン線（タパーロード〜テルッインタン）'),('Tampin - [Mm]elaka.*|Melaka FMR.*','タンピン〜マラッカ線'),('Bahau.*','バハウ〜クアラピラー線'),('Ipoh-Falim.*','イポー〜トロノー線'),('KTM Pasir Gudang branch','パシルグダン港線'),
('KTM','駅や車庫の中の線（KTM）','#8a96a0','KTMの駅や車庫の中の線、工場などへの短い線をまとめたものです。'),('Jambatan.*|Laluan Kereta Api Lama|Perai River.*|KTM Laluan kereta api Pantai Barat|Terowong.*','KTM西海岸線（パダンベサール〜クアラルンプール〜ジョホールバル）'),('KTM Laluan kereta api Pantai Timur.*','KTM東海岸線（グマス〜クアラリピス〜トゥンパット）'),('สาย.*','KTM西海岸線（パダンベサール〜クアラルンプール〜ジョホールバル）')]
RMY=[dict(name='ジョホール木製鉄道',operator='ジョホール王国',color='#8a5a2a',status='abolished',text='レールも枕木も木でできていた、とても珍しい鉄道です。1869年に、ジョホールバルから北西のグヌンプライの山へ向けて造られ始めましたが、木がシロアリに食われるなどして、10kmほどで終わりました。'+AP,src=[WP('Johore Wooden Railway','Johore_Wooden_Railway')],stations=[['ジョホールバル',[103.757,1.456]],['グヌンプライの方面',[103.68,1.5]]]),
dict(name='サラワク鉄道（クチン）',operator='サラワク王国',color='#5a6a3a',status='abolished',text='白人の王ブルック家が治めたサラワク王国の都クチンから、南へ約16kmを走った、線路の幅1mの小さな鉄道です。1915年ごろに開業し、1931年に旅客列車がなくなりました。'+AP,stations=[['クチン',[110.343,1.559]],['3マイル',[110.33,1.517]],['7マイル',[110.33,1.465]],['10マイル',[110.33,1.42]]]),
dict(name='ペナンの路面電車',operator='ジョージタウン市',color='#a03a3a',status='abolished',text='ペナン島のジョージタウンを、1880年代に蒸気の車で始まり、1906年ごろから電車で走りました。1936年に廃止され、トロリーバスに変わりました。地図では、桟橋からアイルイタムへの線だけを描いています。'+AP,stations=[['ウェルド桟橋',[100.3435,5.4145]],['マガジン通り',[100.3305,5.4145]],['アイルイタム',[100.2785,5.4015]]]),
dict(name='クアラルンプール〜シンガポール高速鉄道（計画）',operator='',color='#7a2a9a',status='planned',text='クアラルンプールとシンガポールを約90分で結ぶ、長さ約350kmの高速鉄道の計画です。2016年に両国が合意しましたが、2021年1月に取りやめになりました。いまは、民間のお金で造る形で復活を考えています。'+AP,src=[WP('Kuala Lumpur–Singapore high-speed rail','Kuala_Lumpur%E2%80%93Singapore_high-speed_rail')],stations=[['バンダルマレーシア',[101.702,3.107]],['セパン・プトラジャヤ',[101.72,2.9]],['スレンバン',[101.86,2.68]],['マラッカ（アイルクロー）',[102.28,2.27]],['ムアル',[102.62,2.07]],['バトゥパハ',[102.93,1.88]],['イスカンダルプトリ',[103.63,1.43]],['ジュロンイースト',[103.742,1.333]]])]
ESTA=[(n,ll,'active') for n,ll in [('Kota Bharu',[102.2321,6.052]),('Pasir Puteh',[102.3671,5.807]),('Jerteh',[102.483,5.7013]),('Bandar Permaisuri',[102.7374,5.5213]),('Kuala Terengganu',[103.0973,5.174]),('Dungun',[103.3878,4.7338]),('Kemasik',[103.4221,4.5033]),('Chukai',[103.3823,4.2499]),('Kuantan Port City',[103.3453,3.9692]),('KotaSAS',[103.2945,3.8657]),('Paya Besar',[103.1221,3.747]),('Maran',[102.6631,3.5404]),('Temerloh',[102.3187,3.444]),('Bentong',[101.9129,3.4778]),('Terminal Bersepadu Gombak',[101.7237,3.2319])]]+[('Kapar',[101.3933,3.1182],'construction')]
# ---- シンガポール ----
SM=WP('Mass Rapid Transit (Singapore)','Mass_Rapid_Transit_(Singapore)')
LG=W('Land Transport Guru（2026年のまとめ）','https://landtransportguru.net/2026-year-in-review/')
KTS='KTMマレー鉄道の廃線（タンジョンパガー〜ウッドランズ）'
TSG=[('MRT East-West Line.*|East West Line|Changi East Depot','MRT東西線','#009645','西のトゥアスリンクから、都心を通って東のパシルリスへ走る線です。タナメラからチャンギ空港への支線があります。1987年12月に最初の区間が開業しました。',[SM]),
('MRT North-South Line.*|North South Line.*|Brickland','MRT南北線','#d42e12','シンガポールで最初に開業したMRTです。1987年11月7日にトアパヨ〜ヨーチューカンが走り始めました。いまは、ジュロンイーストから北をまわって南のマリーナサウスピアへ走ります。',[SM]),
('MRT North East Line.*|North East Line','MRT北東線','#9900aa','ハーバーフロントから、チャイナタウンを通って北東のプンゴルへ走る線です。2003年6月に開業しました。世界でも早い時期の、運転士のいない本格的な地下鉄です。2024年12月にプンゴルコーストまで延びました。',[SM]),
('MRT Circle Line.*|CCL.*','MRT環状線','#fa9e0d','街のまわりを走る線です。2009年5月に最初の区間が開業しました。2026年7月12日に、最後に残っていたケッペル、カントンメント、プリンスエドワードロードの3駅ができて、輪がつながりました。',[LG]),
('MRT Downtown Line.*|Downtown Line.*','MRTダウンタウン線','#005ec4','北西のブキパンジャンから、都心を通って東のエキスポへ走る線です。2013年12月に最初の区間が開業しました。',[SM,LG],'2026年12月26日に、エキスポからシーリン、スンゲイベドックまで延びる予定です。'),
('MRT Thomson.*|Thomson.*','MRTトムソン・イーストコースト線','#9d5b25','北のウッドランズノースから、オーチャード、マリーナベイを通って、東の海ぞいのベイショアへ走る線です。2020年1月に最初の区間が開業しました。',[LG,WP('Thomson–East Coast Line','Thomson%E2%80%93East_Coast_Line')],'2026年12月26日に、ベイショアからスンゲイベドックまで延びる予定です。'),
('Jurong Region Line.*','MRTジュロン・リージョン線（建設中）','#0099aa','西の住宅地や工業地帯、南洋理工大学を結ぶ、高架の線です。',[FU,WP('Jurong Region Line','Jurong_Region_Line')],'最初の区間は2028年の半ばに開業する予定です。'),
('Cross Island Line.*','MRTクロスアイランド線（建設中）','#97c616','島を東西に横切る、長さ50kmをこえる線です。',[SM],'最初の区間は2030年に開業する予定です。'),
('LRT Bukit Panjang.*|Bukit Panjang LRT','LRTブキパンジャン線','#718573','団地の中を走る、シンガポールで最初のLRTです。1999年11月に開業しました。',[SM]),
('LRT Sengkang.*','LRTセンカン線','#718573','センカンの団地をまわる、運転士のいない小さな電車です。2003年1月に開業しました。',[SM]),
('LRT Punggol.*','LRTプンゴル線','#718573','プンゴルの団地をまわる、運転士のいない小さな電車です。2005年1月に開業しました。',[SM]),
('Skytrain.*|Changi Terminal 5','チャンギ空港スカイトレイン','#6a8aa0','チャンギ空港のターミナルの間を走る、無料の自動運転の電車です。'),
('Sentosa Express','セントーサ・エクスプレス','#c05a9a','ビボシティから、遊園地やビーチのあるセントーサ島へ渡るモノレールです。2007年1月に開業しました。日本の日立製です。'),
('Old Sentosa Monorail','セントーサ島の昔のモノレール','#a07a9a','セントーサ島を1周していたモノレールの跡です。1982年に開業し、2005年に廃止されました。'),
('Johor Bahru–Singapore.*','RTSリンク（ジョホールバル〜シンガポール・建設中）','#0a8a6a','シンガポールのウッドランズノースと、マレーシアのジョホールバルを約5分で結ぶ、国境をこえる電車です。',[FU,WP('Woodlands North MRT station','Woodlands_North_MRT_station')],'2027年2月に開業する予定です。'),
('Former KTM .*Jurong.*|Maju Camp Tunnel','KTMジュロン線（廃線）','#7a6a3a','ブキティマから、新しくできたジュロン工業団地と港へ向かった、長さ約19kmの貨物線です。1966年3月4日に開業し、1990年代の半ばに廃止されました。クレメンティの森の中などに、線路や橋が残っています。',[WP('Jurong railway line','Jurong_railway_line'),W('シンガポール国立図書館（鉄道の歴史）','https://eresources.nlb.gov.sg/infopedia/articles/SIP_953_2005-01-25.html')]),
('.*Rail Corridor|名前の登録がない廃線（シンガポール）',KTS,'#8a3a2a','マレー鉄道が、国境のウッドランズから島を南北に通って、都心のタンジョンパガー駅へ走っていた線です。1903年に開業し、1932年にいまの形になりました。長い話し合いのすえ、2011年6月30日を最後にウッドランズから南が廃止されました。跡の約24kmは、緑の散歩道「レールコリドー」になっています。',[W('シンガポール国立図書館（鉄道の歴史）','https://eresources.nlb.gov.sg/infopedia/articles/SIP_953_2005-01-25.html')]),
('KTM','KTMシャトル・トゥブラウ（ウッドランズ〜ジョホールバル）','#1a3f8a','ウッドランズの検問所から、国境の堤（コーズウェイ）を渡ってジョホールバルへ行く、約5分の列車です。',[KT],'RTSリンクが開業したあと、なくなる予定です。')]
RSG=[dict(name='シンガポール〜クランジ鉄道の旧線（タンクロード〜ブキティマ）',operator='シンガポール政府鉄道',color='#6a4a8a',status='abolished',text='1903年1月1日に開業した、シンガポールで最初の鉄道の都心の側です。タンクロードの駅から、ニュートン、クルーニーを通ってブキティマへ走りました。1932年にタンジョンパガー駅への新しい線ができて廃止されました。'+AP,src=[W('シンガポール国立図書館（鉄道の歴史）','https://eresources.nlb.gov.sg/infopedia/articles/SIP_953_2005-01-25.html')],stations=[['タンクロード（シンガポール駅）',[103.8425,1.2935]],['ニュートン',[103.8385,1.312]],['クルーニー',[103.814,1.3185]],['ブキティマ',[103.783,1.335]]])]
CF=dict(la=(TLA,[],'',lambda k,e:LA.get(k),'ラオス語の表記',RLA,{}),mm=(TMM,WMM,MMATCH,mk,'ミャンマー語の表記',RMM,{}),my=(TMY,WMY,'KTM|Ekspres.*|Shuttle.*|名前の登録がない(鉄道|廃線|引込線・専用線)（マレーシア）|Kerteh.*|Teluk Intan.*|Tampin.*',yk,'現地の表記',RMY,{'East Coast Rail Link':ESTA}),sg=(TSG,[],'',sk,'英語の表記',RSG,{}))
CF['my'][-1].clear()
def d(a,b): return math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])
def ways(A,WAY):
    """町の位置を順にたどる線路の上の最短の道"""
    G={};E=[]
    for L in A:
        for p in L['paths']:
            c=[tuple(p['coords'][0])]
            for a,b in zip(p['coords'],p['coords'][1:]):   # 点の間を約500m以下にする
                n=max(1,int(d(a,b)/.005));c+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n)]+[tuple(b)]
            E+=[c[0],c[-1]]
            for a,b in zip(c,c[1:]): w=d(a,b);G.setdefault(a,{})[b]=w;G.setdefault(b,{})[a]=w
    E=sorted(set(E));N=list(G)
    from scipy.spatial import cKDTree
    KT_=cKDTree(N)
    for a in E:   # 切れ目と分岐をまたぐ
        for i in KT_.query_ball_point(a,.03):
            b=N[i];w=d(a,b)
            if b!=a and w<.03 and b not in G[a]: G[a][b]=G[b][a]=w*4+(.0005 if w<.004 else .003)
    out=[]
    for w in WAY:
        if not w[4]: continue
        P=[min(N,key=lambda n:d(n,q)) for q in w[4]];r=[]
        for q,n in zip(w[4],P):
            if d(q,n)>.05: print('  遠い点',w[0],q,round(d(q,n)*111),'km')
        for a,b in zip(P,P[1:]):
            D={a:0};B={};H=[(0,a)]
            while H:
                x,u=heapq.heappop(H)
                if u==b: break
                if x>D[u]: continue
                for v,z in G[u].items():
                    if x+z<D.get(v,1e9): D[v]=x+z;B[v]=u;heapq.heappush(H,(x+z,v))
            if b not in D: print('  つながらない',w[0],a,b);continue
            q=[b]
            while q[-1]!=a: q.append(B[q[-1]])
            q=q[::-1];s=d(a,b)*111;t=D[b]*111
            if t>s*2+8: print('  遠回り',w[0],a,b,round(s),round(t))
            r+=q[1:] if r else q
        from shapely.geometry import LineString
        if len(r)>1: out.append([w[0],[[round(x,4),round(y,4)] for x,y in LineString(r).simplify(.0008).coords]])
    return out
def make(r):
    T,WAY,MA,K,NT,RAW,ADD=CF[r];A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};miss=[];ng=[]
    wv={w[0]:{a:b for a,b in zip(('name','color','text','src','way','future'),w) if b and a!='way'} for w in WAY if w[1]};L.update(wv);tv={}
    for t in T:
        v={a:b for a,b in zip(('name','color','text','src','future','status'),t[1:]) if b}
        if len(v)>1: tv[v['name']]=v
    for l in A:
        k=l.get('native') or l['name']
        for t in T:
            if re.fullmatch(t[0],k) or re.fullmatch(t[0],l['name']): v=tv.get(t[1]) if len(t)>2 else wv.get(t[1]) or tv[t[1]];L[k]=v;break
        else:
            if '登録がない' not in l['name'] and not(MA and re.fullmatch(MA,k)) and not re.match('Turntable|Siding|Down |Former KTM',k): miss.append((k,l['status']))
        for b in l['branches']:
            for s in b['stations']:
                q=s.get('native') or s['name'];n=K(q,s.get('en'))
                if n: S[q]=dict(name=n)
                else: ng.append((q,s.get('en')))
    for n,q in ADD.items():
        for x,*_ in q: S[x]=dict(name=K(x,None))
    O=dict(script='en',native=NT,clipShrink=0,lines={**tv,**L},stations=S,drop=[k for k in {l.get('native') or l['name'] for l in A} if re.match('Turntable|Siding|Down ',k)],addRaw=RAW,addStations=ADD)
    if r=='mm': O['split']=[dict(match='名前の登録がない(鉄道|計画・建設中の線)（ミャンマー）',box=b,name='ミンブー〜アン〜シットウェー線') for b in([92,19,93.6,21.5],[93.6,19.4,94.86,20.24])]
    if r=='mm': O['split'].append(dict(match='名前の登録がない廃線（ミャンマー）',box=[97.76,22.9,98.5,23.4],name='ラーショー〜ムセ線（造りかけ）'))
    if r=='la': O['split']=[dict(match='名前の登録がない廃線（ラオス）',box=b,name=n) for b,n in(([104.7,17.3,105.8,17.8],TLA[-1][1]),)]
    if r=='my': O['split']=[dict(match='名前の登録がない計画・建設中の線（マレーシア）',box=[101.6,3.05,101.8,3.3],name='クアラルンプールMRT環状線・高速鉄道の駅（計画）'),dict(match='名前の登録がない廃線（マレーシア）',box=[100.6,4.83,100.735,4.856],name='ポートウェルド線（マレーシアで最初の鉄道）')]
    if MA: O['assign']=[dict(match=MA,lines=ways(A,WAY))]
    json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
    print(r,'駅',len(S),'読めない',ng[:40],'表にない線',miss)
    print('  '+' / '.join(f"{k if not re.search('[^ -~]',k) else ''}={v['name']}" for k,v in list(S.items())[::max(1,len(S)//110)]))
if __name__=='__main__':
    for r in sys.argv[1:]: make(r)
