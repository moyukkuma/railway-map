"""北ヨーロッパ・バルト三国・カフカス・中央アジアの駅名の読み。  name(地域, 名前, 英語名)"""
import re
from eu_kana import syl,COL,ROW,_t,simple
def out(w,lang='x'):
    """小文字の音の列 → カナ。':' は長い母音、大文字は ROW の記号（S シャ Z ジャ C チャ N ニャ c ツァ）"""
    L=[]
    for c in re.sub(r'(?<=[aiueoy:])([bcdfghjklmprstvzSCZ])\1(?=[aiueoy])',r'Q\1',w):
        if c in COL: L.append((c,0,0))
        elif c==':' and L and isinstance(L[-1],tuple): L[-1]=(L[-1][0],1,0)
        elif c=='Q': L.append('Q')
        elif c in ROW: L.append(c)
    o='';b=[]
    for c in L+['Q']:
        if c=='Q':
            if b: o+=syl(b,lang)
            o+='ッ';b=[]
        else: b.append(c)
    o=o[:-1];return re.sub('ッ(?=[ラリルレロナニヌネノマミムメモヤユヨワ]|$)','',o)
def sub(w,R):
    for a,b in R: w=re.sub(a,b,w)
    return w
SV=[('th','t'),('^gö','jo:'),('berg(?=s|$)','beri'),('borg(?=s|$)','bori'),('torp$','torup'),('stad$','sutaad'),('sjö$','S@'),('(?:stj|skj|sch|sj|tj|kj)','S'),('sk(?=[eiyäö])','S'),('^k(?=[eiyäö])','S'),('^g(?=[eiyäö])','j'),('(?:^|(?<=s))(?:hj|lj|gj|dj)','j'),('rg$|rg(?=s)','ri'),('lg$','li'),('ck','kk'),('ch','k'),('ph','f'),('c(?=[eiy])','s'),('c','k'),('qv|qu','kv'),('w','v'),('z','s'),('x','ks'),('åå?','o:'),('ä','e'),('ö','e'),('é','e'),('ü','y'),('@','e'),('aad','a:do'),('ng(?=[^aeiouyk]|$)','ng'),('h(?=[^aeiouy]|$)','')]
NO=[('th','t'),('aa','å'),('skj|kj|tj|sj|sch','S'),('sk(?=[iy]|øy|ei)','S'),('^k(?=[iy])','S'),('^g(?=[iy])|gj|hj','j'),('hv','v'),('(?<=[aeiouyåæø])gg$','g'),('und(?=s|$)','un'),('land(?=s|$)','lan'),('strand','stran'),('vold','vol'),('fjell','fjel'),('(?<=[aeiouyåæø])d$',''),('et$','e'),('ei|ey','ai'),('øy','oi'),('ø$','o'),('ø','e'),('æ','e'),('å','o:'),('ck','kk'),('ch','k'),('c(?=[eiy])','s'),('c','k'),('w','v'),('z','s'),('x','ks'),('q','k'),('é','e'),('ö','e'),('ä','e'),('h(?=[^aeiouy]|$)','')]
DA=[('th','t'),('aa','å'),('borg(?=s|$)','bo:'),('b(?:j)?erg(?=s|$)','bea'),('bjerg','bjea'),('havn','haun'),('høj','hoi'),('vej(?=en|s|$)','vai'),('gade','ge:ze'),('gård(?:en)?','go:'),('skov','skou'),('lev$','leu'),('sted','stez'),('st?rup$',lambda m:'strop' if m[0][1]=='t' else 'srop'),('rup$','rop'),('lund','lun'),('strand','stran'),('land','lan'),('kilde','kile'),('sund','sun'),('holt$','hoLt'),('(?<=[lnr])d(?=[e]?$)',''),('(?<=[aeiouyåæø])d$','z'),('(?<=[aeiouyæø])g(?=e|$)',''),('hv','v'),('hj','j'),('gj','g'),('kj','k'),('sj','S'),('by$','by'),('ev$','eu'),('av(?=n|$|l)','au'),('ov$','ou'),('ej','ai'),('øj|øg','oi'),('ø$','o'),('ø','e'),('æ','e'),('å','o:'),('(?<=[^aeiouy ])er$','a'),('er(?=[bcdfghjklmnprstv])','ea'),('ck','k'),('ch','k'),('c(?=[eiy])','s'),('c','k'),('w','v'),('z','s'),('x','ks'),('q','k'),('é','e'),('ö','e'),('ä','e'),('ü','y'),('L','l'),(r'([bdfgklmnprst])\1',r'\1'),('h(?=[^aeiouy]|$)','')]
FI=[('ts','①'),('ä','a'),('ö','o'),('å','o'),('ie','ie'),('uo','uo'),(r'([aeiouy])\1',r'\1:'),('ng','ng'),('nk','nk'),('c','k'),('w','v'),('x','ks'),('q','k'),('z','c'),('š','S'),('①','c')]
ET=[('ts','①'),('õ','o'),('ä','a'),('ö','o'),('ü','y'),('š','S'),('ž','Z'),(r'([aeiouy])\1',r'\1:'),('c','k'),('w','v'),('x','ks'),('z','c'),('h(?=[^aeiouy]|$)',''),('①','c')]
LV=[('ts','c'),('ā','a:'),('ē','e:'),('ī','i:'),('ū','u:'),('ie','ie'),('dž','Z'),('dz','z'),('š','S'),('ž','Z'),('č','C'),('ķ(?=[aeiou])','kj'),('ķ','ki'),('ģ(?=[aeiou])','gj'),('ģ','gi'),('ļ(?=[aeiou])','lj'),('ļ','l'),('ņ','N'),('w','v'),('x','ks')]
LT=[('ts','c'),('ū','u:'),('ų','u:'),('į','i:'),('y','i:'),('ą','a:'),('ę','e:'),('ė','e:'),('dž','Z'),('dz','z'),('š','S'),('ž','Z'),('č','C'),('ch','h'),('(?<=[bcdfgklmnprstvzSZC])i(?=[aouą])','j'),('jo:','jo'),('w','v'),('x','ks')]
AZ=[('ə','a'),('ı','u'),('ö','o'),('ü','y'),('ğ(?=[aeiou])','g'),('ğ','g'),('ş','S'),('ç','C'),('c','Z'),('j','Z'),('y(?=[aeiou])','j'),('y','i'),('x','h'),('q','g'),('w','v')]
TM=[('ý(?=[aeiouy])','j'),('ý','i'),('y','u'),('ä','a'),('ö','o'),('ü','Y'),('ň','n'),('ş','S'),('ç','C'),('ž|j','Z'),('w','v'),('x','h'),('Y','y')]
UZ=[("[oO][ʻʼ'‘’`]",'o'),("g[ʻʼ'‘’`]",'g'),("[ʻʼ'‘’`]",''),('zh','Z'),('sh','S'),('ch','C'),('ng(?=[^aeiou]|$)','ng'),('j','Z'),('y(?=[aeiou])','j'),('y','i'),('x','h'),('q','k'),('w','v'),('c','k')]
GE=dict(zip('აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ',"a b g d e v z t i k l m n o p Z r s t u p k g k S C c z c C h Z h".split()))
AM=dict(zip('աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆև',"a b g d e z e u t Z i l h c k h z g C m j n S o C p Z r s v t r c v p k o f ev".split()))
KZ=str.maketrans(dict(zip('қғңүұәөһіҷҳӣӯўҝєѳъ','кгнууаохижхиуукеоъ')))
W=dict(
se=_t("""Stockholm=ストックホルム|Stockholms=ストックホルム|Göteborg=ヨーテボリ|Göteborgs=ヨーテボリ|Malmö=マルメ|Uppsala=ウプサラ|Kiruna=キルナ|Gävle=イェヴレ|Örebro=エレブルー|Jönköping=ヨンショーピング|Norrköping=ノルシェーピング|Linköping=リンシェーピング|Nyköping=ニュシェーピング|Söderköping=セーデルシェーピング|Lidköping=リドシェーピング|Köping=シェーピング|Falköping=ファルシェーピング|Enköping=エンシェーピング|Västerås=ヴェステロース|Borås=ボロース|Luleå=ルレオ|Umeå=ウメオ|Piteå=ピテオ|Skellefteå=シェレフテオ|Sundsvall=スンツヴァル|Östersund=エステルスンド|Lund=ルンド|Karlstad=カールスタード|Kristianstad=クリシャンスタード|Halmstad=ハルムスタード|Helsingborg=ヘルシンボリ|Kalmar=カルマル|Växjö=ヴェクショー|Trollhättan=トロルヘッタン|Södertälje=セーデルテリエ|Boden=ボーデン|Gällivare=イェリヴァレ|Solna=ソルナ|Kista=シスタ|Slussen=スルッセン|station=駅|Station=駅|centralstation=中央|Centralstation=中央|Centralen=中央|central=中央|Central=中央|C=中央|torg=広場|Torg=広場|torget=広場|sjukhus=病院|Sjukhuset=病院|Sjukhus=病院|centrum=中心|Centrum=中心|Resecentrum=総合駅|resecentrum=総合駅|Norra=北|norra=北|Södra=南|södra=南|Östra=東|östra=東|Västra=西|västra=西|Gamla=旧|Nya=新|kyrka=教会|Universitetet=大学|Universitet=大学|Flygplats=空港|flygplats=空港|hållplats=|Hamn=港|hamn=港|gård=ゴード|Stora=ストゥーラ|Lilla=リッラ|Skeppsbron=スケップスブローン|och=・|Museum=博物館|museum=博物館|Hagsätra=ハグセートラ"""),
no=_t("""Oslo=オスロ|Bergen=ベルゲン|Trondheim=トロンハイム|Stavanger=スタヴァンゲル|Drammen=ドランメン|Bodø=ボードー|Narvik=ナルヴィク|Lillehammer=リレハンメル|Kristiansand=クリスチャンサン|Fredrikstad=フレドリクスタ|Skien=シーエン|Hamar=ハーマル|Eidsvoll=アイツヴォル|Voss=ヴォス|Myrdal=ミュルダール|Flåm=フロム|Åndalsnes=オンダルスネス|Holmenkollen=ホルメンコーレン|Jernbanetorget=ヤーンバーネトルゲ（鉄道広場）|stasjon=駅|Stasjon=駅|holdeplass=|Gamle=旧|Nye=新|Nordre=北|Søndre=南|Østre=東|Vestre=西|Nord=北|Syd=南|Sør=南|Øst=東|Vest=西|torg=広場|Torg=広場|torv=広場|kirke=教会|sykehus=病院|sykehuset=病院|lufthavn=空港|Lufthavn=空港|skole=学校|sentrum=中心|og=・|S=中央|plass=広場|plads=広場|gate=通り|vei=通り|veg=通り|Museum=博物館"""),
dk=_t("""København=コペンハーゲン|Københavns=コペンハーゲン|Aarhus=オーフス|Odense=オーデンセ|Aalborg=オールボー|Esbjerg=エスビャウ|Randers=ラナース|Kolding=コリング|Horsens=ホーセンス|Vejle=ヴァイレ|Roskilde=ロスキレ|Helsingør=ヘルシンゲル|Herning=ヘアニング|Hillerød=ヒレレズ|Næstved=ネストヴェズ|Fredericia=フレゼリシア|Køge=ケーエ|Holstebro=ホルステブロ|Viborg=ヴィボー|Nyborg=ニュボー|Korsør=コセーア|Gedser=ゲサー|Frederikshavn=フレゼリクスハウン|Hirtshals=ヒアツハルス|Skagen=スケーエン|Tønder=テナー|Ribe=リーベ|Struer=ストルーア|Skive=スキーヴェ|Thisted=ティステズ|Nørreport=ネアポート|Østerport=エスターポート|Vesterport=ヴェスターポート|Frederiksberg=フレゼリクスベア|Kastrup=カストロプ|Lufthavnen=空港|Lufthavn=空港|Hovedbanegård=中央|H=中央|Centralstation=中央|Station=駅|station=駅|trinbræt=|Trinbræt=|Nord=北|Nordre=北|Syd=南|Søndre=南|Øst=東|Østre=東|Vest=西|Vestre=西|Nørre=ネレ|Sønder=セナー|Øster=エスター|Vester=ヴェスター|Store=ストーレ|Lille=リレ|Ny=ニュー|Gammel=旧|Gl=旧|By=市街|Torv=広場|torv=広場|Plads=広場|Rådhusplads=市庁舎広場|Hospital=病院|Universitet=大学|Universitetshospital=大学病院|Havn=港|Kirke=教会|Skole=学校|og=・|Strand=ストラン|Nyhavn=ニューハウン|Tivoli=チボリ"""),
fi=_t("""Helsinki=ヘルシンキ|Helsingin=ヘルシンキ|Tampere=タンペレ|Tampereen=タンペレ|Turku=トゥルク|Turun=トゥルク|Oulu=オウル|Rovaniemi=ロヴァニエミ|Kuopio=クオピオ|Lahti=ラハティ|Kouvola=コウヴォラ|Vaasa=ヴァーサ|Pori=ポリ|Kotka=コトカ|Kemi=ケミ|Tornio=トルニオ|Joensuu=ヨエンスー|satama=港|Satama=港|asema=駅|Asema=駅|rautatieasema=駅|Rautatieasema=中央駅|rautatientori=鉄道広場|Rautatientori=鉄道広場|lentoasema=空港|Lentoasema=空港|tori=広場|katu=通り|puisto=公園|puistotie=公園通り|sairaala=病院|Sairaala=病院|Yliopisto=大学|yliopisto=大学|kirkko=教会|Vanha=旧|Uusi=新|linja=線|Kauppatori=市場広場|entinen=旧|Kauppakorkeakoulut=商科大学|Eläintarha=動物園|Ylioppilastalo=学生会館|Kansallismuseo=国立博物館|Ooppera=オペラ|varikko=車庫"""),
ee=_t("""Tallinn=タリン|Tallinna=タリン|Tartu=タルトゥ|Narva=ナルヴァ|Pärnu=パルヌ|Tallinn-Väike=タリン・ヴァイケ|Väike=ヴァイケ|jaam=駅|raudteejaam=駅|Balti=バルト|Lennujaam=空港|Vana=旧|Uus=新|Sadam=港|sadam=港|haigla=病院|väljak=広場|tänav=通り|park=公園|peatus=|Kesklinn=中心街|Hobujaama=ホブヤーマ|kabel=|depoo=車庫|Vabaduse=自由|Keskturg=中央市場"""),
lv=_t("""Rīga=リガ|Rīgas=リガ|Daugavpils=ダウガウピルス|Liepāja=リエパーヤ|Jelgava=イェルガヴァ|Jūrmala=ユールマラ|Ventspils=ヴェンツピルス|Valmiera=ヴァルミエラ|Sigulda=シグルダ|Centrāltirgus=中央市場|Centrālā=中央|centrālā=中央|stacija=駅|Stacija=駅|iela=通り|laukums=広場|tilts=橋|parks=公園|slimnīca=病院|osta=港|Osta=港|depo=車庫|tirgus=市場|Jaunā=新|Vecā=旧|Lidosta=空港|universitāte=大学|Universitāte=大学|kapi=墓地|tornis=塔|skola=学校|Zooloģiskais=動物園|dārzs=庭|demo="""),
lt=_t("""Vilnius=ヴィリニュス|Vilniaus=ヴィリニュス|Kaunas=カウナス|Kauno=カウナス|Klaipėda=クライペダ|Šiauliai=シャウレイ|Panevėžys=パネヴェジース|stotis=駅|Oro=空港|uostas=|stotelė=|Naujoji=ナウヨイ|Senoji=セノイ"""),
az=_t("""Bakı=バクー|Gəncə=ギャンジャ|Sumqayıt=スムガイト|Naxçıvan=ナヒチェヴァン|stansiyası=|Stansiyası=|vağzalı=|dayanacağı=|Dəmiryol=|dəmir=|yol=|Culfa=ジュルファ|Şəki=シャキ"""),
uz=_t("""Toshkent=タシケント|Samarqand=サマルカンド|Buxoro=ブハラ|Xiva=ヒヴァ|Navoiy=ナヴォイ|Termiz=テルメズ|Andijon=アンディジャン|Namangan=ナマンガン|Temir=鉄道|yo'l=|yoʻl=|yo‘l=|vokzali=駅|vakzali=駅|Vokzal=駅|stansiyasi=|stansiya=|bekati=|shahar=|Shimoliy=北|Janubiy=南|Universitet=大学|Bozori=市場|maydoni=広場|Mustaqillik=独立|km=km"""),
tm=_t("""Aşgabat=アシガバート|Türkmenbaşy=トルクメンバシ|Türkmenabat=トルクメナバート|Mary=マリ|Daşoguz=ダショグズ|Balkanabat=バルカナバート|Rzd=信号場|Rzd.=信号場|No=|Bereket=ベレケト"""))
R=dict(se=SV,no=NO,dk=DA,fi=FI,ee=ET,lv=LV,lt=LT,az=AZ,uz=UZ,tm=TM)
for a,b in (('is',NO),): R[a]=b
SUF=dict(se=[('gatan$','ガータン'),('vägen$','ヴェーゲン'),('torget$','トリエト'),('plan$','プラーン'),('stad$','スタード'),('sjön$','ション'),('sjö$','ショー'),('ås$','オース'),('fors$','フォルス'),('holm$','ホルム'),('köping$','シェーピング'),('ström$','ストレム'),('hult$','フルト'),('by$','ビュー'),('näs$','ネース'),('vik$','ヴィーク'),('ryd$','リュード'),('dal$','ダール'),('mark$','マルク'),('mon$','モン'),('å$','オ')],
 no=[('gata$','ガータ'),('veien$','ヴァイエン'),('plassen$','プラッセン'),('stad$','スタ'),('elv$','エルヴ'),('berg$','ベルグ'),('borg$','ボルグ'),('vik$','ヴィーク'),('dal$','ダール'),('nes$','ネス'),('torget$','トルゲ'),('by$','ビュー'),('øya$','オイア')],
 dk=[('gade$','ゲーゼ'),('vej$','ヴァイ'),('vejen$','ヴァイエン'),('by$','ビュー'),('mark$','マーク'),('bro$','ブロ')],
 fi=[('niemi$','ニエミ'),('mäki$','マキ'),('järvi$','ヤルヴィ'),('koski$','コスキ'),('lahti$','ラハティ')])
