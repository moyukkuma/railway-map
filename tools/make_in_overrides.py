"""インドの日本語名の表。python3 tools/make_in_overrides.py で src/overrides/in?.json に書き出す。
 線の名前と説明は src/in-lines.txt（駅の記号をたどって線路に割り当てる）。地下鉄・貨物専用線・廃線などは下の T（OSMの名前）で決める。"""
import json,math,re,sys,colorsys,hashlib
import sa_kana
from sa_kana import ROW,word,devanagari
from make_sea_overrides import W,WP
from make_sea2_overrides import R,FU,FA
ROW.setdefault('v',['ヴァ','ヴィ','ヴ','ヴェ','ヴォ'])
D=lambda s:dict(x.split('=') for x in s.replace('\n','').split('|') if x)
X=D('''Mumbai=ムンバイ|Delhi=デリー|New Delhi=ニューデリー|Howrah=ハウラー|Kolkata=コルカタ|Chennai=チェンナイ|Bengaluru=ベンガルール|Bangalore=ベンガルール|Hyderabad=ハイデラーバード|Secunderabad=セカンダラーバード|Pune=プネー|Agra=アーグラ|Jaipur=ジャイプル|Ahmedabad=アフマダーバード|Lucknow=ラクナウ|Kanpur=カーンプル|Prayagraj=プラヤーグラージ|Varanasi=ヴァーラーナシー|Banaras=バナーラス|Patna=パトナ|Ranchi=ラーンチー|Bhubaneswar=ブバネーシュワル|Visakhapatnam=ヴィシャーカパトナム|Vijayawada=ヴィジャヤワーダ|Thiruvananthapuram=ティルヴァナンタプラム|Kochi=コーチ|Ernakulam=エルナークラム|Kozhikode=コーリコード|Coimbatore=コーヤンブットゥール|Madurai=マドゥライ|Tiruchchirappalli=ティルッチラーパッリ|Tiruchirappalli=ティルッチラーパッリ|Mysuru=マイスール|Mysore=マイスール|Mangaluru=マンガルール|Hubballi=フッバッリ|Belagavi=ベラガーヴィ|Ballari=バッラーリ|Hosapete=ホサペーテ|Madgaon=マドガーオン|Vasco=ヴァスコ|Gama=ガマ|da=ダ|Nagpur=ナーグプル|Bhopal=ボーパール|Indore=インドール|Gwalior=グワーリヤル|Jabalpur=ジャバルプル|Jodhpur=ジョードプル|Jaisalmer=ジャイサルメール|Bikaner=ビーカーネール|Udaipur=ウダイプル|Ajmer=アジメール|Kota=コーター|Amritsar=アムリトサル|Chandigarh=チャンディーガル|Ludhiana=ルディヤーナー|Jalandhar=ジャランダル|Ambala=アンバーラー|Shimla=シムラー|Kalka=カールカー|Jammu=ジャンムー|Srinagar=シュリーナガル|Dehradun=デヘラードゥーン|Haridwar=ハリドワール|Rishikesh=リシケーシュ|Guwahati=グワーハーティー|Dibrugarh=ディブルーガル|Agartala=アガルタラ|Darjeeling=ダージリン|Darjiling=ダージリン|Siliguri=シリーグリー|Jalpaiguri=ジャルパーイーグリー|Surat=スーラト|Vadodara=ヴァドーダラー|Rajkot=ラージコート|Dwarka=ドワールカー|Nashik=ナーシク|Solapur=ソーラープル|Kolhapur=コールハープル|Raipur=ラーイプル|Bilaspur=ビラースプル|Tatanagar=ターターナガル|Sealdah=セアルダー|Kharagpur=カラグプル|Kanniyakumari=カンニヤークマリ|Rameswaram=ラーメーシュワラム|Puducherry=プドゥッチェーリ|Tirupati=ティルパティ|Salem=セーラム|Goa=ゴア|Udhagamandalam=ウダガマンダラム（ウーティー）|Coonoor=クヌール|Mettupalayam=メートゥッパーラヤム|Kollam=コッラム|Alappuzha=アーラップラ|Kottayam=コーッタヤム|Thrissur=トリシュール|Palakkad=パーラッカード|Shoranur=シュールナールール|Kannur=カンヌール|Kasaragod=カーサラゴード|Aluva=アールヴァ|Kayamkulam=カーヤンクラム|Thanjavur=タンジャーヴール|Kumbakonam=クンバコーナム|Chengalpattu=チェンガルパットゥ|Kanchipuram=カーンチープラム|Villupuram=ヴィッルプラム|Viluppuram=ヴィッルプラム|Katpadi=カートパーディ|Vellore=ヴェールール|Erode=イーロードゥ|Tiruppur=ティルップール|Nagercoil=ナーガルコーイル|Tirunelveli=ティルネルヴェーリ|Dindigul=ディンディッカル|Tuticorin=トゥーットゥックディ|Tenkasi=テンカーシ|Guntur=グントゥール|Tenali=テナーリ|Nellore=ネッルール|Kurnool=クルヌール|Guntakal=グンタカル|Warangal=ワランガル|Kazipet=カーズィーペート|Nizamabad=ニザーマーバード|Anantapur=アナンタプル|Rajahmundry=ラージャマヘーンドラヴァラム（ラージャムンドリー）|Kakinada=カーキナーダ|Machilipatnam=マチリーパトナム|Cuttack=カタック|Puri=プリー|Balasore=バレーシュワル（バーラーソール）|Sambalpur=サンバルプル|Rourkela=ラウルケーラー|Asansol=アーサンソール|Durgapur=ドゥルガープル|Dhanbad=ダンバード|Gaya=ガヤー|Bokaro=ボーカーロー|Barddhaman=バルッダマーン|Bandel=バーンデル|Malda=マールダー|Asarva=アサールヴァー|Itarsi=イターラシー|Mathura=マトゥラー|Aligarh=アリーガル|Moradabad=モーラーダーバード|Bareilly=バレーリー|Meerut=メーラト|Gorakhpur=ゴーラクプル|Ayodhya=アヨーディヤー|Jhansi=ジャーンシー|Virangana Lakshmibai Jhansi=ヴィーランガナー・ラクシュミーバーイー・ジャーンシー|Gurgaon=グルグラーム|Gurugram=グルグラーム|Faridabad=ファリーダーバード|Ghaziabad=ガーズィヤーバード|Noida=ノイダ|Thane=ターネー|Navi=ナヴィ|Kalyan=カリヤーン|Dadar=ダーダル|Bandra=バーンドラー|Andheri=アンデーリー|Borivali=ボーリーヴァリー|Virar=ヴィラール|Panvel=パンヴェール|Kurla=クルラー|Churchgate=チャーチゲート|Marine=マリーン|Lines=ラインズ|Charni=チャルニー|Grant=グラント|Reay=リー|Sandhurst=サンドハースト|Cotton=コットン|Green=グリーン|Lower=ロウアー|Parel=パレール|Elphinstone=エルフィンストーン|Matheran=マーテーラーン|Lonavala=ローナーワラー|Puratchi Thalaivar Dr. M.G. Ramachandran Central=チェンナイ中央（MGR中央）|Puratchi Thalaivar Dr. M.G. Ramachandran Central Railway Station=チェンナイ中央（MGR中央）|Krantivira Sangolli Rayanna Bengaluru=ベンガルール中央（KSR）|Pt. Deen Dayal Upadhyaya=デーンダヤール・ウパディヤーヤ（旧ムガルサラーイ）|Netaji SC Bose Gomoh=ネータージー・SC・ボース・ゴーモー|Bapudham Motihari=バープーダーム・モーティーハーリー|Bhasha Shahid Silchar=シルチャル|Shri Mata Vaishno Devi Katra=シュリー・マーター・ヴァイシュノー・デーヴィー・カトラー|Canara Bank Thrissur=トリシュール|Mumbai CSMT=ムンバイCSMT（チャトラパティ・シヴァージー・マハーラージ終点駅）|Dr. Ambedkar Nagar=ドクター・アンベードカル・ナガル（マウ）|Hazur Sahib Nanded=ハズール・サーヒブ・ナーンデード|Komagata Maru Budge Budge=コマガタ丸バッジ・バッジ|Shri Chatrapati Shahu Maharaj Terminus=コールハープル（シャーフー・マハーラージ終点駅）|Delhi Sarai Rohilla=デリー・サラーイ・ローヒッラー|Itwari=イトワーリー
|Road=ロード|Rd=ロード|Rd.=ロード|City=シティ|Cantonment=カントンメント|Cantt=カントンメント|Cantt.=カントンメント|Cant=カントンメント|Town=タウン|Central=セントラル|Terminus=ターミナス|Terminal=ターミナル|North=北|South=南|East=東|West=西|New=ニュー|Old=旧|Fort=フォート|Port=ポート|Harbour=ハーバー|Block=ブロック|Hut=信号場|Cabin=信号場|Outer=外側|Goods=貨物|Yard=操車場|Marshalling=操車場|Bridge=橋|Airport=空港|University=大学|College=カレッジ|School=学校|Hospital=病院|Stadium=スタジアム|Park=パーク|Garden=ガーデン|Gardens=ガーデンズ|Market=マーケット|Mall=モール|Colony=コロニー|Court=コート|Chowk=チョーク|Gate=ゲート|Hill=ヒル|Beach=ビーチ|Lake=レイク|Mill=ミル|Mills=ミルズ|Factory=工場|Steel=製鉄所|Plant=工場|Works=工場|Power=発電所|House=ハウス|Thermal=火力|Science=サイエンス|Tech=テック|Knowledge=ナレッジ|Sector=セクター|Phase=フェーズ|Block=ブロック|Metro=メトロ|Bus=バス|Stand=スタンド|Depot=車庫|Junction=ジャンクション|Temple=寺院|Fair=フェア|Golf=ゴルフ|Course=コース|Race=レース|Club=クラブ|Botanical=ボタニカル|Institute=研究所|High=ハイ|Civil=シビル|Secretariat=政府庁舎|Assembly=州議会|Highway=ハイウェイ|Circle=サークル|Square=スクエア|Cross=クロス|Dam=ダム|Sugar=シュガー|Salt=ソルト|Cement=セメント|Cotton=コットン|Red=レッド|Green=グリーン|White=ホワイト|Lal=ラール|Quila=キラー|Mahatma=マハートマー|Gandhi=ガーンディー|Gandhinagar=ガーンディーナガル|Nehru=ネルー|Rajiv=ラージーヴ|Indira=インディラー|Subhash=スバーシュ|Dayal=ダヤール|Sri=シュリー|Shri=シュリー|Shree=シュリー|St=セント|St.=セント|Dr=ドクター|Dr.=ドクター|of=オブ|and=・|&=・|the=ザ|Nagar=ナガル|Pur=プル|Ganj=ガンジ|Garh=ガル|Jn=ジャンクション|Jn.=ジャンクション|Digha=ディーガー|Goalpara=ゴールパーラー|Mirzapur=ミルザープル|Ghum=グーム|Ghoom=グーム|Kurseong=カルシヤン|Sivok=シボク|Rangpo=ラングポ|Naihati=ナイハーティー|Cochin=コーチン|Bhavnagar=バーヴナガル|Junagadh=ジューナーガド|Porbandar=ポールバンダル|Veraval=ヴェーラーヴァル|Somnath=ソームナート|Bhuj=ブジ|Okha=オーカー|Gondia=ゴーンディヤー|Wardha=ワルダー|Sevagram=セーワーグラーム|Balharshah=バッラールシャー|Manmad=マンマード|Aurangabad=オーランガーバード|Chhatrapati Sambhajinagar=チャトラパティ・サンバージーナガル（オーランガーバード）|Raxaul=ラクソール|Muzaffarpur=ムザッファルプル|Samastipur=サマスティプル|Darbhanga=ダルバンガー|Barauni=バラウニー|Katihar=カティハール|Hajipur=ハージープル|Chhapra=チャプラー|Sonpur=ソーンプル|Una=ウーナー|Katni=カトニー|Satna=サトナー|Rewa=リーワー|Khajuraho=カジュラーホー|Durg=ドゥルグ|Korba=コルバー|Konkan=コンカン|Karwar=カールワール|Udupi=ウドゥピ|Ratnagiri=ラトナーギリ|Kudal=クダール|Thivim=ティヴィム|Karmali=カルマリ|Hassan=ハーサン|Shivamogga=シヴァモッガ|Tumakuru=トゥマクール|Davanagere=ダーヴァナゲレ|Vijayapura=ヴィジャヤプラ|Kalaburagi=カラブラギ|Raichur=ラーイチュール|Bidar=ビーダル|Guruvayur=グルヴァーユール|Tirur=ティルール|Punalur=プナルール|Sengottai=センゴーッタイ|Palani=パラニ|Pollachi=ポッラーッチ|Karur=カルール|Namakkal=ナーマッカル|Kolar=コーラール|Hosur=ホスール|Bangarpet=バンガーラペーッテ|Jolarpettai=ジョーラールペーッタイ|Arakkonam=アラッコーナム|Tambaram=ターンバラム|Egmore=エグモア|Perambur=ペランブール|Royapuram=ローヤプラム|Washermanpet=ワッシャーマンペート|St Thomas Mount=セント・トーマス・マウント|Guindy=ギンディー|Mambalam=マンバラム|Saidapet=サイダーペーッタイ|Rly=|Rail=|Railway=|Station=|u/c=|(NG)=|NG=|MG=|BG=''')
X.update(D('''Marg=マールグ|Buzurg=ブズルグ|Adarsh=アーダルシュ|Anandamayee=アーナンダマイー|Andrews=アンドリューズ|Anupshahr=アヌープシャハル|Belvedere=ベルヴェデーレ|Towers=タワーズ|Buffer=車止め|Stop=ストップ|Chintpurni=チントプルニー|District=地方|Mill=ミル|Doaba=ドーアーバー|Daoba=ドーアーバー|Express=エクスプレス|Ramakrishna=ラーマクリシュナ|Ashram=アーシュラム|Shahr=シャハル|Nawanshahr=ナワーンシャハル|Sardarshahr=サルダールシャハル|Ramsingh=ラームシング|Satguru=サットグル|Shaheed=シャヒード|Sthal=スタル|Sindhi=シンディー|Camp=キャンプ|Winch=ウィンチ|Extn=延長|Flyover=高架橋|Bridge=ブリッジ|Left=左|Bank=岸|Dham=ダーム|Ramp=地上への出口|Pt=パンディト|Prasad=プラサード|Bismil=ビスミル|SUBEDARGANJ=スーベーダールガンジ|PARKHAM=パルカム|Vrindavan=ヴリンダーヴァン|Vrindaban=ヴリンダーヴァン|Vyasnagar=ヴィヤースナガル|Kshetra=クシェートラ|Bansh=バーンシュ|Baria=ベーリヤー|Bissamcuttack=ビッサムカタック|Hridaypur=フリダイプル|Light=軽便|Mother's=マザーズ|Wax=ワックス|Museum=博物館|PMCH=PMCH|Rajendra=ラージェーンドラ|Patliputra=パートリプトラ|rack=荷役|point=場|BEML=BEML|Butt=バット|Castle=キャッスル|Rock=ロック|Silk=シルク|Board=ボード|Speed=スピード|Freedom=フリーダム|Fighters'=ファイターズ|Bypass=バイパス|Greenways=グリーンウェイズ|Layout=レイアウト|Infosys=インフォシス|Foundation=財団|Konappana=コーナッパナ|Agrahara=アグラハーラ|KPHB=KPHB|HRBR=HRBR|State=州|Transport=交通|Corporation=公社|Milk=ミルク|Parade=パレード|Grounds=グラウンズ|Roads=ロード|Raidurg=ラーイドゥルグ|Rayadurg=ラーヤドゥルガ|Hebbal=ヘッバール|Nagashettyhalli=ナーガシェッティハッリ|Shettyhalli=シェッティハッリ|Sircilla=シルシッラ|Stuartpuram=ストゥアートプラム|Tsunduru=ツンドゥール|Vadakara=ヴァダカラ|Vriddhachalam=ヴルッダーチャラム|Vyasa=ヴィヤーサ|Whitefield=ホワイトフィールド|Chirayinkeezhu=チラインキール|Edamann=エーダマン|Gangavathi=ガンガーヴァティ|Karunagapalli=カルナーガッパッリ|Poonamallee=プーナマッリ|Porur=ポールール|APMC=APMC|JVLR=JVLR|Commerce=コマース|Six=シックス|Congress=コングレス|GIFT=GIFT|Engineers=技術者会館|Disused=使われていない|station=駅|MIDC=MIDC|MTNL=MTNL|Nhava=ナーヴァー|Sheva=シェーヴァー|Bhavan=バヴァン|PCMC=PCMC|SEEPZ=SEEPZ|SNDT=SNDT|Sports=スポーツ|Complex=コンプレックス|Chhatrapati=チャトラパティ|Shiv=シヴ|Mahalunge=マハールンゲ|Siddhpur=シッドプル|Sindhudurg=シンドゥドゥルグ|Vyara=ヴィヤーラー|Western=ウェスタン|IL&FS=IL&FS|CSMT=CSMT|AIIMS=全インド医科大学（AIIMS）|ISBT=長距離バスターミナル（ISBT）|NSEZ=NSEZ|Jyotisar=ジョーティサル|Jwalapur=ジュワーラープル|Jnanabharathi=ジュニャーナバーラティ|Jnanabharati=ジュニャーナバーラティ|Jyotirindra=ジョーティリンドラ|Junction=ジャンクション|Nagpur=ナーグプル|Mhasavad=ムハサヴァド|Modlimb=モードニンブ|Jalamb=ジャラーンブ|Kalamb=カランブ|Kuslamb=クスランブ|Kampur=カームプル|Jugijan=ジュギジャーン|LNJP=LNJP|SKIMS=SKIMS|NSIC=NSIC|N.H.P.C.=NHPC|CMBT=チェンナイ郊外バスターミナル（CMBT）|KSR=KSR|ROB=跨線橋|Paradise=パラダイス|Secretariat=政府庁舎|Trade=トレード|Centre=センター|Center=センター|Capital=キャピタル|Ground=グラウンド|Supreme=最高|Udyog=ウドヨーグ|Bhawan=バワン|International=国際|Domestic=国内線|T1=T1|Expressway=エクスプレスウェイ|Electronic=エレクトロニック|Millennium=ミレニアム|World=ワールド|Financial=金融|Government=政府|Estate=エステート|Thousand=サウザンド|Lights=ライツ|Little=リトル|LIC=LIC|High=ハイ|Lighthouse=ライトハウス|Light=ライト'''));X['Light Railway']='軽便鉄道'
X={k:v for k,v in X.items() if k.strip()}
def K(q,en,hi=None):
    e=re.sub(r'\s*[\[(].*?[\])]\s*',' ',(en or q)).strip();e=re.sub(r'\b(P\.H\.|B\.H\.|Ph|Sdg|u/c)\s*$','',e).strip()
    if e in X and X[e]: return X[e]
    e=re.sub(r'\b(Railway Station|Railway|Metro Station|metro station|Station|station|Halt|H\.?S?\.?$)\b','',e).strip(' ,-');j=''
    m=re.search(r"\s+(Junction|Juncion|Jucti?on|Junct|Jn\.?|JN)$",e)
    if m: e=e[:m.start()].strip();j='・ジャンクション'
    if e in X and X[e]: return X[e]+j
    if hi:
        h=re.sub(r'\s*\(.*?\)|जंक्शन|जं\.?|स्टेशन|रेलवे|हॉल्ट|हाल्ट','',hi).strip();HW={'रोड':'ロード','सिटी':'シティ','कैंट':'カントンメント','छावनी':'カントンメント','टाउन':'タウン','न्यू':'ニュー','सेक्टर':'セクター','नगर':'ナガル','पार्क':'パーク','चौक':'チョーク','एयरपोर्ट':'空港'}
        ew=e.split();hw=h.split();o=[]
        if hw and all(re.search('[ऀ-ॿ]',w) for w in hw):
            for i,w in enumerate(hw):
                x=X.get(ew[i]) if len(ew)==len(hw) and i<len(ew) else None
                o.append(HW.get(w) or x or devanagari(w) or '')
            if all(o): return '・'.join(o)+j
    o=[]
    for w in re.split(r"[\s\-–/_,]+",e):
        w=w.strip("'’()\"")
        if not w: continue
        y=X.get(w) or X.get(w.strip('.')) or X.get(w.capitalize())
        if w in X and not X[w]: continue
        if not y:
            if re.search('[ঀ-৿]',w): y=sa_kana.bengali(w)
            elif re.search('[ऀ-ॿ]',w): y=devanagari(w)
            elif re.fullmatch(r"[\dA-Z.&']+",w) and (len(w)<4 or re.search(r'\d',w)): y=w
            else:
                z=re.sub('zh','l',w.lower().replace("'",''));z=re.sub('^([jkgct])h(?=[aeiou])',r'\1h',z);y=word(z)
                if not y: z=re.sub('jy','j',re.sub('vy','viy',re.sub('mh','m',re.sub('tanr$','tar',z))));y=word(z) or word(re.sub(r'([bdgkpstvm])([a-z])(?=[^aeiou])',r'\1\2',re.sub(r'(?<=[^aeiou])([^aeiouh])(?=[^aeiouhy])',r'u\1',z)))
                if y: y=re.sub('^ウ([ィェァ])',lambda m:'ヴ'+m[1],y) if z[0]=='v' else y;y=('ヴァ'+y[1:]) if z[0]=='v' and y[0]=='ワ' else y
        if not y: return None
        o.append(y)
    return ('・'.join(o)+j).replace('・・','・').replace('ムマ','ンマ') if o else None
def col(n):
    h=int(hashlib.md5(n.encode()).hexdigest()[:6],16);r,g,b=colorsys.hls_to_rgb((h%97)/97,.30+.02*(h//97%6),.45+.05*(h//600%6));return '#%02x%02x%02x'%tuple(int(255*x) for x in(r,g,b))
IR=WP('Indian Railways','Indian_Railways');LD=WP('Urban rail transit in India','Urban_rail_transit_in_India')
Z=dict(inn='インド北部',inc='インド中部',ine='インド東部',ini='インド北東部',ins='インド南部',inw='インド西部')
exec(open(R+'../tools/in_table.py').read())
def main(rs):
    import in_ways as inways
    import os
    if os.environ.get('WAYS')!='0': TT,o=inways.ways();json.dump([[t[0],t[2],t[3]] for t in TT],open('/tmp/inT.json','w'));json.dump(o,open('/tmp/inw.json','w'))
    TT=json.load(open('/tmp/inT.json'));o=json.load(open('/tmp/inw.json'))
    HI={}
    for v in json.load(open(R+'in-names-hi.json')).values():
        for n,x,y,h in v:
            if h and n: HI.setdefault(n,h)
    from shapely.geometry import LineString,box
    for r in rs:
        T=TR[r];A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};auto=[];miss=[];ng=set();spec=[]
        for n,t,f in TT: L[n]=dict(name=n,color=COLOR.get(n) or col(n),text=t,src=[IR],**(dict(future=f) if f else {}))
        tv={t[1]:{a:b for a,b in zip(('name','color','text','src','future','status'),t[1:]) if b} for t in T if t[2]}
        for v in tv.values(): v['src']=[IR]
        DR=[]
        for l in A:
            k=l.get('native') or l['name'];nm=[k,l['name']]
            if '登録がない' in l['name'] and '路面電車' not in l['name'] and '地下鉄' not in l['name']: continue
            for t in T:
                if any(re.fullmatch(t[0],x.replace('\xa0',' ')) for x in nm):
                    spec.append(k);L[k]=tv.get(t[1]) or L[t[1]]
                    if t[1]=='DROP': DR.append(k)
                    break
            else:
                if l['status'] not in('active','freight') or l['kind'] not in('rail','narrow_gauge'): miss.append((k,l['status'],l['kind']))
        for l in A:   # 表の線から離れた残りの区間は「A - B railway」の形から「A〜B線」と名付ける
            k=l.get('native') or l['name']
            if k in L or '登録がない' in l['name']: continue
            q=re.sub(r'\(.*?\)|(?i:\b(new|bg|mg|ng|broad|narrow|gauge|single|electric|railway|rail|lines?|route|main|mainline|branch|section|link|project|chord|loop|track|spur|relief|converted ex.|electrified|via|running|under|construction|partially|in|variant|network)\b)','',k);p=[x.strip(' .,') for x in re.split(r'\s+[-–/]\s*|\s*[-–/]\s+|–|(?<=[a-z])-(?=[A-Z])',q) if x.strip(' .,')][:3]
            z=[K(x,x) for x in p]
            if all(z) and len(z)>1: L[k]=dict(name='〜'.join(re.sub('・ジャンクション','',x) for x in z)+'線',color=col(k),text='OpenStreetMapに登録されている線の、上の幹線・支線からはなれた区間です。',src=[IR]);auto.append((k,L[k]['name']))
            else: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='駅を通らない近道や、列車が行きちがうための線など、短い区間をまとめたものです。');auto.append((k,'短'))
        for l in A:
            for b in l['branches']:
                for s in b['stations']:
                    q=s.get('native') or s['name'];n=K(q,s.get('en') or (s['name'] if re.search('[a-z]',s['name']) else None),HI.get(q) or HI.get(s.get('en')))
                    if n: S[q]=dict(name=n)
                    else: ng.add((q,s.get('en')))
        for m,b,n in SP[r]: v=next(t for t in T if re.fullmatch(t[0],n));L[n]=tv[v[1]]
        bb=[x for l in A for p in l['paths'] for x in p['coords']];B=box(min(x for x,_ in bb),min(y for _,y in bb),max(x for x,_ in bb),max(y for _,y in bb))
        sp='|'.join(re.escape(k) for k in set(spec)|{l.get('native') or l['name'] for l in A for m,_,_ in SP[r] if re.fullmatch(m,l.get('native') or l['name'])})
        other=[f'名前の登録がない{x}（{Z[r]}）' for x in('引込線・専用線','廃線','地下鉄','ライトレール','路面電車','ケーブルカー','モノレール')]
        O=dict(dropStations=[q for q,_ in ng],script='en',native='現地の表記',clipShrink=0,lines={**{k:v for k,v in tv.items() if k!='DROP'},**L},stations=S,drop=DR,addRaw=[{k:v for k,v in a.items() if k!='r'} for a in RAW if a['r']==r],split=[dict(match=m,box=b,name=n) for m,b,n in SP[r]],addStations={},assign=[dict(match='(?!(?:'+sp+'|'+'|'.join(map(re.escape,other))+')$).*',lines=[x for x in o if LineString(x[1]).intersects(B)],tol=.02)])
        json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        import localize   # 残りが短い自動の名前は「短い線」にまとめる
        X_={x['name']:sum(LineString(p['coords']).length for p in x['paths'])*105 for x in localize.apply(R+'..',r,A)};keep=[]
        for k,n in auto:
            if n!='短' and X_.get(n,0)<14: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='駅を通らない近道や、列車が行きちがうための線など、短い区間をまとめたものです。');O['lines'][k]=L[k]
            elif n!='短': keep.append((k,n,round(X_[n])))
        json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0);print('自動の名前',keep)
        print('##',r,'駅',len(S),'読めない',sorted(ng)[:60],'\n 表にない',miss)
if __name__=='__main__': main(sys.argv[1:] or list(Z))