def _w(r,w):
    if len(w)==1 or w.isupper() and len(w)<5 and re.fullmatch('[A-ZÅÄÖ]+',w): return w
    if r=='ge': return out(''.join(GE.get(c,'') for c in w))
    if r=='am': return out(re.sub('ov(?=[^aeiou]|$)','u','').join(['']) if not w else sub(''.join(AM.get(c,'') for c in w.lower().replace('ու','ՠ')).replace('ՠ','u'),[('^e(?=[^aeiou])','je')])) if 'ու' not in w.lower() else out(''.join('u' if c=='ՠ' else AM.get(c,'') for c in w.lower().replace('ու','ՠ')))
    l=w.lower().replace('i̇','i')
    for a,k in SUF.get(r,()):
        m=re.search(a,l)
        if m and m.start()>1:
            h=re.sub('(?<=[^s])s$','s',l[:m.start()]);return out(sub(h,R[r]))+k
    return out(sub(l,R[r]))
def name(r,q,en=None):
    q=q.replace('’',"'") if r!='uz' else q
    q=re.sub(r"\s*\(.*?\)",'',q)
    if re.fullmatch(r'\D{0,4}\d+\D{0,3}',q) and not re.search('[а-яა-ჰա-ֆ]{4}',q.lower()): return re.sub(r'\s*(км|km|Km|კმ|կմ)\b\.?','km',q)
    if r in('kz','kg','tjk','mn') or re.search('[А-Яа-яЁё]',q):
        import ru_kana
        q=re.sub('[᠀-ᢪ\u202f᠎]+','',q).strip()
        if not re.search('[А-Яа-я]',q): return simple(q,W['uz'],lambda w:_w('uz',w),'[A-Za-zÀ-žʻʼ‘’\']')
        if r in('kz','kg'): q=re.sub('ы(?!й$|й |е)','у',q)
        if r=='mn': q=re.sub('([аоуэөүеи])\\1+',r'\1',q.replace('ь','').replace('ы','и'));q=re.sub(' ?(?:зөрлөг|өртө)$','',q) or q;q=q.replace('Уланбатар','Улан-Батор')
        return ru_kana.name(''.join(c.lower().translate(KZ).upper() if c.isupper() else c.translate(KZ) for c in q))
    if r=='ge': q=re.sub('(?:ის)? ?(?:რკინიგზის )?(?:სადგური|ბაქანი)|მეტროსადგური','',q) or q;return simple(q,{'მოედანი':'広場','ცენტრალური':'中央','აეროპორტი':'空港','პორტი':'港','პარკი':'公園','სადგურის':'駅前','სატვირთო':'貨物','ახალი':'新','ძველი':'旧','თბილისის':'トビリシ','თბილისი':'トビリシ','ბათუმი':'バトゥミ','ქუთაისი':'クタイシ'},lambda w:_w('ge',w),'[ა-ჰ]')
    if r=='am': q=re.sub('(?i) ?(?:երկաթուղային )?(?:կայարան|կայանատեղի)$','',q) or q;return simple(q,{'Հրապարակ':'広場','Երևան':'エレバン','Գյումրի':'ギュムリ','Վանաձոր':'ヴァナゾル','Սևան':'セヴァン'},lambda w:_w('am',w),'[Ա-ֆև]')
    return simple(q.replace("''",''),W.get(r,{}),lambda w:_w(r,w),"[A-Za-zÀ-žəƏŞşĞğʻʼ‘']")
if __name__=='__main__':
    import json,random,sys;random.seed(3)
    for r in sys.argv[1:]:
        S={s.get('native') or s['name'] for l in json.load(open(f'/home/claude/repo/src/regions/{r}.osm.json')) for b in l['branches'] for s in b['stations']}
        print('##',r,' | '.join(f'{q}={name(r,q)}' for q in random.sample(sorted(S),min(75,len(S)))))
