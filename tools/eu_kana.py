"""フランス語・ドイツ語・イタリア語・トルコ語・ウクライナ語の地名をカタカナにする。
フランス語とドイツ語は espeak-ng の発音記号（pip install espeakng-loader phonemizer）から作り、よく知られた地名は表 X で直す。"""
import re,json,os
def _t(s): return dict(x.split('=',1) for x in s.replace('\n','').split('|') if '=' in x)
COL='a i u e o y'.split()
ROW={k:dict(zip(COL,v.split())) for k,v in {'':'ア イ ウ エ オ ユ','k':'カ キ ク ケ コ キュ','g':'ガ ギ グ ゲ ゴ ギュ','s':'サ シ ス セ ソ シュ','z':'ザ ジ ズ ゼ ゾ ジュ','t':'タ ティ トゥ テ ト テュ','d':'ダ ディ ドゥ デ ド デュ','n':'ナ ニ ヌ ネ ノ ニュ','h':'ハ ヒ フ ヘ ホ ヒュ','p':'パ ピ プ ペ ポ ピュ','b':'バ ビ ブ ベ ボ ビュ','f':'ファ フィ フ フェ フォ フュ','v':'ヴァ ヴィ ヴ ヴェ ヴォ ヴュ','m':'マ ミ ム メ モ ミュ','l':'ラ リ ル レ ロ リュ','r':'ラ リ ル レ ロ リュ','S':'シャ シ シュ シェ ショ シュ','Z':'ジャ ジ ジュ ジェ ジョ ジュ','C':'チャ チ チュ チェ チョ チュ','c':'ツァ ツィ ツ ツェ ツォ ツュ','j':'ヤ イ ユ イェ ヨ ユ','w':'ワ ウィ ウ ウェ ウォ ウュ','N':'ニャ ニ ニュ ニェ ニョ ニュ','K':'クヴァ クヴィ クヴ クヴェ クヴォ クヴュ'}.items()}
END={'k':'ク','g':'グ','s':'ス','z':'ズ','t':'ト','d':'ド','n':'ン','h':'フ','p':'プ','b':'ブ','f':'フ','v':'ヴ','m':'ム','l':'ル','r':'ル','S':'シュ','Z':'ジュ','C':'チ','c':'ツ','j':'イ','w':'ウ','N':'ニュ','G':'ング','Y':'シ','Q':'ツィ'}
YOU={'キ':'キ','ギ':'ギ','ニ':'ニ','ヒ':'ヒ','ピ':'ピ','ビ':'ビ','ミ':'ミ','リ':'リ','シ':'シ','ジ':'ジ','チ':'チ'}
def syl(L,lang):
    """[(子音か母音,…)] → カナ。母音は (a,長い,鼻音)"""
    o='';i=0;n=len(L)
    while i<n:
        c=L[i]
        if isinstance(c,tuple):
            o+=ROW[''][c[0]]+('ン' if c[2] else 'ー' if c[1] else '');i+=1;continue
        x=L[i+1] if i+1<n else None
        if isinstance(x,tuple):
            if c=='j' and o and i and not isinstance(L[i-1],tuple) and L[i-1] in 'kgnhpbmlrszSZCtdfv': pass
            z=ROW[c][x[0]] if c in ROW else 'ンガ ンギ ング ンゲ ンゴ ンギュ'.split()[COL.index(x[0])] if c=='G' else END.get(c,'')+ROW[''][x[0]]
            o+=z+('ン' if x[2] else 'ー' if x[1] else '');i+=2;continue
        if x=='j' and i+2<n and isinstance(L[i+2],tuple) and c in ROW:
            v=L[i+2];b=ROW[c]['i']
            if c=='c': b='ツ'
            if len(b)==1 and v[0] in 'auoy': z=b+{'a':'ャ','u':'ュ','o':'ョ','y':'ュ'}[v[0]]
            else: z=b+{'a':'ア','u':'ュ','o':'オ','y':'ュ','e':'エ','i':''}[v[0]]
            o+=z+('ン' if v[2] else 'ー' if v[1] else '');i+=3;continue
        if x=='w' and i+2<n and isinstance(L[i+2],tuple) and c in ROW:
            v=L[i+2];o+=(ROW[c]['u'] if c in 'kgszSZc' or v[0]!='a' else ROW[c]['o'])+{'a':'ワ','i':'イ','e':'ウェ','o':'ウォ','u':'ー','y':'ー'}[v[0]]+('ン' if v[2] else 'ー' if v[1] else '');i+=3;continue
        if c=='m' and x in('p','b'): o+='ン'
        elif c=='r' and lang=='fr' and x is None: o+='ール' if i and isinstance(L[i-1],tuple) and not L[i-1][2] else 'ル'
        elif c=='j' and lang=='fr' and o.endswith('イ'): o+='ユ'
        elif c=='j' and lang=='fr': o+='イユ' if x is None else 'イ'
        elif c==x and c in 'nm': o+='ン'
        elif c==x and c in 'lr': o+='ッ' if lang=='it' else ''
        elif c==x: o+='ッ'
        else: o+=END.get(c,'')
        i+=1
    return o
def ipa(s,lang,sp=''):
    s=re.sub(r"[ˈˌ̪̩ʔ\-‿ʲ̃]|\(.*?\)",lambda m:'~' if m[0]=='̃' else '',s);L=[];i=0
    s=s.replace('aɪ','ai').replace('aʊ','au').replace('ɔø','oi').replace('ɔʏ','oi').replace('tʃ','C').replace('dʒ','Z').replace('ts','c').replace('pf','pf').replace('kv','K')
    if lang=='de': s=re.sub('([aeiouyøɛɔɪʊœəɑʏ]ː?)[ɜɐ]ː?(?![aeiouyøɛɔɪʊœəɑʏ])',r'\1r',s);s=re.sub('[ɐɜ]ː?','ɑː',s)
    M={'a':'a','ɑ':'a','ɐ':'a','æ':'a','ʌ':'a','e':'e','ɛ':'e','i':'i','ɪ':'i','o':'o','ɔ':'o','ɒ':'o','u':'u','ʊ':'u','y':'y','ʏ':'y','ø':'u' if lang=='fr' else 'e','œ':'u' if lang=='fr' else 'e','ə':'u' if lang=='fr' else 'e','ɜ':'a'}
    Q={'ʁ':'r','ɾ':'r','r':'r','ʃ':'S','ʒ':'Z','ɲ':'N','ç':'h','x':'x','χ':'x','ŋ':'G','ɡ':'g'}
    while i<len(s):
        c=s[i];nx=s[i+1:i+2]
        if c=='ɥ': L.append(('y',0,0));i+=1;continue
        if c in M:
            v='a' if nx=='~' and c in 'ɛœɑ' else M[c];l=nx in('ː','ˑ');L.append((v,int(l),int(nx=='~')));i+=1+(l or nx=='~');continue
        c=Q.get(c,c)
        if c=='x' or c=='h' and not(re.match('[aeiouyøɛɔɪʊœəɑʏɐ]',nx or '-')):
            p=L[-1] if L and isinstance(L[-1],tuple) else None
            h=('i' if s[i]=='ç' else p[0] if p else 'a');h='u' if h=='y' else h
            if s[i]!='ç' and p and not p[1] and not(len(L)>1 and isinstance(L[-2],tuple)): L.append('q')
            L.append(ROW['h'][h] if s[i]!='ç' or p is None else ROW['h']['i']);i+=1;continue
        if c in ROW or c in END: L.append(c)
        i+=1
    if lang=='de':   # 短い母音のあとの語末の p t k は小さい「ッ」
        if len(L)>1 and L[-1] in list('ptkc') and isinstance(L[-2],tuple) and not L[-2][1] and not(len(L)>2 and isinstance(L[-3],tuple)): L.insert(-1,'q')
    if lang=='fr' and len(L)>2 and L[-1] in list('ptk') and isinstance(L[-2],tuple) and not L[-2][2]: L.insert(-1,'q')
    if lang in('de','nl') and sp:   # つづりの nn mm tt ck pp を写す
        for a,pat in(('n','nn?(?!g)'),('m','mm?'),('t','(?<!s)(?<!sch)tt?h?(?!z)'),('k','ck|kk?'),('p','pp?(?!h|f)'),('s','')):
            if not pat: continue
            u=[len(m[0])>1 and m[0][:2] not in('th',) for m in re.finditer(pat,sp.lower())];v=[i for i,c in enumerate(L) if c==a]
            if len(u)==len(v):
                for i,g in sorted(zip(v,u),reverse=True):
                    if g and i+1<len(L) and isinstance(L[i+1],tuple) and i and isinstance(L[i-1],tuple): L.insert(i,a if a in 'nm' else 'q')
    o='';b=[]
    for x in L+[None]:
        if x is None or isinstance(x,str) and (x=='q' or ord(x[0])>0x3000):
            o+=syl(b,lang);b=[];o+='' if x is None else 'ッ' if x=='q' else x
        else: b.append(x)
    return o
def g2p(w):
    '''espeak が英語などとまちがえた語だけに使う、つづりからのフランス語の発音'''
    w=w.lower().replace("'",'')
    for a,b in(('(?<=[aeiouyé])(s)(?=[aeiouyé])','z'),('ç','s'),('ph','f'),('th','t'),('sch','ʃ'),('ch','ʃ'),('gn','ɲ'),('qu','k'),('gu(?=[eiyé])','ɡ'),('c(?=[eiyéè])','s'),('c','k'),('g(?=[eiyéè])','ʒ'),('j','ʒ'),('(?<=[aeé])ill(?=e?s?$|[aeiou])','j'),('ouille|ouil','uj'),('eaux?$|aux?$','o'),('eau|au','o'),('oin','wɛ̃'),('ou','u'),('oi','wa'),('(ain|ein|aim|in|im|yn|ym)(?![aeiouynmé])','ɛ̃'),('(an|am|en|em)(?![aeiouynmé])','ɑ̃'),('(on|om)(?![aeiouynmé])','ɔ̃'),('(un|um)(?![aeiouynmé])','œ̃'),('ay(?=.)','ɛj'),('ai|ei|ay|ey','ɛ'),('eu|œu','ø'),('(er|ez|et)$','e'),('(?<=[^aeiouyéèɛøɑɔœ])es?$',''),('(?<=[iuyéɛø])es?$',''),('e(?=([bdfklmnprstvz])\\1|[kflrs][bdfklmnpstvz])','ɛ'),('(?<=.)(ts|ds|t|d|s|x|p|z)$',''),('(ts|ds|t|d|s|x|p)$',''),('u','Y'),('y(?=[aeio])','j'),('i(?=[aeoéɛ])','j'),('y','i'),('Y','y'),('[éèêë]','e'),('[âà]','a'),('[ô]','o'),('[îï]','i'),('[ûü]','y'),('e(?!̃)','ə') if 0 else ('h',''),('x','ks'),(r'([bdfklmnprstz])\\1',r'\\1'),('r','ʁ'),('w','v')): w=re.sub(a,b,w)
    return w
CF='/tmp/eu_ipa.json';CA=json.load(open(CF)) if os.path.exists(CF) else {}
def preload(ws,lang):
    ws=sorted({w for w in ws if lang+w not in CA})
    if not ws: return
    import espeakng_loader
    from phonemizer.backend.espeak.wrapper import EspeakWrapper as E
    from phonemizer.backend import EspeakBackend as B
    E.set_library(espeakng_loader.get_library_path());E.set_data_path(espeakng_loader.get_data_path())
    for w,p in zip(ws,B({'fr':'fr-fr','de':'de','nl':'nl'}[lang],with_stress=False,language_switch='keep-flags').phonemize(ws,strip=True)): CA[lang+w]=p if '(' not in p else g2p(w) if lang=='fr' else re.sub(r'\(.*?\)','',p)
    json.dump(CA,open(CF,'w'),ensure_ascii=False)
def it(w):
    w=w.lower();w=re.sub('[àá]','a',w);w=re.sub('[èé]','e',w);w=re.sub('[ìí]','i',w);w=re.sub('[òó]','o',w);w=re.sub('[ùú]','u',w)
    for a,b in(('cch(?=[ie])','kk'),('ch(?=[ie])','k'),('gh(?=[ie])','Q'),('sch(?=[ie])','sk'),('sci(?=[aou])','S'),('sc(?=[ie])','S'),('cci(?=[aou])','CC'),('cc(?=[ie])','CC'),('ci(?=[aou])','C'),('c(?=[ie])','C'),('ggi(?=[aou])','ZZ'),('gg(?=[ie])','ZZ'),('gi(?=[aou])','Z'),('g(?=[ie])','Z'),('gn','N'),('gli(?=[aou])','li'),('gli','li'),('qu','kw'),('zz','c_c_'),('z','c_'),('c(?!_)','k'),('_',''),('h',''),('x','ks'),('Q','g'),('y','i')): w=re.sub(a,b,w)
    L=[(c,0,0) if c in COL else c for c in w if c in COL or c in ROW]
    if sum(isinstance(c,tuple) for c in L)>2 and re.search('(an[oaie]|in[oaie]|on[eia]|al[ei]|or[ei]|at[oaie]|os[oa]|ar[oaei]|ut[oa]|ur[oa]|es[ei]|it[oa]|et[oa]|er[oaie]|iv[oa]|ol[oaie]|av[ea]|ag[oa])$',w) and isinstance(L[-3],tuple) and not re.search('(ol[oaie]|[lr]ic[oa])$',w): L[-3]=(L[-3][0],1,0)
    return syl(L,'it').replace('クウェ','クエ').replace('クワ','クア').replace('クウィ','クイ')
def tr(w):
    w=w.replace('İ','i').replace('I','ı').lower().replace('â','a').replace('î','i').replace('û','u')
    w=re.sub('ğ(?=[^aeıioöuü]|$)','_',w);w=w.replace('ğ','');w=re.sub('([kg])ö',r'\1Jo',w)
    L=[]
    for i,c in enumerate(w):
        if c=='_' and L and isinstance(L[-1],tuple): L[-1]=(L[-1][0],1,0);continue
        v={'a':'a','e':'e','ı':'u','i':'i','o':'o','ö':'o','u':'u','ü':'y'}.get(c)
        if v: L.append((v,0,0));continue
        c={'c':'Z','ç':'C','ş':'S','j':'Z','y':'j'}.get(c,c)
        if c=='J': c='j'
        if c in ROW: L.append(c)
    return re.sub('シユ$','シュ',syl(L,'tr'))
UV={'а':'a','о':'o','у':'u','е':'e','и':'i','і':'i','є':'je','ї':'ji','ю':'ju','я':'ja'};UC={'б':'b','в':'v','г':'h','ґ':'g','д':'d','ж':'Z','з':'z','к':'k','л':'l','м':'m','н':'n','п':'p','р':'r','с':'s','т':'t','ф':'f','х':'h','ц':'c','ч':'C','ш':'S','й':'j','щ':'SC'}
def ua(w):
    w=w.lower().replace("'",'').replace('’','').replace('ʼ','');w=w.replace('ы','и').replace('э','е').replace('ё','йо');w=re.sub('ий$','ії',w);w=w.replace('ії','I');o='';L=[]
    w=re.sub('стськ','ськ',w);n=len(w);i=0
    while i<n:
        c=w[i];x=w[i+1:i+2]
        if c=='I': L.append(('i',1,0))
        elif c in UV:
            z=UV[c]
            if len(z)>1: (L.append('j') if not(z=='ji') else 0)
            L.append((z[-1],0,0))
        elif c=='в' and (not x or x not in 'аоуеиіїєюяI') : L.append(('u',0,0)) if L else L.append('v')
        elif c=='ь': 
            if L and L[-1] in('l','n','t','d','s','c','r','z') and x=='о': L.append('j')
            elif L and L[-1]=='s' : L[-1]='Y'
            elif L and L[-1]=='c' and x: L[-1]='Q'
            elif L and L[-1]=='l' and not x: pass
            elif L and L[-1]=='n' and not x: L.append(('i',0,0))
        else:
            for y in UC.get(c,''): L.append(y)
        i+=1
    for i,c in enumerate(L):   # н + 子音はン、同じ子音は縮める
        pass
    return syl(L,'ua')
XF=_t('''Paris=パリ|Lyon=リヨン|Marseille=マルセイユ|Lille=リール|Bordeaux=ボルドー|Toulouse=トゥールーズ|Nice=ニース|Nantes=ナント|Strasbourg=ストラスブール|Rennes=レンヌ|Reims=ランス|Metz=メス|Nancy=ナンシー|Dijon=ディジョン|Grenoble=グルノーブル|Montpellier=モンペリエ|Nîmes=ニーム|Avignon=アヴィニョン|Perpignan=ペルピニャン|Tours=トゥール|Orléans=オルレアン|Le Mans=ル・マン|Mans=マン|Angers=アンジェ|Brest=ブレスト|Quimper=カンペール|Lorient=ロリアン|Vannes=ヴァンヌ|Caen=カーン|Rouen=ルーアン|Havre=アーヴル|Cherbourg=シェルブール|Amiens=アミアン|Calais=カレー|Dunkerque=ダンケルク|Boulogne=ブーローニュ|Limoges=リモージュ|Clermont=クレルモン|Ferrand=フェラン|Mulhouse=ミュルーズ|Colmar=コルマール|Besançon=ブザンソン|Belfort=ベルフォール|Annecy=アヌシー|Chambéry=シャンベリ|Aix=エクス|Bains=バン|Versailles=ヴェルサイユ|Cannes=カンヌ|Antibes=アンティーブ|Menton=マントン|Vintimille=ヴェンティミーリア|Ventimiglia=ヴェンティミーリア|Monaco=モナコ|Lourdes=ルルド|Pau=ポー|Bayonne=バイヨンヌ|Biarritz=ビアリッツ|Hendaye=アンダイ|Irun=イルン|Dax=ダクス|Tarbes=タルブ|Carcassonne=カルカソンヌ|Narbonne=ナルボンヌ|Béziers=ベジエ|Sète=セート|Agde=アグド|Arles=アルル|Tarascon=タラスコン|Orange=オランジュ|Valence=ヴァランス|Vienne=ヴィエンヌ|Genève=ジュネーヴ|Lausanne=ローザンヌ|Neuchâtel=ヌーシャテル|Fribourg=フリブール|Sion=シオン|Sierre=シエール|Montreux=モントルー|Vevey=ヴヴェイ|Nyon=ニヨン|Aigle=エーグル|Martigny=マルティニ|Vallorbe=ヴァロルブ|Poitiers=ポワティエ|Rochelle=ロシェル|La=ラ|Le=ル|Les=レ|la=ラ|le=ル|les=レ|de=ド|du=デュ|des=デ|en=アン|et=エ|sur=シュル|sous=スー|aux=オー|au=オー|à=ア|lès=レ|lez=レ|Saint=サン|St=サン|Sainte=サント|Ste=サント|Mont=モン|Bourg=ブール|Bresse=ブレス|Laye=レー|Modane=モダーヌ|Culoz=キュロズ|Chamonix=シャモニー|Blanc=ブラン|Briançon=ブリアンソン|Gap=ギャップ|Digne=ディーニュ|Toulon=トゥーロン|Hyères=イエール|Fréjus=フレジュス|Ajaccio=アジャクシオ|Bastia=バスティア|Calvi=カルヴィ|Corte=コルテ|Laon=ラン|Soissons=ソワソン|Compiègne=コンピエーニュ|Beauvais=ボーヴェ|Creil=クレイユ|Troyes=トロワ|Chaumont=ショーモン|Vesoul=ヴズール|Épinal=エピナル|Auxerre=オーセール|Nevers=ヌヴェール|Bourges=ブールジュ|Vierzon=ヴィエルゾン|Châteauroux=シャトールー|Chartres=シャルトル|Dreux=ドルー|Évreux=エヴルー|Lisieux=リジュー|Deauville=ドーヴィル|Trouville=トルーヴィル|Dieppe=ディエップ|Granville=グランヴィル|Dinan=ディナン|Malo=マロ|Brieuc=ブリユー|Roscoff=ロスコフ|Morlaix=モルレー|Carhaix=カレ|Auray=オーレー|Quiberon=キブロン|Redon=ルドン|Nazaire=ナゼール|Croisic=クロワジック|Pornic=ポルニック|Sables=サーブル|Olonne=オロンヌ|Roche=ロシュ|Yon=ヨン|Royan=ロワイヤン|Angoulême=アングレーム|Périgueux=ペリグー|Brive=ブリーヴ|Cahors=カオール|Montauban=モントーバン|Agen=アジャン|Arcachon=アルカション|Rodez=ロデーズ|Millau=ミヨー|Albi=アルビ|Castres=カストル|Foix=フォワ|Aurillac=オーリヤック|Neussargues=ヌサルグ|Mende=マンド|Alès=アレス|Étienne=エティエンヌ|Etienne=エティエンヌ|Roanne=ロアンヌ|Vichy=ヴィシー|Moulins=ムーラン|Montluçon=モンリュソン|Mâcon=マコン|Chalon=シャロン|Saône=ソーヌ|Beaune=ボーヌ|Loire=ロワール|Marne=マルヌ|Seine=セーヌ|Oise=オワーズ|Rhône=ローヌ|Isère=イゼール|Creusot=クルーゾ|TGV=TGV|Thionville=ティオンヴィル|Verdun=ヴェルダン|Charleville=シャルルヴィル|Mézières=メジエール|Sedan=スダン|Givet=ジヴェ|Hirson=イルソン|Quentin=カンタン|Cambrai=カンブレー|Valenciennes=ヴァランシエンヌ|Lens=ランス（パ・ド・カレー）|Arras=アラス|Douai=ドゥエ|Béthune=ベテューヌ|Hazebrouck=アズブルック|Tourcoing=トゥルコアン|Roubaix=ルーベ|Mouscron=ムスクロン|Tournai=トゥルネー|Opéra=オペラ|Nation=ナシオン|République=レピュブリック|Bastille=バスティーユ|Châtelet=シャトレ|Halles=アル|Défense=デファンス|Orly=オルリー|Charles=シャルル|Gaulle=ゴール|Montparnasse=モンパルナス|Lazare=ラザール|Denis=ドニ|Denys=ドニ|Germain=ジェルマン|Cloud=クルー|Disneyland=ディズニーランド|Trocadéro=トロカデロ|Louvre=ルーヴル|Invalides=アンヴァリッド|Élysées=エリゼ|Champs=シャン|Champ=シャン|Mars=マルス|Eiffel=エッフェル|Tour=トゥール|Austerlitz=オステルリッツ|Italie=イタリー|Est=エスト|Ouest=ウエスト|Nord=ノール|Sud=シュド|Centre=サントル|Ville=ヴィル|Gare=駅|gare=駅|(SNCF)=|SNCF=|Gares=駅|Pont=ポン|Port=ポール|Porte=ポルト|Place=プラス|Rue=リュ|Avenue=アヴニュ|Boulevard=ブルヴァール|Hôpital=病院|Université=大学|Aéroport=空港|Campus=キャンパス|CHU=大学病院|Hôtel=オテル|Mairie=市役所|Stade=スタジアム|Lycée=高校|Cimetière=墓地|Musée=博物館|Triage=操車場|triage=操車場|Voyageurs=旅客駅|Marchandises=貨物駅|Frontière=国境|frontière=国境|Bif=分岐|Bifurcation=分岐|bifurcation=分岐|Embranchement=分岐|Vieux=ヴュー|Nouvelle=ヌーヴェル|Villeneuve=ヴィルヌーヴ|Georges=ジョルジュ|Michel=ミシェル|Pierre=ピエール|Jean=ジャン|Martin=マルタン|Louis=ルイ|Jacques=ジャック|Paul=ポール|Nicolas=ニコラ|Laurent=ローラン|Maurice=モーリス|Vincent=ヴァンサン|Marie=マリー|Claire=クレール|Bernard=ベルナール|Hugo=ユーゴー|Victor=ヴィクトル|Pyrénées=ピレネー|Alpes=アルプ|Bretagne=ブルターニュ|Turin=トリノ|Luchon=リュション|Bigorre=ビゴール|Puigcerda=プッチサルダー|Bourgoin=ブルゴワン|Moret=モレ|Fontainebleau=フォンテーヌブロー|Avon=アヴォン|Melun=ムラン|Meaux=モー|Mantes=マント|Jolie=ジョリー|Pontoise=ポントワーズ|Rambouillet=ランブイエ|Étampes=エタンプ|Juvisy=ジュヴィジー|Evry=エヴリー|Évry=エヴリー|Fayet=ファイエ|Gervais=ジェルヴェ|Moritz=モーリッツ|Bouveret=ブヴレ|Coni=クーネオ|Figueres=フィゲラス|Barcelone=バルセロナ|Bâle=バーゼル|Basel=バーゼル|Kehl=ケール|Fos=フォス|Pyrimont=ピリモン|Montmartre=モンマルトル|Sacré=サクレ|Cœur=クール|Grau=グロー|Roi=ロワ|Sixt=シクスト|Carnon=カルノン|Vias=ヴィアス|Condom=コンドン|Auch=オーシュ|Uzès=ユゼス|Apt=アプト|Metzeral=メッツラル|Aurès=オーレス|km=km''')
XD=_t('''Plzeň=プルゼニ|Szczecin=シュチェチン|Praha=プラハ|Grenze=国境|Nordhausen=ノルトハウゼン|Südkreuz=ズュートクロイツ|Westkreuz=ヴェストクロイツ|Ostkreuz=オストクロイツ|Flensburg=フレンスブルク|Buchholz=ブーフホルツ|Lüneburg=リューネブルク|Büchen=ビューヒェン|Siegen=ジーゲン|Hagen=ハーゲン|Hamm=ハム|Soest=ゾースト|Offenburg=オッフェンブルク|Bruchsal=ブルッフザール|Friedrichshafen=フリードリヒスハーフェン|Ludwigsfelde=ルートヴィヒスフェルデ|Ludwigshafen=ルートヴィヒスハーフェン|Ludwigsburg=ルートヴィヒスブルク|Ostbahnhof=オストバーンホーフ|Südbahnhof=ズュートバーンホーフ|Friedrichsfelde=フリードリヒスフェルデ|Friedrichstraße=フリードリヒシュトラーセ|Friedrichshain=フリードリヒスハイン|Spandau=シュパンダウ|Berlin=ベルリン|Hamburg=ハンブルク|München=ミュンヘン|Köln=ケルン|Frankfurt=フランクフルト|Stuttgart=シュトゥットガルト|Düsseldorf=デュッセルドルフ|Dortmund=ドルトムント|Essen=エッセン|Duisburg=デュースブルク|Leipzig=ライプツィヒ|Dresden=ドレスデン|Bremen=ブレーメン|Hannover=ハノーファー|Nürnberg=ニュルンベルク|Augsburg=アウクスブルク|Würzburg=ヴュルツブルク|Regensburg=レーゲンスブルク|Magdeburg=マクデブルク|Erfurt=エアフルト|Weimar=ヴァイマール|Jena=イェーナ|Halle=ハレ|Kassel=カッセル|Mainz=マインツ|Koblenz=コブレンツ|Trier=トリーア|Aachen=アーヘン|Bonn=ボン|Bochum=ボーフム|Wuppertal=ヴッパータール|Münster=ミュンスター|Osnabrück=オスナブリュック|Bielefeld=ビーレフェルト|Braunschweig=ブラウンシュヴァイク|Kiel=キール|Lübeck=リューベック|Rostock=ロストック|Schwerin=シュヴェリーン|Stralsund=シュトラールズント|Potsdam=ポツダム|Cottbus=コトブス|Görlitz=ゲルリッツ|Chemnitz=ケムニッツ|Zwickau=ツヴィッカウ|Freiburg=フライブルク|Karlsruhe=カールスルーエ|Mannheim=マンハイム|Heidelberg=ハイデルベルク|Ulm=ウルム|Passau=パッサウ|Bamberg=バンベルク|Bayreuth=バイロイト|Ingolstadt=インゴルシュタット|Landshut=ランツフート|Rosenheim=ローゼンハイム|Garmisch=ガルミッシュ|Partenkirchen=パルテンキルヒェン|Berchtesgaden=ベルヒテスガーデン|Füssen=フュッセン|Lindau=リンダウ|Oder=オーダー|Saale=ザーレ|Main=マイン|Saar=ザール|Mosel=モーゼル|Weser=ヴェーザー|Elbe=エルベ|Ruhr=ルール|Bad=バート|Bf=駅|Bhf=駅|Hbf.=中央駅|ZOB=バスターミナル|Betriebshof=車庫|Schloss=城|Schloß=城|Markt=マルクト|Krankenhaus=病院|Klinikum=病院|Stadthalle=公会堂|Bürgerhaus=市民会館|Flugplatz=飛行場|Hafen=港|Zentrum=中心|Neu=ノイ|Alt=アルト|Groß=グロース|Klein=クライン|Neue=ノイエ|Alte=アルテ|Alter=アルター|Ober=オーバー|Unter=ウンター|von=フォン|zum=ツム|zur=ツア|auf=アウフ|dem=デム|den=デン|der=デア|Straße=シュトラーセ|Str.=シュトラーセ|Allee=アレー|Platz=プラッツ|Brücke=ブリュッケ|Abzw=分岐|Abzweig=分岐|Abzweigung=分岐|Grenze=国境|Gbf=貨物駅|Rbf=操車場|Pbf=旅客駅|(tief)=|Bern=ベルン|Basel=バーゼル|Zürich=チューリッヒ|Luzern=ルツェルン|Winterthur=ヴィンタートゥール|Gallen=ガレン|Chur=クール|Davos=ダヴォス|Klosters=クロスタース|Moritz=モーリッツ|St.=ザンクト・|St=ザンクト|Sankt=ザンクト|Pontresina=ポントレジーナ|Samedan=サメーダン|Tirano=ティラーノ|Poschiavo=ポスキアーヴォ|Interlaken=インターラーケン|Grindelwald=グリンデルワルト|Lauterbrunnen=ラウターブルンネン|Wengen=ヴェンゲン|Mürren=ミューレン|Kleine=クライネ|Scheidegg=シャイデック|Jungfraujoch=ユングフラウヨッホ|Eigergletscher=アイガーグレッチャー|Zermatt=ツェルマット|Gornergrat=ゴルナーグラート|Visp=フィスプ|Brig=ブリーク|Andermatt=アンデルマット|Göschenen=ゲシェネン|Airolo=アイロロ|Disentis/Mustér=ディセンティス|Disentis=ディセンティス|Mustér=ミュステール|Ilanz=イランツ|Thusis=トゥージス|Filisur=フィリズール|Bergün=ベルギューン|Bravuogn=ブラヴォーン|Preda=プレダ|Scuol=シュクオール|Tarasp=タラスプ|Zernez=ツェルネッツ|Arosa=アローザ|Landquart=ラントクアルト|Sargans=ザルガンス|Buchs=ブックス|Rorschach=ロールシャッハ|Schaffhausen=シャフハウゼン|Konstanz=コンスタンツ|Kreuzlingen=クロイツリンゲン|Romanshorn=ロマンスホルン|Olten=オルテン|Aarau=アーラウ|Aarburg=アールブルク|Baden=バーデン|Brugg=ブルック|Biel=ビール|Biel/Bienne=ビール／ビエンヌ|Solothurn=ゾロトゥルン|Burgdorf=ブルクドルフ|Thun=トゥーン|Spiez=シュピーツ|Kandersteg=カンデルシュテーク|Frutigen=フルティゲン|Goppenstein=ゴッペンシュタイン|Gstaad=グシュタード|Zweisimmen=ツヴァイジンメン|Lenk=レンク|Zug=ツーク|Schwyz=シュヴィーツ|Arth=アルト|Goldau=ゴルダウ|Rigi=リギ|Pilatus=ピラトゥス|Kulm=クルム|Vitznau=フィッツナウ|Engelberg=エンゲルベルク|Brünig=ブリューニク|Meiringen=マイリンゲン|Brienz=ブリエンツ|Rothorn=ロートホルン|Glarus=グラールス|Linthal=リンタール|Rapperswil=ラッパースヴィル|Einsiedeln=アインジーデルン|Pfäffikon=プフェフィコン|Appenzell=アッペンツェル|Säntis=ゼンティス|Uetliberg=ユトリベルク|Bahnhof=駅|Bhf=駅|Hauptbahnhof=中央駅|HB=中央駅|Hbf=中央駅|SBB=SBB駅|RhB=レーティッシュ鉄道|Flughafen=空港|Universität=大学|Spital=病院|Friedhof=墓地|Stadion=スタジアム|Gemeindehaus=役場|Rathaus=市庁舎|Schulhaus=学校|Schule=学校|Post=郵便局|Kirche=教会|Museum=博物館|Zoo=動物園|Messe=見本市会場|Depot=車庫|Talstation=ふもと駅|Bergstation=山上駅|Mittelstation=中間駅|See=湖|am=アム|an=アン|der=デア|im=イム|in=イン|bei=バイ|ob=オプ|und=・|Güterbahnhof=貨物駅|Rangierbahnhof=操車場|Nord=北|Süd=南|Ost=東|West=西|Paradeplatz=パラーデプラッツ|Bellevue=ベルヴュー|Central=ツェントラール|Rhein=ライン|Neuhausen=ノイハウゼン|Rheinfall=ラインの滝|Waldenburg=ヴァルデンブルク|Liestal=リースタール|Realp=レアルプ|Oberwald=オーバーヴァルト|Furka=フルカ|Gletsch=グレッチュ|Fiesch=フィーシュ|Täsch=テッシュ|Randa=ランダ|Diavolezza=ディアヴォレッツァ|Ospizio=オスピツィオ|Bernina=ベルニナ|Alp=アルプ|Grüm=グリュム|Brusio=ブルージオ|Susch=スーシュ|Ardez=アルデッツ|Punt=プント|Muragl=ムラーユ|Surlej=スルレイ''')
XI=_t('''Lugano=ルガーノ|Bellinzona=ベッリンツォーナ|Locarno=ロカルノ|Chiasso=キアッソ|Mendrisio=メンドリジオ|Stazione=駅|FFS=|San=サン|S.=サン|Monte=モンテ|Domodossola=ドモドッソラ|Como=コモ|Milano=ミラノ|Airolo=アイロロ|Generoso=ジェネローゾ|Brè=ブレ|Salvatore=サルヴァトーレ|Paradiso=パラディーゾ''')
XT=_t('''İstanbul=イスタンブール|Istanbul=イスタンブール|Ankara=アンカラ|İzmir=イズミル|Izmir=イズミル|Bursa=ブルサ|Antalya=アンタルヤ|Konya=コンヤ|Adana=アダナ|Mersin=メルスィン|Kayseri=カイセリ|Sivas=スィヴァス|Samsun=サムスン|Eskişehir=エスキシェヒル|Afyonkarahisar=アフィヨンカラヒサール|Afyon=アフィヨン|Denizli=デニズリ|Edirne=エディルネ|Kapıkule=カプクレ|Halkalı=ハルカル|Sirkeci=シルケジ|Haydarpaşa=ハイダルパシャ|Taksim=タクスィム|Kadıköy=カドゥキョイ|Üsküdar=ユスキュダル|Gebze=ゲブゼ|İzmit=イズミット|Pendik=ペンディク|Erzurum=エルズルム|Erzincan=エルズィンジャン|Kars=カルス|Van=ヴァン|Tatvan=タトヴァン|Diyarbakır=ディヤルバクル|Kurtalan=クルタラン|Malatya=マラティヤ|Elazığ=エラズー|Gaziantep=ガズィアンテプ|Şanlıurfa=シャンルウルファ|Mardin=マルディン|Nusaybin=ヌサイビン|İskenderun=イスケンデルン|Zonguldak=ゾングルダク|Karabük=カラビュク|Kütahya=キュタヒヤ|Balıkesir=バルケスィル|Bandırma=バンドゥルマ|Manisa=マニサ|Uşak=ウシャク|Selçuk=セルチュク|Aydın=アイドゥン|Isparta=ウスパルタ|Burdur=ブルドゥル|Eğirdir=エイルディル|Trabzon=トラブゾン|Kocaeli=コジャエリ|Sakarya=サカリヤ|Çanakkale=チャナッカレ|Kapıköy=カプキョイ|Galata=ガラタ|Köprüsü=橋|Eminönü=エミニョニュ|Beyoğlu=ベイオール|Tünel=テュネル|Sultanahmet=スルタンアフメット|Kapalıçarşı=グランドバザール|Üniversite=大学|Üniversitesi=大学|Universitesi=大学|Hastane=病院|Hastanesi=病院|Şehir=市立|Eğitim=研修|Araştırma=研究|Havalimanı=空港|Havaalanı=空港|Gar=駅|Garı=駅|İstasyon=駅|İstasyonu=駅|Otogar=バスターミナル|Otogarı=バスターミナル|Terminal=ターミナル|Belediye=市役所|Belediyesi=市役所|Meydan=広場|Meydanı=広場|Merkez=中央|Stadyum=スタジアム|Stadyumu=スタジアム|Stadı=スタジアム|Cami=モスク|Camii=モスク|Lise=高校|Lisesi=高校|Okulu=学校|Okul=学校|Park=公園|Parkı=公園|Müze=博物館|Müzesi=博物館|Caddesi=通り|Cad.=通り|Mahallesi=地区|Sanayi=工業団地|Sitesi=団地|OSB=工業団地|Adliye=裁判所|Adliyesi=裁判所|Adalet=司法|Sarayı=宮殿|Valilik=県庁|Kampüs=キャンパス|Kampüsü=キャンパス|Fakültesi=学部|Tıp=医|Fuar=見本市会場|Hal=市場|Liman=港|Limanı=港|Mezarlığı=墓地|Müselles=三角線|Eski=旧|Yeni=イェニ|Kuzey=北|Güney=南|Doğu=東|Batı=西|ve=・|Lojistik=物流|Köy=キョイ|Atatürk=アタテュルク|Cumhuriyet=ジュムフリイェト|Millet=ミッレト|Bahçesi=庭園|Kültür=文化|Merkezi=センター|Spor=スポーツ|Salonu=ホール|Metro=地下鉄駅|İskele=桟橋|Hat=線|YHT=高速鉄道駅|AVM=ショッピングセンター|Büyükşehir=大都市|Tersane=造船所|Kale=城|Durak=停留所|Şehir Hastanesi=市立病院|km=km''')
XU=_t('''вул=通り|Вул=通り|Вул.=通り|Пл.=広場|Пл=広場|пл=広場|Парк=公園|Перемоги=ペレモヒ（勝利）|Незалежності=ネザレジュノスティ（独立）|Київ=キーウ|Київська=キーウスカ|Львів=リヴィウ|Одеса=オデーサ|Харків=ハルキウ|Дніпро=ドニプロ|Запоріжжя=ザポリージャ|Донецьк=ドネツィク|Луганськ=ルハンシク|Полтава=ポルタヴァ|Кременчук=クレメンチュク|Чернігів=チェルニヒウ|Чернівці=チェルニウツィー|Івано=イヴァノ|Франківськ=フランキウスク|Тернопіль=テルノーピリ|Хмельницький=フメリニツキー|Хмельницького=フメリニツキー|Вінниця=ヴィーンヌィツャ|Житомир=ジトーミル|Рівне=リウネ|Луцьк=ルツク|Ковель=コーヴェリ|Ужгород=ウージュホロド|Мукачево=ムカチェヴォ|Мукачеве=ムカチェヴォ|Чоп=チョプ|Суми=スームィ|Конотоп=コノトプ|Черкаси=チェルカースィ|Кропивницький=クロピウニツキー|Миколаїв=ミコライウ|Херсон=ヘルソン|Маріуполь=マリウポリ|Бердянськ=ベルジャンシク|Мелітополь=メリトポリ|Сімферополь=シンフェロポリ|Севастополь=セヴァストポリ|Керч=ケルチ|Євпаторія=エウパトリヤ|Феодосія=フェオドシヤ|Джанкой=ジャンコイ|Кривий=クリヴィー|Ріг=リフ|Жмеринка=ジュメルィンカ|Козятин=コジャティン|Фастів=ファスチウ|Знам'янка=ズナミャンカ|Знам’янка=ズナミャンカ|Лозова=ロゾヴァ|Краматорськ=クラマトルスク|Слов'янськ=スロヴャンスク|Слов’янськ=スロヴャンスク|Покровськ=ポクロウスク|Авдіївка=アウジーイウカ|Бахмут=バフムート|Чорнобиль=チョルノービリ|Прип'ять=プリピャチ|Янів=ヤニウ|Коростень=コロステン|Сарни=サルヌィ|Стрий=ストリイ|Самбір=サンビル|Рахів=ラーヒウ|Коломия=コロムィヤ|Ізмаїл=イズマイール|Рені=レニ|Бориспіль=ボリスピリ|Дарниця=ダルヌィツャ|Кам'янське=カミャンスケ|Умань=ウーマニ|Біла=ビーラ|Церква=ツェールクヴァ|Головний=中央駅|Головна=中央駅|Пасажирський=旅客駅|Пасажирська=旅客駅|Пас.=旅客駅|Пас=旅客駅|Товарний=貨物駅|Товарна=貨物駅|Вантажний=貨物駅|Вантажна=貨物駅|Сортувальний=操車場|Сортувальна=操車場|Сорт.=操車場|Північний=北|Північна=北|Південний=南|Південна=南|Західний=西|Західна=西|Східний=東|Східна=東|Центральний=中央|Центральна=中央|Центр=中心|Порт=港|вокзал=駅|Вокзал=駅|Залізничний=鉄道|Автовокзал=バスターミナル|Автостанція=バスターミナル|Аеропорт=空港|вулиця=通り|Вулиця=通り|вул.=通り|проспект=大通り|Проспект=大通り|просп.=大通り|пр.=大通り|площа=広場|Площа=広場|пл.=広場|Майдан=広場|бульвар=並木通り|Бульвар=並木通り|провулок=小路|парк=公園|Парк=公園|лікарня=病院|Лікарня=病院|Поліклініка=診療所|поліклініка=診療所|школа=学校|Школа=学校|завод=工場|Завод=工場|заводу=工場|Університет=大学|університет=大学|Інститут=研究所|інститут=研究所|Депо=車庫|депо=車庫|Стадіон=スタジアム|стадіон=スタジアム|Ринок=市場|ринок=市場|Музей=博物館|Театр=劇場|театр=劇場|Цирк=サーカス|Міст=橋|міст=橋|Метро=地下鉄駅|метро=地下鉄駅|Станція=|станція=|ст.=|ст.м.=地下鉄駅|м.=|Набережна=川岸|Кладовище=墓地|кладовище=墓地|Церква=教会|Пост=信号所|пост=信号所|Блок-пост=信号所|Блокпост=信号所|блок-пост=信号所|Роз'їзд=信号場|роз'їзд=信号場|Роз’їзд=信号場|Рзд.=信号場|рзд.=信号場|Рзд=信号場|рзд=信号場|імені=|ім.=|Новий=ノーヴィ|Нова=ノヴァ|Нове=ノーヴェ|Старий=スタリー|Старе=スタレ|Стара=スタラ|Великий=ヴェリキー|Велика=ヴェリカ|Великі=ヴェリキ|та=・|і=・|на=ナ|І=1|ІІ=2|ІІІ=3|I=1|II=2|III=3''')
TL='団地 劇場 市役所 診療所 折り返し 車庫 水道局 火葬場 見本市会場 動物園 通り 大通り 並木通り 広場 公園 駅 地下鉄駅 中央駅 学校 工場 病院 橋 バスターミナル 停留所 小路 市場 港 空港 大学 スタジアム 墓地 教会'.split()
def _join(o):
    o=[x for x in o if x]
    if len(o)>1 and o[0] in TL and not re.fullmatch(r'\d+',o[1]): o=o[1:]+[o[0]]
    if len(o)>1 and o[-1] in TL: return _join2(o[:-1])+o[-1]
    return _join2(o)
def _join2(o):
    s=''
    for x in o:
        if x: s+=('・' if s and not s.endswith('・') else '')+x
    return s.strip('・') or None
VW='aeiouyâàéèêëîïôöûüœæh'
def fr(q):
    q=q.replace('’',"'");m=re.match(r"(?i)(?:ancienne?|ex) (?:gare|station|halte|arrêt)(?: de la| de| du| des| d')?\s*(.*)",q)
    if m: return (m[1].strip(' .-') and fr(m[1]) or '')+'（旧駅）' if m[1] else '旧駅'
    o=[];W=[w for w in re.split(r"[\s\-–—/_,.:;()\[\]]+",q) if w]
    if len(W)>1 and W[0] in('Gare','gare'): W=W[1:];W=W[1:] if W and W[0] in('de','du','des') else W;W=W+['駅'] if W else ['Gare']
    for i,w in enumerate(W):
        if w=='駅': o.append(w);continue
        if w in XF: o.append(XF[w]);continue
        if re.fullmatch(r"[\dA-Z&+°]+",w) and (len(w)<4 or re.search(r'\d',w)): o.append(w);continue
        c=w.capitalize() if w.isupper() else w
        if c in XF: o.append(XF[c]);continue
        m=re.match(r"^([dDlLsS])'(.+)$",c)
        p=None
        if m and m[2] in XF:
            r=XF[m[2]];p={'d':{'ア':'ダ','イ':'ディ','エ':'デ','オ':'ド','ウ':'ドゥ'},'l':{'ア':'ラ','イ':'リ','エ':'レ','オ':'ロ','ウ':'ル'}}.get(m[1].lower(),{}).get(r[0]);p=p+r[1:] if p else r
        if not p:
            z=CA.get('fr'+c)
            if z is None: preload([c],'fr');z=CA['fr'+c]
            if i and W[i-1] in('Saint','St') and c[0].lower() in 'aeiouyéèêâœ' : z='t'+z
            p=ipa(z,'fr')
        o.append(p or w)
    s=_join(o);return s and re.sub('サン・(?=[タティテト])','サン',s) if re.search("Saint-[AEIOUYÉÈÊÂŒ]",q) else s
def de(q):
    o=[]
    for w in [w for w in re.split(r"[\s\-–—_,():]+",q) if w]:
        if w in XD or w+'.' in XD: o.append(XD.get(w,XD.get(w+'.')));continue
        for y in w.split('/'):
            y=y.strip('.')
            if not y: continue
            if y in XD: o.append(XD[y]);continue
            if re.fullmatch(r"[\dA-Z&+]+",y): o.append(y);continue
            t='';b=y
            for a,k in(('strasse','シュトラーセ'),('str','シュトラーセ'),('allee','アレー'),('heim','ハイム'),('hausen','ハウゼン'),('kirchen','キルヒェン'),('brunn','ブルン'),('steig','シュタイク'),('stein','シュタイン'),('feld','フェルト'),('park','パルク'),('markt','マルクト'),('hafen','ハーフェン'),('furt','フルト'),('garten','ガルテン'),('werk','ヴェルク'),('hof','ホーフ'),('born','ボルン'),('straße','シュトラーセ'),('platz','プラッツ'),('bahnhof','駅'),('brücke','ブリュッケ'),('matte','マッテ'),('gasse','ガッセ'),('weg','ヴェーク'),('spital','病院'),('schulhaus','学校'),('kirche','教会'),('friedhof','墓地'),('wil','ヴィル'),('ikon','イコン'),('stadt','シュタット'),('dorf','ドルフ'),('berg','ベルク'),('burg','ブルク'),('tal','タール'),('wald','ヴァルト'),('feld','フェルト'),('bach','バッハ'),('ach','アッハ'),('au','アウ')):
                if b.endswith(a) and len(b)>len(a)+2: t=k;b=b[:-len(a)];break
            if t:
                if b in XD: p={'Nord':'ノルト','Süd':'ズュート','Ost':'オスト','West':'ヴェスト','Haupt':'ハウプト','Bahnhof':'バーンホーフ','Hafen':'ハーフェン','Schule':'シュール','Friedhof':'フリートホーフ'}.get(b,XD[b])+t
                else:
                    if 'de'+b not in CA: preload([b],'de')
                    p=(ipa(CA['de'+b]+{'イコン':'ikɔn','アッハ':'ax','アウ':'aʊ'}[t],'de',b+{'イコン':'ikon','アッハ':'ach','アウ':'au'}[t]) if t in('イコン','アッハ','アウ') else ipa(CA['de'+b],'de',b)+t)
            else:
                if 'de'+y not in CA: preload([y],'de')
                p=ipa(CA['de'+y],'de',y)
            o.append(p or y)
    return _join(o)
def simple(q,X,f,rx):
    q=re.sub(r'\s*\(.*?\)\s*|[«»"“”]',' ',q).strip()
    m=re.fullmatch(r'(?:О\.?\s?п\.?\s*|Платформа\s+|Пл\.?\s*|Роз.?їзд\s+|Блок-пост\s+|Пост\s+|[Рр]зд\.?\s*)?(\d+)(?:-?й)?\s*(?:км|km|Км|КМ)\.?.*',q)
    if m: return m[1]+'km地点'
    o=[]
    for w in re.split(r'[\s\-–—/,→]+',q):
        z=X.get(w,X.get(w.capitalize() if w.isupper() and len(w)>4 else w))
        if z is None: z=X.get(w.strip('.№:;'))
        w=w.strip('.№:;')
        if z is not None: o.append(z);continue
        if not w: continue
        if re.search(rx,w):
            m=re.match(r"^(\d+)-?[а-яії]{1,3}$",w)
            if m: o.append('第'+m[1])
            elif re.fullmatch(r"[A-ZÇĞİÖŞÜ]{2,4}|[A-Z]\d*[A-Z]?",w) and X is XT: o.append(w)
            else: z=re.sub(r"\d",'',w);o.append(f(z)+''.join(re.findall(r'\d+',w)))
        elif re.search(r'[\dA-Za-z]',w): o.append(w)
    return _join(o)
def turkish(q): return simple(q,XT,tr,'[A-Za-zÇĞİÖŞÜçğıöşü]')
def ukr(q):
    if not re.search('[А-Яа-яІЇЄієї]',q): return fr(q) if 0 else None
    return simple(q,XU,ua,'[А-Яа-яІЇЄҐієїґ]')
def ital(q):
    return _join([XI[w] if w in XI else it(w) if re.search('[a-z]',w.lower()) else w for w in re.split(r"[\s\-–/,()]+",q) if w])
def swiss(q,ll):
    x,y=ll
    if y<46.5 and 8.4<x<9.25 and not(y>46.47): return ital(q)
    if x<7.0 or y<46.4 and x<7.55 or x<7.47 and 47.2<y<47.4 or re.search("[éèêàçœâôîÉ]|^(Le|La|Les|Saint|Gare|Chez|Pont|Bois) ",q) and x<7.6: 
        if not re.search('strasse|platz|dorf|wil$|ingen$',q): return fr(q)
    return de(q)
XN=_t('''Amsterdam=アムステルダム|Rotterdam=ロッテルダム|Den Haag=デン・ハーグ|Haag=ハーグ|Haagse=ハーグ|Utrecht=ユトレヒト|Eindhoven=アイントホーフェン|Groningen=フローニンゲン|Leeuwarden=レーワルデン|Zwolle=ズヴォレ|Arnhem=アーネム|Nijmegen=ナイメーヘン|Maastricht=マーストリヒト|Breda=ブレダ|Tilburg=ティルブルフ|Haarlem=ハールレム|Leiden=ライデン|Delft=デルフト|Gouda=ゴーダ|Schiphol=スキポール|Alkmaar=アルクマール|Hoorn=ホールン|Enkhuizen=エンクハイゼン|Deventer=デーフェンテル|Zutphen=ズトフェン|Apeldoorn=アペルドールン|Amersfoort=アメルスフォールト|Hilversum=ヒルフェルスム|Almere=アルメレ|Lelystad=レリスタット|Venlo=フェンロ|Roermond=ルールモント|Weert=ウェールト|Dordrecht=ドルドレヒト|Roosendaal=ローゼンダール|Vlissingen=フリシンゲン|Middelburg=ミデルブルフ|Hertogenbosch=スヘルトーヘンボス|Enschede=エンスヘデ|Hengelo=ヘンゲロ|Almelo=アルメロ|Antwerpen=アントウェルペン|Brussel=ブリュッセル|Gent=ヘント|Brugge=ブルッヘ|Oostende=オーステンデ|Mechelen=メヘレン|Leuven=ルーヴェン|Hasselt=ハッセルト|Genk=ヘンク|Kortrijk=コルトレイク|Ieper=イーペル|Aalst=アールスト|Lier=リール（リエール）|Turnhout=トゥルンハウト|Knokke=クノッケ|Heist=ハイスト|Blankenberge=ブランケンベルヘ|Zeebrugge=ゼーブルッヘ|Centraal=中央駅|Station=駅|station=駅|Centrum=中心|Noord=北|Zuid=南|Oost=東|West=西|Luchthaven=空港|Airport=空港|Haven=港|Markt=マルクト|Ziekenhuis=病院|Universiteit=大学|Universitair=大学|Brug=橋|brug=橋|Stadion=スタジアム|Begraafplaats=墓地|School=学校|Museum=博物館|Kerk=教会|Remise=車庫|Depot=車庫|De=デ|de=デ|Den=デン|den=デン|Het=ヘット|het=ヘット|Van=ファン|van=ファン|der=デル|en=・|aan=アーン|Sint=シント|Zee=ゼー|zee=ゼー|s='s|'s=ス|Oude=アウデ|Oud=アウト|Nieuw=ニュー|Nieuwe=ニーウェ|Nieuwerkerk=ニューウェルケルク|Plein=プレイン|Kasteel=城|Berchem=ベルヘム|Kunst=クンスト|Metro=地下鉄''')
SFN=[('straat','ストラート'),('laan','ラーン'),('plein','プレイン'),('weg','ウェフ'),('dijk','ダイク'),('kade','カーデ'),('gracht','フラフト'),('brug','ブルフ'),('park','パルク'),('dam','ダム'),('veen','フェーン'),('huizen','ハイゼン'),('berg','ベルフ'),('burg','ブルフ'),('dorp','ドルプ'),('kerke','ケルケ'),('kerk','ケルク'),('hout','ハウト'),('hof','ホフ'),('singel','シンゲル'),('wijk','ワイク'),('haven','ハーフェン'),('gem','ヘム'),('hem','ヘム'),('zijde','ゼイデ'),('lei','レイ')]
def nl(q):
    q=q.replace('’',"'").replace('Centraal Station','Centraal').replace(' en ',' ');q=re.sub(r"^'s[- ](Hertogenbosch|Gravenhage|Gravenzande)",r'\1',q);o=[]
    for w in [w for w in re.split(r"[\s\-–—_,.():/&]+",q) if w]:
        if w in XN: o.append(XN[w]);continue
        if re.fullmatch(r"[\dA-Z+]+",w): o.append(w);continue
        t='';b=w
        for a,k in SFN:
            if b.endswith(a) and len(b)>len(a)+2: t=k;b=b[:-len(a)];break
        if t and b in XN: o.append(XN[b]+t);continue
        if 'nl'+b not in CA: preload([b],'nl')
        z=re.sub('[xχɣ](?=[^aeiouɑɛɪɔʏyøəœʌ]|$)','f',CA['nl'+b].replace('ː','ː')).replace('x','h').replace('χ','h').replace('ɛi','ai').replace('œy','ai').replace('ʌu','au').replace('ɣ','h').replace('ʋ','w').replace('v','f').replace('ʌʊ','au').replace('ɵ','u').replace('ʏ','u')
        o.append((ipa(z,'nl',b) or b)+t)
    return _join(o)
XP=_t('''Granica=国境|granica=国境|Państwa=|państwa=|GP=国境|Frankfurt=フランクフルト|Görlitz=ゲルリッツ|Guben=グーベン|Horka=ホルカ|Kietz=キーツ|Forst=フォルスト|Löcknitz=レックニッツ|(Oder)=|Warszawa=ワルシャワ|Kraków=クラクフ|Łódź=ウッチ|Wrocław=ヴロツワフ|Poznań=ポズナン|Gdańsk=グダニスク|Gdynia=グディニャ|Sopot=ソポト|Szczecin=シュチェチン|Bydgoszcz=ビドゴシュチュ|Lublin=ルブリン|Białystok=ビャウィストク|Katowice=カトヴィツェ|Częstochowa=チェンストホヴァ|Toruń=トルン|Olsztyn=オルシュティン|Kielce=キェルツェ|Radom=ラドム|Rzeszów=ジェシュフ|Opole=オポーレ|Zakopane=ザコパネ|Malbork=マルボルク|Oświęcim=オシフィエンチム（アウシュヴィッツ）|Bielsko=ビェルスコ|Biała=ビャワ|Gliwice=グリヴィツェ|Zabrze=ザブジェ|Bytom=ビトム|Sosnowiec=ソスノヴィェツ|Tarnów=タルヌフ|Przemyśl=プシェミシル|Przeworsk=プシェヴォルスク|Kędzierzyn=ケンジェジン|Koźle=コジレ|Główny=中央駅|Główna=中央駅|Główne=中央駅|Gł.=中央駅|Centralna=中央駅|Centralny=中央|Zachodnia=西|Zachodni=西|Zachodnie=西|Wschodnia=東|Wschodni=東|Wschodnie=東|Północ=北|Północna=北|Północny=北|Południe=南|Południowa=南|Południowy=南|Dworzec=駅|dworzec=駅|Dw.=駅|PKP=鉄道駅|Lotnisko=空港|Port=港|Plac=広場|Pl.=広場|pl.=広場|Rynek=ルイネク（市場広場）|Rondo=ロータリー|rondo=ロータリー|Most=橋|most=橋|Szpital=病院|Cmentarz=墓地|Zajezdnia=車庫|Pętla=折り返し|Stadion=スタジアム|Politechnika=工科大学|Uniwersytet=大学|Uniwersytecka=ウニヴェルスィテツカ|Muzeum=博物館|Kościół=教会|Park=公園|Zoo=動物園|ZOO=動物園|Osiedle=団地|Os.=団地|os.=団地|Osobowa=旅客駅|Towarowy=貨物駅|Towarowa=貨物駅|Miasto=市内|Metro=地下鉄|Szkoła=学校|Teatr=劇場|Ratusz=市庁舎|Urząd=役所|Centrum=中心|Las=森|Plaża=海岸|Stocznia=造船所|Kopalnia=鉱山|Huta=製鉄所|Śródmieście=シルドミェシチェ|Zdrój=ズドルイ|Śląski=シロンスキ|Śląskie=シロンスキェ|Śląska=シロンスカ|Pomorski=ポモルスキ|Wielkopolski=ヴィエルコポルスキ|Mazowiecki=マゾヴィエツキ|I=1|II=2|III=3|IV=4|i=・|na=ナ|w=フ|im.=''')
def pol(w):
    w=w.lower()
    for a,b in(('szcz','S C'),('sz','S'),('cz','C'),('dź|dzi(?=[aąeęoóu])','Z'),('dż|drz','Z'),('dz(?!i)','z'),('rz','Z'),('ż','Z'),('ź|zi(?=[aąeęoóu])','Zj'),('ch','x'),('ś|si(?=[aąeęoóu])','Sj'),('ć|ci(?=[aąeęoóu])','Cj'),('si','Si'),('ci','Ci'),('zi','Zi'),('ni(?=[aąeęoóu])','N'),('ń(?=[^aeiou]|$)','n'),('ń','N'),('i(?=[aąeęoóu])','j'),('ł','W'),('w','v'),('W','w'),('c','c'),('y','i'),('ó','u'),('ą(?=[bp])','om'),('ą','on'),('ę(?=[bp])','em'),('ę$','e'),('ę','en'),('x','h'),(' ','')): w=re.sub(a,b,w)
    w=re.sub('([SCZ])j(?![aeou])',r'\1',w);w=re.sub('([SCZ])j',r'\1',w);w=re.sub('N(?![aeiou])','n',w)
    w=re.sub('(?<=[ptkhfC])Z','S',w)
    w=re.sub('v(?=[ptksSCchf]|$)','f',w);w=re.sub('g$','k',w);w=re.sub('d$','t',w);w=re.sub('b$','p',w);w=re.sub('z$','s',w);w=re.sub('Z$','S',w);w=re.sub('w(?![aeiou])','u',w)
    return syl([(c,0,0) if c in COL else c for c in w if c in COL or c in ROW],'pl').replace('ウイ','ウィ')
def polish(q):
    q=re.sub(r'(?<=\D) 0?\d{1,2}$','',q).replace('św.','聖').replace('Św.','聖');q=re.sub(r'^(?:al\.|Al\.|Aleja|Aleje) (.*)',r'\1通り',q);return simple(q,XP,pol,'[A-Za-ząćęłńóśźżĄĆĘŁŃÓŚŹŻ]')
XB={**XU,**_t('''Мінск=ミンスク|Мінскі=ミンスキ|Брэст=ブレスト|Гомель=ホメリ|Магілёў=マヒリョウ|Віцебск=ヴィーツェプスク|Гродна=フロドナ|Бабруйск=バブルイスク|Баранавічы=バラーナヴィチ|Пінск=ピンスク|Орша=オルシャ|Ворша=オルシャ|Полацк=ポラツク|Маладзечна=マラジェチナ|Ліда=リダ|Жлобін=ジュロビン|Мазыр=マズィル|Лунінец=ルニネツ|Слуцк=スルツク|Салігорск=サリホルスク|Барысаў=バリーサウ|Пасажырскі=旅客駅|Цэнтральная=中央|Цэнтральны=中央|Паўночны=北|Паўднёвы=南|Усходняя=東|Усходні=東|Заходняя=西|Заходні=西|Таварная=貨物駅|Таварны=貨物駅|Сартавальная=操車場|Плошча=広場|плошча=広場|вуліца=通り|Вуліца=通り|вул.=通り|праспект=大通り|Чыгуначны=鉄道|вакзал=駅|Вакзал=駅|Аўтавакзал=バスターミナル|завод=工場|Завод=工場|парк=公園|Парк=公園|Школа=学校|школа=学校|Бальніца=病院|бальніца=病院|Паліклініка=診療所|паліклініка=診療所|Універсітэт=大学|універсітэт=大学|Інстытут=研究所|інстытут=研究所|Стадыён=スタジアム|Рынак=市場|рынак=市場|Музей=博物館|музей=博物館|Тэатр=劇場|тэатр=劇場|Дэпо=車庫|дэпо=車庫|Мост=橋|мост=橋|вёска=村|пасёлак=団地|Аэрапорт=空港|Могілкі=墓地|могілкі=墓地|станцыя=|Станцыя=|метро=地下鉄駅|і=・|Мікрараён=団地|мікрараён=団地|Раз'езд=信号場|раз'езд=信号場|Кальцо=環状|Рамонтны=修理''')}
def belarus(q):
    if not re.search('[А-Яа-яЎўІі]',q): return None
    f=lambda w:ua(re.sub('ый$','ы',w.lower().replace('ў','в').replace('ы','и').replace('дзь','дь').replace('дз(?=[яеёюі])','д')).replace('э','е').replace('ё','йо') if 0 else _bel(w))
    return simple(q,XB,_bel,"[А-Яа-яЎўІіЁё]")
def _bel(w):
    w=w.lower().replace("'",'').replace('’','').replace('ʼ','');L=[];n=len(w);i=0
    V={'а':'a','о':'o','у':'u','э':'e','ы':'i','і':'i','е':'je','ё':'jo','ю':'ju','я':'ja'};C={**UC,'г':'h','ў':'','щ':'SC'}
    while i<n:
        c=w[i];x=w[i+1:i+2]
        if c=='ў': L.append(('u',0,0))
        elif c in V:
            z=V[c]
            if len(z)>1 and not(z=='je' and L and not isinstance(L[-1],tuple)): L.append('j')
            L.append((z[-1],0,0))
        elif c=='ь':
            if L and L[-1]=='s' and x=='к': L[-1]='Y'
            elif L and L[-1]=='c' and x: L[-1]='Q'
            elif L and L[-1] in('l','r') : L.append(('i',0,0))
            elif L and L[-1]=='n' and not x: L.append(('i',0,0))
            elif L and L[-1]=='c': L[-1]='C'
        elif c=='д' and x=='з': L.append('Z' if w[i+2:i+3] in tuple('яеёюіь') else 'z');i+=2;continue
        elif c=='ц' and x and x in 'яеёюі': L.append('C')
        else:
            for y in C.get(c,''): L.append(y)
        i+=1
    return syl(L,'ua')
def belgian(q,ll):
    x,y=ll
    if 4.24<x<4.48 and 50.77<y<50.92 and ' - ' in q: return fr(q.split(' - ')[0])
    if y>50.74 or y>50.69 and x<4.0 and x>2.9: return nl(q)
    if x>5.95 and 50.2<y<50.75 and re.search('dorf|en$|bach|heim|ä|ü|ö',q): return de(q)
    return fr(q)
AT=dict([('ヴィーン','ウィーン'),('ドーナウ','ドナウ'),('ヨーハン','ヨハン'),('マリーアー','マリア'),('マリーア','マリア'),('ヴィラッハ','フィラッハ'),('ヴェーエル・','ヴィーナー・'),('グムンデン','グムンデン'),('ゲームンデン','グムンデン'),('ユップス','イップス'),('ユプス','イップス'),('ユッブス','イップス'),('ヴォルクラ','フェルク'),('アー・デー・','アン・デア・'),('ゲニグル','グニーグル'),('マルヘック','マルヒェック'),('デーエル・','ドクトル・'),('ヴァイトホーフェン・イップス','ヴァイトホーフェン・アン・デア・イップス'),('ペーター・','ペーター・'),('・ネー',''),('・ガセ','・ガッセ'),('ティーロール','チロル'),('エステーマライン・エステーローレンツェン','ザンクト・マライン・ザンクト・ローレンツェン'),('ターミネル','ターミナル'),('シュタディオーン','シュタディオン'),('レーオンハルト','レオンハルト'),('ヨーゼーフス','ヨーゼフス'),('ルードルフ','ルドルフ'),('アン・デア・セイフェン','アン・デア・ザーフェン'),('インネンツェントルム','センター')])
def austrian(q):
    old=False;m=re.match(r"\[?(?:Ehem\.?|ehem\.?|Ehemalige[rs]?|ehemalige[rs]?|Alte[rs]?|alte[rs]?) (?:Bahnhof|Haltestelle|Hst\.?|Bf\.?|Haltepunkt|Station|Ausweiche|Ladestelle|Lade- und Haltestelle|Verladestelle)?\s*(.+?)\]?$",q)
    if m: q=m[1];old=True
    q=re.sub(r'\bSt\.(?=[A-Z])','St. ',q);q=re.sub(r'\b(Haltestelle|Hst\.?|Bf\.) (?=[A-ZÄÖÜ])','',q)
    n=german(q)
    if not n: return None
    for a,b in AT.items(): n=n.replace(a,b)
    n=re.sub('湖(?=[ァ-ヴ])','ゼー',n);n=re.sub(r'(?<=[ァ-ヴー])ガセ(?=・|$)','ガッセ',n)
    return n+('（旧駅）' if old else '')
def german(q):
    q=re.sub(r'(?<=\S)\s*\([^)]*\)','',q);q=re.sub(r'^(?:S\+U|U\+S|S/U|U|S) (?=\w)','',q);q=re.sub(r' (?:Hp|HP|Hst|Bf)$','',q)
    q=re.sub(r'\((?:[A-Z][a-z]{0,3}\.?|[A-Z]{2,4}|DB|U|S|tief|S-Bahn|Fernbf|[a-z]\w*)\)','',q);q=re.sub(r'\s*\(b(?:ei)?\.? .*?\)','',q);q=re.sub(r'\bHBF\b','Hbf',q);q=re.sub(r'(?<=\w) (?:S-Bahn|U-Bahn)$','',q)
    return de(q)
XC=_t('''Franzensbad=フランツェンスバート|Bad=バート|Brambach=ブランバッハ|Furth=フルト|im=イム|Wald=ヴァルト|Ebersbach=エーバースバッハ|Johanngeorgenstadt=ヨハンゲオルゲンシュタット|Falkenau=ファルケナウ|Graslitz=グラスリッツ|Zwotental=ツヴォーテンタール|Meidling=マイドリング|Wien=ウィーン|Stockerau=シュトッケラウ|Marktredwitz=マルクトレドヴィッツ|Hof=ホーフ|Nürnberg=ニュルンベルク|vjezd=|中央駅=中央駅|マサリク駅=マサリク駅|プラハ側郊外=プラハ側郊外|Žďár=ジュジャール|Žďárec=ジュジャーレツ|Žďárná=ジュジャールナー|pod=ポド|Pod=ポド|v=フ|nad=ナド|u=ウ|náměstí=広場|Náměstí=広場|nám=広場|zastávka=停留所|Zastávka=停留所|nádraží=駅|Nádraží=駅|nádr=駅|žst=駅|Praha=プラハ|Prahy=プラヒ|Prague=プラハ|Praze=プラハ|Brno=ブルノ|Brna=ブルナ|Ostrava=オストラヴァ|Ostravy=オストラヴィ|Ostravou=オストラヴォウ|Plzeň=プルゼニ|Plzně=プルズニェ|Olomouc=オロモウツ|Liberec=リベレツ|Děčín=ジェチーン|Hradec=フラデツ|Králové=クラーロヴェー|Pardubice=パルドゥビツェ|město=市内|Město=ムニェスト|Mesto=ムニェスト|hlavní=中央|Hlavní=中央|hl=中央|hl.n=中央駅|hln=中央駅|předměstí=郊外|střed=中心|sídliště=団地|Sídliště=団地|třída=大通り|Třída=大通り|tř=大通り|most=橋|sady=公園|park=公園|Park=公園|divadlo=劇場|Divadlo=劇場|radnice=市役所|Radnice=ラドニツェ|nemocnice=病院|Nemocnice=病院|Poliklinika=診療所|poliklinika=診療所|škola=学校|Škola=学校|zahrada=庭園|Zoologická=動物の|vodárna=水道局|smyčka=折り返し|Vozovna=車庫|vozovna=車庫|hřbitovy=墓地|hřbitov=墓地|Hřbitov=墓地|Hřbitovy=墓地|Krematorium=火葬場|krematorium=火葬場|obec=村|Muzeum=ムゼウム（博物館）|muzeum=博物館|Výstaviště=見本市会場|výstaviště=見本市会場|Zoo=動物園|ZOO=動物園|Letiště=空港|letiště=空港|Mosnov=モシュノフ|Univerzita=大学|univerzita=大学|Pošta=郵便局|pošta=郵便局|Hotel=ホテル|Stadion=スタジアム|stadion=スタジアム|Úřad=役所|úřad=役所|státní=国|hranice=境|Hranice=フラニツェ|východ=東|západ=西|sever=北|jih=南|Východ=東|Západ=西|horní=上|dolní=下|Horní=ホルニー|Dolní=ドルニー|MPD=小さな鉄道|I=I|P=P|Pavlova=パヴロヴァ|II=II|III=III|IV=IV|km=km|n=ナド|N=ナド|n.L=ナド・ラベム|L=ラベム|odb=分岐|odbočka=分岐|výhybna=信号場|Depo=車庫|depo=車庫|Masarykovo=マサリク|Hostivař=ホスティヴァシュ|Lysá=リサー|Smíchov=スミーホフ|Smíchovské=スミーホフ|Holešovice=ホレショヴィツェ|Pražského=プラジュスケーホ|Křižíkova=クジジーコヴァ|Jičín=イチーン|Jindřichův=インジフーフ|Jeseník=イェセニーク|České=チェスケー|Budějovice=ブジェヨヴィツェ|Zdice=ズジツェ|Kladno=クラドノ|Beroun=ベロウン|Cheb=ヘプ|Aš=アシュ|Gmünd=グミュント|NÖ=ニーダーエスターライヒ|Zittau=ツィッタウ|Louis=ルイ|Strossmayerovo=ストロスマイヤー|Eden=エデン|Flora=フローラ|Motol=モトル|Barrandov=バランドフ|Tesco=テスコ|IKEA=イケア|Dioss=|Museum=博物館|Kunovice=クノヴィツェ|Ztracenka=ズトラツェンカ|Dr=博士|gen=ゲネラーラ|sv=聖|Sv=聖|Svatého=スヴァテーホ|cukrovar=製糖工場|lom=採石場|důl=炭鉱|rozvodna=変電所|seř=操車場|st=|OÚ=村役場|ČD=|MHD=|bývalá=旧|zrušená=旧|''')
def czk(w):
    w=w.lower()
    for a,b in (('ch','x'),('qu','kv'),('ph','f'),('ck','k'),('w','v'),('ü','y'),('ö','e'),('ä','e'),('ß','s'),
      ('^ji','i'),('^jí','í'),('dě','Zě'),('tě','Cě'),('ně','Ně'),('mě','mNě'),('d(?=[ií])','D'),('n(?=[ií])','N'),('ď','Z'),('ť','C'),('ň(?=[aeiouáéíóú])','N'),('ň','N'),
      ('dž','Z'),('dř','Z'),('(?<=[ptkxfsSCc])ř','S'),('ř(?=[ptkxfsšSCcč])','S'),('ř$','S'),('ř','Z'),('š','S'),('č','C'),('ž','Z'),('x','h')): w=re.sub(a,b,w)
    w=re.sub('SS','S',w)
    if w.endswith('ie'): w=w[:-2]+'ije'
    w=re.sub('v(?=[ptksSCchf]|$)','f',w);w=re.sub('z(?=[ptkSCch]|$)','s',w);w=re.sub('Z(?=[ptkch]|$)','S',w);w=re.sub('d$','t',w);w=re.sub('b(?=[ptksSCch]|$)','p',w);w=re.sub('g$','k',w)
    w=re.sub('D','Z',w);w=re.sub('y','i',w);w=re.sub('ý','í',w);w=re.sub('ů','ú',w)
    L=[];V=dict(zip('áéíóú','aeiou'))
    for i,c in enumerate(w):
        if c in 'aeiou': L.append((c,0,0))
        elif c in V: L.append((V[c],1,0))
        elif c=='ě':
            if L and L[-1] in('Z','C','N'): L.append(('e',0,0))
            else: L+=['j',('e',0,0)]
        elif c=='j' and i+1<len(w) and w[i+1] not in 'aeiouáéíóúě': L.append('j')
        elif c in ROW: L.append(c)
    s=syl(L,'cz')
    return re.sub('ニュ$|ニュ(?=[カ-ヂツ-ドハ-ポ])','ニ',s).replace('イイ','イ').replace('ビエ','ビェ').replace('ピエ','ピェ').replace('ミエ','ミェ').replace('ヴイェ','ヴィェ').replace('ヴィエ','ヴィェ').replace('ムニュ','ムニュ')
def czech(q):
    q=re.sub(r'\bhl\.? ?n(?:ádr)?\.?\b|hlavní nádraží|Hlavní nádraží','中央駅',q);q=re.sub(r'Masarykovo nádraží','マサリク駅',q);q=re.sub(r'(?:[Pp]ražské předměstí)','プラハ側郊外',q)
    m=re.match(r'(?:[Nn]áměstí|[Nn]ám\.) (.+)$',q);q=m[1]+' náměstí' if m else q
    m=re.match(r'(?:Sídliště|Vozovna|Nemocnice|Poliklinika|Hřbitov|Škola|Stadion|Divadlo|Krematorium|[Tt]řída|Nádraží) (.+)$',q);q=m[1]+' '+q[:q.index(' ')] if m else q
    return simple(q,XC,czk,'[A-Za-zÁ-ž]')
XI.update(_t('''Marsiglia=マルセイユ|Ligure=リーグレ|Iseo=イゼーオ|Arnoldstein=アルノルトシュタイン|Hermagor=ヘルマゴーア|Lucia=ルチア|Stefano=ステファノ|Bagheria=バゲリーア|Cinque=チンクエ|Oreto=オレート|Brennero=ブレンネロ|Lambro=ランブロ|Cristoforo=クリストーフォロ|Domenico=ドメニコ|Francesco=フランチェスコ|Paolo=パオロ|Albero=アルベロ|Lamezia=ラメツィア|Eufemia=エウフェミア|Antonio=アントニオ|Isili=イジリ|Mandas=マンダス|Arbatax=アルバタクス|Tevere=テヴェレ|Subiaco=スビアーコ|Garda=ガルダ|Trapani=トラーパニ|Rocca=ロッカ|Assago=アッサーゴ|Fiorentino=フィオレンティーノ|Roma=ローマ|Napoli=ナポリ|Torino=トリノ|Venezia=ヴェネツィア|Firenze=フィレンツェ|Bologna=ボローニャ|Genova=ジェノヴァ|Palermo=パレルモ|Verona=ヴェローナ|Trieste=トリエステ|Bari=バーリ|Catania=カターニア|Messina=メッシーナ|Padova=パドヴァ|Trento=トレント|Bolzano=ボルツァーノ|Merano=メラーノ|Brescia=ブレシア|Bergamo=ベルガモ|Modena=モデナ|Parma=パルマ|Pisa=ピサ|Siena=シエーナ|Perugia=ペルージャ|Ancona=アンコーナ|Livorno=リヴォルノ|Rimini=リミニ|Ravenna=ラヴェンナ|Ferrara=フェラーラ|Vicenza=ヴィチェンツァ|Treviso=トレヴィーゾ|Udine=ウーディネ|Gorizia=ゴリツィア|Pescara=ペスカーラ|Foggia=フォッジャ|Lecce=レッチェ|Taranto=ターラント|Brindisi=ブリンディジ|Cagliari=カリアリ|Sassari=サッサリ|Olbia=オルビア|Siracusa=シラクーザ|Ragusa=ラグーザ|Agrigento=アグリジェント|Trapani=トラーパニ|Caltanissetta=カルタニッセッタ|Reggio=レッジョ|Calabria=カラブリア|Emilia=エミリア|Cosenza=コゼンツァ|Catanzaro=カタンザーロ|Potenza=ポテンツァ|Matera=マテーラ|Salerno=サレルノ|Sorrento=ソレント|Pompei=ポンペイ|Ercolano=エルコラーノ|Caserta=カゼルタ|Benevento=ベネヴェント|Avellino=アヴェッリーノ|Campobasso=カンポバッソ|Aquila=アクイラ|Terni=テルニ|Orte=オルテ|Orvieto=オルヴィエート|Assisi=アッシジ|Foligno=フォリーニョ|Arezzo=アレッツォ|Lucca=ルッカ|Pistoia=ピストイア|Prato=プラート|Spezia=スペツィア|Savona=サヴォーナ|Ventimiglia=ヴェンティミリア|Sanremo=サンレモ|Imperia=インペリア|Cuneo=クーネオ|Asti=アスティ|Alessandria=アレッサンドリア|Novara=ノヴァーラ|Vercelli=ヴェルチェッリ|Biella=ビエッラ|Aosta=アオスタ|Ivrea=イヴレーア|Varese=ヴァレーゼ|Lecco=レッコ|Sondrio=ソンドリオ|Tirano=ティラーノ|Pavia=パヴィア|Cremona=クレモナ|Mantova=マントヴァ|Piacenza=ピアチェンツァ|Lodi=ローディ|Monza=モンツァ|Saronno=サロンノ|Malpensa=マルペンサ|Fiumicino=フィウミチーノ|Viterbo=ヴィテルボ|Civitavecchia=チヴィタヴェッキア|Termini=テルミニ|Tiburtina=ティブルティーナ|Stazione=駅|stazione=駅|Centrale=中央|C.le=中央|Cle=中央|Porta=ポルタ|Nuova=ヌオーヴァ|Susa=スーザ|Marittima=マリッティマ|Via=通り|Viale=大通り|Corso=大通り|Piazza=広場|P.za=広場|Piazzale=広場|Largo=広場|Fs=|RhB=|MC=|M2=M2|Nuovo=ヌオーヴォ|Casale=カザーレ|Casal=カザル|V.le=大通り|Wagner=ワーグナー|Zagarolo=ザガローロ|Vecchio=ヴェッキオ|Duomo=ドゥオーモ|Ospedale=病院|Università=大学|Aeroporto=空港|Parco=公園|Stadio=スタジアム|Capolinea=終点|Fermata=停留所|Deposito=車庫|Cimitero=墓地|Museo=博物館|Fiera=見本市会場|Scalo=貨物駅|FS=|FN=|FNM=|RFI=|Ex=旧|ex=旧|di=ディ|del=デル|dei=デイ|della=デッラ|delle=デッレ|degli=デッリ|dell=デル|d=ディ|sul=スル|sull=スル|al=アル|alla=アッラ|S=サン|Sta=サンタ|Ca=カ|M1=M1|M2=M2|M3=M3|M4=M4|M5=M5|Rho=ロー|Lido=リード|Isola=イーゾラ|Repubblica=レプッブリカ|Mestre=メストレ|Udine=ウーディネ|Pordenone=ポルデノーネ|Belluno=ベッルーノ|Rovigo=ロヴィーゴ|Forlì=フォルリ|Cesena=チェゼーナ|Faenza=ファエンツァ|Imola=イーモラ|Pesaro=ペーザロ|Macerata=マチェラータ|Teramo=テーラモ|Chieti=キエーティ|Sulmona=スルモーナ|Avezzano=アヴェッツァーノ|Frosinone=フロジノーネ|Latina=ラティーナ|Formia=フォルミア|Gaeta=ガエータ|Barletta=バルレッタ|Andria=アンドリア|Trani=トラーニ|Altamura=アルタムーラ|Gravina=グラヴィーナ|Crotone=クロトーネ|Paola=パオラ|Tropea=トロペーア|Rosarno=ロザルノ|Villa=ヴィッラ|Taormina=タオルミーナ|Enna=エンナ|Gela=ジェーラ|Oristano=オリスターノ|Nuoro=ヌーオロ|Iglesias=イグレシアス|Carbonia=カルボーニア|Carrara=カッラーラ|Massa=マッサ|Viareggio=ヴィアレッジョ|Empoli=エンポリ|Grosseto=グロッセート|Bardonecchia=バルドネッキア|Modane=モダーヌ|Brennero=ブレンネロ|Brenner=ブレンナー|Tarvisio=タルヴィジオ|Villach=フィラッハ|Fiumefreddo=フィウメフレッド|Colosseo=コロッセオ|Vaticano=ヴァチカン|Vaticani=ヴァチカン|Cadorna=カドルナ|Lingotto=リンゴット|Bicocca=ビコッカ|Centro=チェントロ|Nord=北|Sud=南|Est=東|Ovest=西|Garibaldi=ガリバルディ|Ostia=オスティア|Pontebba=ポンテッバ|Cortina=コルティナ|Ampezzo=ダンペッツォ|Calalzo=カラルツォ|Cristo=クリスト|Eur=エウル|EUR=エウル|Magliana=マリアーナ'''))
ST_='via viale corso piazza p.za p.zza piazzale largo ospedale università aeroporto parco stadio capolinea fermata deposito cimitero museo stazione'.split()
def italian(q,ll=(0,0)):
    m=re.match(r"(?i)(?:ex|vecchia|antica) (?:stazione|fermata|scalo)?(?: ferroviaria)?(?: fs)?(?: -)?\s*(?:di |del |della )?(.+)$",q.strip())
    if m and re.match('(?i)ex |vecchia staz|antica staz',q): return (italian(m[1],ll) or '')+'（旧駅）'
    x,y=ll
    if x>13.3 and y>45.5 and re.search(r'[/-].*[žščj]',q): q=re.split(r'\s*/\s*| - ',q)[0]
    p=[z.strip() for z in re.split(r"\s*/\s*|\s+-\s+|(?<=[a-z)]) (?=(?:Via|Viale|Corso|Piazza|Piazzale|Largo) )",q) if z.strip()]
    if len(p)>1 and not(y>45.95 and 10.3<x<12.6): return '・'.join(dict.fromkeys(z for z in (_ital1(w,ll) for w in p) if z)) or None
    return _ital1(q,ll)
def _ital1(q,ll):
    q=q.replace('’',"'");x,y=ll
    if '/' in q or ' - ' in q:
        p=[z.strip() for z in re.split(r'/| - ',q) if z.strip()]
        if len(p)==2 and y>45.95 and 10.3<x<12.6: # 南チロル（ドイツ語とイタリア語の2つの名前）
            g=lambda z:len(re.findall('(?i)ä|ö|ü|sch|ck|tz|w|k|bach|en$|berg|tal|dorf|ch$|er$|ing$|ns$|rf|ß|ls$',z));q=min(p,key=g) if g(p[0])!=g(p[1]) else next((z for z in p if z[-1] in 'aeio'),p[-1])
        elif len(p)==2 and re.search('(?i)strasse|straße|platz|bahnhof',p[0]): q=p[1]
    q=re.sub(r"\(.*?\)",'',q).strip();q=re.sub(r"\bC\.le\b|\bC\.LE\b",'Centrale',q);q=re.sub(r"\bP\.(?=[A-Zz])",'Porta ',q) if 0 else q
    q=re.sub(r"(?i)\b(d|l|dell|nell|sull|all|sant|quell|bell|un|c)'(?=[a-zà-ù])",lambda m:m[1]+'’',q);q=re.sub(r"\bS\. ?(?=[A-Z])",'San ',q)
    W=[w for w in re.split(r"[\s\-–/,()\"“”«».]+",q) if w];o=[]
    if len(W)>1 and W[0].lower() in ST_ and not(W[0].lower()=='stazione' and len(W)<2):
        W=W[1:]+[W[0].capitalize()]
        while len(W)>2 and W[0].lower() in('di','del','della','dei','delle','degli','dell'): W=W[1:]
    for w in W:
        c=w.capitalize() if w.isupper() and len(w)>3 else w
        if w in XI: o.append(XI[w]);continue
        if c in XI: o.append(XI[c]);continue
        if re.fullmatch(r"[\dA-Z&+°]+",w): o.append(w);continue
        m=re.match(r"(.+)’(.+)",c)
        if m:
            a=m[1].lower();r=XI.get(m[2]) or it(m[2])
            h={'d':dict(ア='ダ',イ='ディ',ウ='ドゥ',エ='デ',オ='ド'),'l':dict(ア='ラ',イ='リ',ウ='ル',エ='レ',オ='ロ'),'t':dict(ア='タ',イ='ティ',ウ='トゥ',エ='テ',オ='ト')}
            k={'d':'','l':'','un':'ウ'}.get(a);z=h['t' if a=='sant' else 'd' if a=='d' else 'l'].get(r[:1])
            o.append(({'dell':'デッ','nell':'ネッ','sull':'スッ','all':'アッ','sant':'サン','quell':'クエッ','bell':'ベッ','d':'','l':'','un':'','c':''}[a]+z+r[1:]) if z else r);continue
        c=c.strip("'’")
        if re.search('(?i)ä|ö|ü|sch(?![ie])|ck|tz|ß|bach|berg$|dorf',c): o.append(de(c));continue
        c and o.append(it(c) if re.search('[A-Za-zà-ù]',c) else c)
    return _join(o)

# ---- スペイン・ポルトガル・バルカンの国々（つづりから読む） ----
def _k(w,R,lang='x',long=False):
    for a,b in R: w=re.sub(a,b,w)
    w=re.sub('L(?=[aeiou])','lj',w).replace('L','l').replace('$','s')
    return syl([(c,0,0) if c in COL else c for c in w if c in COL or c in ROW],lang)
_AC=[('[áàâä]','a'),('[éèêë]','e'),('[íìîï]','i'),('[óòôö]','o'),('[úùû]','u')]
_ES=[('ü','w'),*_AC,('ñ','N'),('ch','C'),('sch','S'),('ll','L'),('qu(?=[ei])','k'),('gu(?=[ei])','G_'),('g(?=[ei])','h_'),('j','h_'),('c(?=[ei])','$'),('z','s'),('(?<!_)h(?!_)',''),('G_','g'),('h_','x'),('c','k'),('q','k'),('v','b'),('^x','s'),('x(?=[^aeiou]|$)','ks'),('gu(?=a)','gw'),('w(?=[ei])','u'),('y$','i'),('y(?=[^aeiou])','i'),('y','j'),('nb','mb'),('np','mp'),('(.)\\1',r'\1'),('^w(?=a)','w')]
def esk(w):
    w=w.lower();w=re.sub('(?<=[^x])x(?=[aeiou])','ks',w)
    R=[r for r in _ES if r[0] not in('h_',)];
    for a,b in R[:]: w=re.sub(a,b,w)
    w=re.sub('h_','h',w);w=re.sub('_','',w);w=re.sub('L(?=[aeiou])','lj',w).replace('L','l').replace('$','s')
    return syl([(c,0,0) if c in COL else c for c in w if c in COL or c in ROW],'es')
_CA=[('l·l|l\\.l','l'),*_AC,('ç','$'),('ny','N'),('(?<=[aeiou])ig$','C'),('tx','C'),('t[gj](?=[eia])','Z'),('(?<=[aeou])ix','S'),('x','S'),('^ll|ll','L'),('qu(?=[ei])','k'),('gu(?=[ei])','Q'),('g(?=[ei])','Z'),('j','Z'),('c(?=[ei])','$'),('(?<=[aeiou])s(?=[aeiou])','z'),('ss','s'),('h',''),('ch$','k'),('c','k'),('Q','g'),('v','v'),('y','i'),('(.)\\1',r'\1'),('q','k')]
_EU=[*_AC,('ñ','N'),('tx','C'),('tz|ts','c_'),('x','S'),('z','s'),('ll','L'),('c_','c'),('j(?=[aeou])','j'),('gi','gi'),('h',''),('y','i'),('v','b'),('rr','r')]
_GL=[*_AC,('ñ','N'),('ch','C'),('nh','n'),('ll','L'),('x','S'),('qu(?=[ei])','k'),('gu(?=[ei])','Q'),('g(?=[ei])','S'),('j','h'),('c(?=[ei])','$'),('z','s'),('(?<!S)h',''),('c','k'),('Q','g'),('v','b'),('y','i'),('rr','r')]
XS=_t("""Mendoza=メンドーサ|Ing=インヘニエロ|Ing.=インヘニエロ|Gral=ヘネラル|Gral.=ヘネラル|Dr=ドクトル|Dr.=ドクトル|Cnel=コロネル|Cnel.=コロネル|Tte=テニエンテ|Tte.=テニエンテ|Cap=カピタン|Pte=プレシデンテ|Pte.=プレシデンテ|Km=km|Km.=km|KM=km|Kilómetro=km|White=ホワイト|Chile=チリ|Perú=ペルー|Bolivia=ボリビア|Antofagasta=アントファガスタ|Bragado=ブラガド|Patagones=パタゴネス|Desvío=デスビオ|Oficina=オフィシナ|Madrid=マドリード|Barcelona=バルセロナ|Sevilla=セビリア|València=バレンシア|Valencia=バレンシア|Bilbao=ビルバオ|Bilbo=ビルバオ|Zaragoza=サラゴサ|Málaga=マラガ|Córdoba=コルドバ|Granada=グラナダ|Valladolid=バリャドリード|Santander=サンタンデール|Donostia=ドノスティア|San Sebastián=サン・セバスティアン|Gijón=ヒホン|Xixón=ヒホン|Oviedo=オビエド|Uviéu=オビエド|Coruña=コルーニャ|Santiago=サンティアゴ|Compostela=コンポステーラ|Vigo=ビーゴ|Cádiz=カディス|Jerez=ヘレス|Algeciras=アルヘシラス|Almería=アルメリア|Cartagena=カルタヘナ|Murcia=ムルシア|Alicante=アリカンテ|Alacant=アリカンテ|Toledo=トレド|Ávila=アビラ|Segovia=セゴビア|León=レオン|Burgos=ブルゴス|Pamplona=パンプローナ|Iruña=イルーニャ|Lleida=リェイダ|Girona=ジローナ|Tarragona=タラゴナ|Figueres=フィゲラス|Palma=パルマ|Sants=サンツ|Francesa=フランス|Portuguesa=ポルトガル|frontera=国境|francesa=フランス|Gasteiz=ガステイス|Vitoria=ビトリア|Hendaya=エンダイア|Hendaia=エンダイア|Latour=ラトゥール|Carol=カロル|Perpignan=ペルピニャン|Marvão=マルヴァン|Beirã=ベイラン|Plaza=広場|Plaça=広場|plaza=広場|Praza=広場|Avenida=大通り|Avinguda=大通り|Calle=通り|Carrer=通り|Paseo=遊歩道|Passeig=遊歩道|Estación=駅|Estació=駅|estación=駅|Hospital=病院|Universidad=大学|Universitat=大学|Aeropuerto=空港|Aeroport=空港|Parque=公園|Parc=公園|Puerto=プエルト|Puente=プエンテ|Terminal=ターミナル|Norte=北|Sur=南|Nord=北|Sud=南|Est=東|Central=中央|Cercanías=近郊|Apeadero=停留所|apeadero=停留所|Antigua=旧|antigua=旧|Antiguo=旧|Antic=旧|antiguo=旧|Port=ポルト|Metro=メトロ|del=デル|de=デ|la=ラ|las=ラス|los=ロス|el=エル|L'=|y=|i=|e=|Este=エステ|Oeste=オエステ|C/=|Av=大通り|Avda=大通り|Pza=広場|Cotxeres=車庫|AV=AV|Renfe=|FGC=|FEVE=|Euskotren=|Joaquín=ホアキン|Sorolla=ソローリャ|Atocha=アトーチャ|Chamartín=チャマルティン|Sol=ソル|Clara=クララ|Campoamor=カンポアモール|María=マリア|Zambrano=サンブラーノ|Kasko=カスコ|Zaharra=サアラ|Goya=ゴヤ|Sagrada=サグラダ|Família=ファミリア|Diagonal=ディアゴナル|Bifurcación=分岐|Bif=分岐|Bifurcació=分岐|Cargadero=積み込み場|Intercambiador=乗りかえ|Mercancías=貨物|Mercaderies=貨物|San=サン|Sant=サン|Santa=サンタ|Santo=サント|Ferrol=フェロル|Marín=マリン|Badajoz=バダホス|Mérida=メリダ|Cáceres=カセレス|Huelva=ウエルバ|Cuenca=クエンカ|Teruel=テルエル|Huesca=ウエスカ|Canfranc=カンフランク|Soria=ソリア|Logroño=ログローニョ|Irún=イルン|Irun=イルン|Güell=グエル|Montjuïc=モンジュイック|Montserrat=モンセラート|Núria=ヌリア|Nuria=ヌリア|Sóller=ソリェル|Alcázar=アルカサル|Aranjuez=アランフエス|Guadalajara=グアダラハラ|Elche=エルチェ|Elx=エルチェ|Alcoy=アルコイ|Xàtiva=シャティバ|Gandia=ガンディア|Castelló=カステリョン|Castellón=カステリョン|Boella=ボエリャ|Portbou=ポルトボウ""")
XP2=_t("""Brasil=ブラジル|Rio=リオ|Janeiro=ジャネイロ|Paulo=パウロ|Eng=エンジェニェイロ|Eng.=エンジェニェイロ|Engenheiro=エンジェニェイロ|Dr=ドトール|Dr.=ドトール|Rodoviária=バスターミナル|Km=km|Terminal=ターミナル|Aeroporto=空港|Shopping=ショッピング|Washington=ワシントン|Morumbi=モルンビ|Lisboa=リスボン|Porto=ポルト|Coimbra=コインブラ|Aveiro=アヴェイロ|Braga=ブラガ|Guimarães=ギマランイス|Faro=ファーロ|Évora=エヴォラ|Sintra=シントラ|Cascais=カスカイス|Setúbal=セトゥーバル|Santarém=サンタレン|Guarda=グアルダ|Covilhã=コヴィリャン|Viana=ヴィアナ|Castelo=カステロ|Régua=レグア|Pinhão=ピニャン|Entroncamento=エントロンカメント|Pampilhosa=パンピリョーザ|Campanhã=カンパニャン|São=サン|Bento=ベント|Santa=サンタ|Apolónia=アポローニア|Oriente=オリエンテ|Rossio=ロシオ|Belém=ベレン|Cais=カイス|Sodré=ソドレ|Fátima=ファティマ|Lagos=ラゴス|Beja=ベージャ|Elvas=エルヴァス|Badajoz=バダホス|Marvão=マルヴァン|Beirã=ベイラン|Vigo=ビーゴ|Estação=駅|estação=駅|Apeadeiro=停留所|Rua=通り|Avenida=大通り|Av=大通り|Praça=広場|Largo=広場|Hospital=病院|Universidade=大学|Aeroporto=空港|Parque=公園|Estádio=スタジアム|Mercado=市場|Norte=北|Sul=スル|Madrid=マドリード|Terreiro=テレイロ|Paço=パソ|Gaia=ガイア|Vila=ヴィラ|Nova=ノヴァ|Antiga=旧|Antigo=旧|Terminal=ターミナル|Oeiras=オエイラス|Ponte=ポンテ|Mina=鉱山|Pocinho=ポシーニョ|Tua=トゥア|e=|Cemitério=墓地|(Lx)=""")
_PT=[('ã[eo]s?$','aM'),('ões','oMis'),('õe','oMi'),('ão','aM'),('ã','aM'),('õ','oM'),*_AC,('ç','$'),('lh','L'),('nh','N'),('ch','S'),('qu(?=[ei])','k'),('gu(?=[ei])','Q'),('g(?=[ei])','Z'),('j','Z'),('c(?=[ei])','$'),('(?<=[aeiou])s(?=[aeiou])','z'),('ss','s'),('^ex(?=[aeiou])','ez'),('x','S'),('h',''),('c','k'),('Q','g'),('q','k'),('z$','s'),('y','i'),('m$','n'),('m(?=[^aeioupbM])','n'),('rr','r'),('M','n'),('(.)\\1',r'\1')]
XJ=_t("""C.le=中央|Gorizia=ゴリツィア|Нови=ノヴィ|tovorna=貨物|Ljubljana=リュブリャナ|Maribor=マリボル|Zagreb=ザグレブ|Rijeka=リエカ|Split=スプリト|Zadar=ザダル|Šibenik=シベニク|Osijek=オシエク|Pula=プーラ|Sarajevo=サラエヴォ|Mostar=モスタル|Podgorica=ポドゴリツァ|Beograd=ベオグラード|Novi=ノヴィ|Sad=サド|Niš=ニシュ|Skopje=スコピエ|Skoplje=スコピエ|Priština=プリシュティナ|Koper=コペル|Capodistria=|Trieste=トリエステ|Wien=ウィーン|Kolodvor=駅|kolodvor=駅|Glavni=中央|glavni=中央|Glavna=中央|postaja=駅|Postaja=駅|stanica=駅|Stanica=駅|Stajalište=停留所|stajalište=停留所|stajal=停留所|mesto=メスト|Grad=グラード|Državna=国|državna=国|granica=境|meja=境|(H)=|rasputnica=分岐|Rasputnica=分岐|cepišče=分岐|odcep=分岐|Aerodrom=空港|aerodrom=空港|Trg=広場|trg=広場|ulica=通り|cesta=通り|bolnica=病院|Bolnica=病院|Žičnica=ロープウェイ|spodnja=ふもと|zgornja=山上|sever=北|jug=南|vzhod=東|zahod=西|zapad=西|istok=東|centar=中心|Centar=中心|center=中心|na=ナ|pri=プリ|v=ヴ|i=イ|kod=コド|Bar=バール|luka=港|Luka=ルカ|teretni=貨物|ranžirna=操車場|Ranžirni=操車場|Kvaternikov=クヴァテルニク|Jelačića=イェラチッチ|bana=バン|Budapest=ブダペスト|Republike=共和国|Zemun=ゼムン|Kosovo=コソヴォ|Polje=ポリェ|Bohinj=ボーヒン|Bohinjska=ボーヒンスカ|Bled=ブレッド""")
_CY=dict(zip('абвгдђежзијклљмнњопрстћуфхцчџшѓѕќѐѝ','a b v g d đ e ž z i j k l lj m n nj o p r s t ć u f h c č dž š đ dz ć e i'.split()))
def cy2la(q): return ''.join((_CY[c.lower()].capitalize() if c.isupper() else _CY[c]) if c.lower() in _CY else c for c in q)
_SL=[('dž','Z'),('[čć]','C'),('đ','Z'),('dj(?=[aeiou])','Z'),('š','S'),('ž','Z'),('nj','N'),('w','v'),('x','ks'),('y','i'),('q','k'),*_AC,('SC','SC')]
def slk(w):
    w=w.lower();w=_k(w,_SL,'sl');return re.sub('ニュ$','ニ',w).replace('リイェ','リェ').replace('ルユ','リュ')
XQ=_t("""Tiranë=ティラナ|Tirana=ティラナ|Durrës=ドゥラス|Vlorë=ヴロラ|Shkodër=シュコドラ|Shkodra=シュコドラ|Elbasan=エルバサン|Fier=フィエル|Pogradec=ポグラデツ|Librazhd=リブラジュド|Lushnjë=ルシュニャ|Lushnje=ルシュニャ|Rrogozhinë=ロゴジナ|Vorë=ヴォラ|Milot=ミロト|Lezhë=レジャ|Ballsh=バルシュ|Prishtinë=プリシュティナ|Prishtina=プリシュティナ|Pejë=ペヤ|Peja=ペヤ|Prizren=プリズレン|Mitrovicë=ミトロヴィツァ|Fushë=フシェ|Kosovë=コソヴォ|Ferizaj=フェリザイ|Stacioni=駅|Stacion=駅|Trenit=|Hani=ハニ|Elezit=エレジト|Skopje=スコピエ|i=イ|e=エ|të=テ|Aeroporti=空港|Rinas=リナス""")
_SQ=[('ç|q','C'),('gj|xh','Z'),('sh','S'),('zh','Z'),('th','s'),('dh','z'),('x','z'),('nj','N'),('ll','l'),('rr','r'),('ë$',''),('ë','e'),('y','j_'),('j_','ju'),('w','v')]
XE=_t("""Αθήνα=アテネ|Αθήνας=アテネ|Αθηνών=アテネ|Πειραιάς=ピレウス|Πειραιά=ピレウス|Πειραιώς=ピレウス|Θεσσαλονίκη=テッサロニキ|Θεσσαλονίκης=テッサロニキ|Λάρισα=ラリサ|Λάρισας=ラリサ|Βόλος=ヴォロス|Βόλου=ヴォロス|Πάτρα=パトラ|Πάτρας=パトラ|Πατρών=パトラ|Κόρινθος=コリントス|Κορίνθου=コリントス|Καλαμάτα=カラマタ|Καλαμάτας=カラマタ|Τρίπολη=トリポリ|Τρίπολης=トリポリ|Άργος=アルゴス|Ναύπλιο=ナフプリオ|Ολυμπία=オリンピア|Ολυμπίας=オリンピア|Πύργος=ピルゴス|Πύργου=ピルゴス|Μυκήνες=ミケーネ|Αλεξανδρούπολη=アレクサンドルーポリ|Αλεξανδρούπολης=アレクサンドルーポリ|Λαμία=ラミア|Λιανοκλάδι=リアノクラディ|Καλαμπάκα=カランバカ|Κατάκολο=カタコロ|Σύνταγμα=シンタグマ|Ομόνοια=オモニア|Μοναστηράκι=モナスティラキ|Ακρόπολη=アクロポリ|Αεροδρόμιο=空港|Αεροδρόμιο.=空港|Αεροδρομίου=空港|Σταθμός=駅|Σ=駅|Σ.=駅|Σ.Σ=駅|Στάση=停留所|Στάση.=停留所|Πλατεία=広場|Πλ=広場|Λιμάνι=港|Λιμένας=港|Νοσοκομείο=病院|Πανεπιστήμιο=大学|Παλιός=旧|Παλαιός=旧|παλιός=旧|παλαιός=旧|Άγιος=アギオス|Αγίου=アギウ|Αγία=アギア|Αγίας=アギア|Άγιοι=アギイ|Αγίων=アギオン|Νέα=ネア|Νέο=ネオ|Νέος=ネオス|και=・|Οδοντωτός=オドンドトス（歯車鉄道）|Φλώρινα=フロリナ|Έδεσσα=エデッサ|Σέρρες=セレス|Δράμα=ドラマ|Ξάνθη=クサンティ|Κομοτηνή=コモティニ|Καβάλα=カヴァラ|Ειδομένη=イドメニ|Προμαχώνας=プロマホナス|Χαλκίδα=ハルキダ|Οινόη=イノイ|Θήβα=ティーヴァ|Λιβαδειά=リヴァディア|Κιάτο=キアト|Αίγιο=エギオ|Διακοπτό=ディアコフト|Καλάβρυτα=カラヴリタ|Ελευσίνα=エレフシナ|Μέγαρα=メガラ|Πλατύ=プラティ|Κατερίνη=カテリニ|Λιτόχωρο=リトホロ|Τέμπη=テンピ""")
def elk(w):
    w=w.lower().replace('ϊ','_ι').replace('ΐ','_ι').replace('ϋ','_ι');ac=lambda z:z.translate(str.maketrans('άέήίόύώ','αεηιουω'))
    w=ac(w)
    for a,b in(('αι','e'),('ει|οι|υι','i'),('ου','u'),('αυ(?=[θκξπστφχψ]|$)','af'),('αυ','av'),('ευ(?=[θκξπστφχψ]|$)','ef'),('ευ','ev'),('μπ','b' ),('ντ','d'),('γκ|γγ','g'),('γ(?=[ιηυei])','j'),('τσ','c'),('τζ','z'),('α','a'),('ε','e'),('[ιηυ]','i'),('[οω]','o'),('β','v'),('γ','g'),('δ','d'),('ζ','z'),('θ','t'),('κ','k'),('λ','l'),('μ','m'),('ν','n'),('ξ','ks'),('π','p'),('ρ','r'),('[σς]','s'),('τ','t'),('φ','f'),('χ','h'),('ψ','ps'),('_','')): w=re.sub(a,b,w)
    w=re.sub('(?<=[aeiou])b','nb',w);w=re.sub('(?<=[aeiou])d(?=XX)','nd',w);w=re.sub(r'([bcdfghjklmprstvz])\1',r'\1',w)
    return syl([(c,0,0) if c in COL else c for c in w if c in COL or c in ROW],'el')
TL+=['遊歩道','貨物','乗りかえ','積み込み場','分岐','スタジアム','市場','港','鉱山'];
RXL='[A-Za-zÀ-žḱǵ]'
def _pre(q,ws):
    """「Plaza de X」「Estación de X」のように前に来る言葉を後ろへ回す"""
    m=re.match(r"(?:%s)\.? (?:de |del |de la |de las |de los |d[aeo]s? |de l'|d'|di )?(.+)$"%ws,q)
    return m[1]+' '+q.split()[0].rstrip('.') if m and not re.fullmatch('[A-Z]{1,2}',m[1]) else q
def spanish(q,ll=(0,40)):
    m=re.match(r"(?i)(?:antigu[ao]|antic|antiga|vieja) (?:estaci[oó]n?|apeadero|baixador|parada)(?: de(?:l)? (?:tren|ferrocarril))?(?: de(?:l)?| d')?\s*(.*)$",q)
    if m: return (spanish(m[1],ll) or '')+'（旧駅）'
    m=re.fullmatch(r'(?i)(?:km\.?|kil[oó]metro) ?(\d+(?:[.,]\d+)?)',q.strip())
    if m: return m[1]+'km地点'
    x,y=ll;q=re.sub(r'^(Estación )?(?:E)?\d{1,2} ?[-–.:]? (?=(?!de |del )[A-ZÁÉÍÓÚÑ][a-záéíóúñ])','',q) if y<12 and x<-60 else q
    x,y=ll;q=q.replace('’',"'");p=[z.strip() for z in re.split(r'\s*/\s*|\s+[|]\s+',q) if z.strip()]
    if len(p)>1 and p[0]!='C': return '・'.join(dict.fromkeys(z for z in (spanish(w,ll) for w in p[:2]) if z)) or None
    q=re.sub(r'\(.*?\)','',q);q=re.sub(r"\b[LlDd]'(?=[A-ZÀ-Ža-zà-ž])",lambda m:'d_' if m[0][0] in 'Dd' else 'l_',q)
    q=_pre(q,"Universidad|Av|Plaza|Plaça|Praza|Avenida|Avinguda|Calle|Carrer|Paseo|Passeig|Estación|Estació|Apeadero|Parque|Parc|Hospital|Antigua [Ee]stación|Antiguo [Aa]peadero")
    ca=x>.15 and y>40.45 or x>1.1 and y<40.3 or -.9<x<.6 and 38.2<y<40.7 and re.search("ny|ç|l·l|Platja|Estació|^El |^Sant |[àèò]",q);ga=x<-6.8 and y>41.8
    def f(w):
        n=re.match('[dl]_',w) and w[0];w=re.sub('^[dl]_','',w)
        if w in('A','O') and x<-6.5 and y>41.8: return 'ア' if w=='A' else 'オ'
        if re.fullmatch('[A-Z]{1,2}',w): return w
        X=XS.get(w) or XS.get(w.capitalize())
        if X: r=X
        else: r=_k(w.lower(),_CA,'ca') if ca else _k(w.lower(),_EU,'eu') if -3.25<x<-1.6 and y>42.7 and (re.search('tz|tx|k|ts|^z|ai$|eta$',w.lower()) or not re.search('[cvñj]|ll|ción|á|é|í|ó|ú',w.lower())) else _k(w.lower(),_GL,'gl') if ga else esk(w)
        if n and r: r={'d':dict(ア='ダ',イ='ディ',ウ='ドゥ',エ='デ',オ='ド'),'l':dict(ア='ラ',イ='リ',ウ='ル',エ='レ',オ='ロ')}[n].get(r[0],r[0])+r[1:]
        return r and r.replace('グワ','グア').replace('クワ','クア')
    q=re.sub(r"\b(de|del|la|las|los|el|les|els|d_el|do|da|dos|das|es|o|a)\b",lambda m:m[0],q)
    return simple(q.replace('·','·'),{k:v for k,v in XS.items()},lambda w:f(w),'[A-Za-zÀ-ž·_]')
def portug(q):
    q=q.replace('’',"'");p=[z.strip() for z in re.split(r'\s*/\s*',q) if z.strip()]
    if len(p)>1: return '・'.join(dict.fromkeys(z for z in (portug(w) for w in p[:2]) if z)) or None
    q=re.sub(r'\(.*?\)','',q);q=re.sub(r"\b([dD])'(?=\w)",'',q)
    q=_pre(q,"Rua|Avenida|Av|Praça|Largo|Estação|Apeadeiro|Parque|Hospital|Estádio")
    return simple(q,XP2,lambda w:_k(w.lower(),_PT,'pt'),RXL)
def sloven(q):
    q=re.sub(r'^S\. Marof','Savski Marof',q).replace('C.le','').replace('Жељезничка пруга','').replace('Железничка пруга','')
    if re.search('[Ѐ-ӿ]',q): q=cy2la(q)
    p=[z.strip() for z in re.split(r'\s*/\s*',q) if z.strip()];q=p[0] if p else q
    q=re.sub(r'\(.*?\)','',q);q=re.sub(r'(?i)\b(glavni kolodvor|glavni kol\.|gl\. kol\.|gl\.kol\.|glavna)\b','Glavni kolodvor' ,q);q=re.sub(r'Glavni kolodvor','中央駅',q)
    return simple(q,{**XJ,'中央駅':'中央駅'},slk,RXL)
def albanian(q): return simple(re.sub(r'\(.*?\)','',re.split(r'\s*/\s*',q)[0]),XQ,lambda w:_k(w.lower(),_SQ,'sq'),RXL)
def greek(q):
    q=re.split(r'\s+/\s+',q)[0];q=re.sub(r'\(.*?\)','',q)
    if not re.search('[Ͱ-Ͽἀ-῾]',q): return albanian(q)
    return simple(q,XE,elk,'[Ͱ-Ͽἀ-῾]')
def balkan(q,ll=(20,42)):
    """コソボ：アルバニア語とセルビア語の名前がまざっている"""
    return sloven(q) if re.search('[Ѐ-ӿčćšžđ]',q) else albanian(q)

# ---- ハンガリー・スロバキア・ルーマニア・ブルガリア ----
XM=_t("""Budapest=ブダペスト|Debrecen=デブレツェン|Szeged=セゲド|Pécs=ペーチ|Győr=ジェール|Miskolc=ミシュコルツ|Sopron=ショプロン|Eger=エゲル|Kecskemét=ケチケメート|Székesfehérvár=セーケシュフェヘールヴァール|Szombathely=ソンバトヘイ|Nyíregyháza=ニーレジハーザ|Keleti=東|Nyugati=西|Déli=南|Kelenföld=ケレンフェルド|pályaudvar=駅|pu=駅|Pályaudvar=駅|állomás=駅|vasútállomás=駅|vá=駅|megálló=停留所|mh=停留所|megállóhely=停留所|megállóhelye=停留所|alsó=下|felső=上|Alsó=下|Felső=上|külső=外|belső=内|város=市内|utca=通り|út=通り|útja=通り|u=通り|tér=広場|tere=広場|körút=環状通り|köz=小路|híd=橋|kórház=病院|Kórház=病院|egyetem=大学|Egyetem=大学|iskola=学校|temető=墓地|Temető=墓地|repülőtér=空港|Repülőtér=空港|kikötő=港|strand=海水浴場|Balaton=バラトン|Duna=ドゥナ|Tisza=ティサ|Lajos=ラヨシュ|Kossuth=コシュート|Széchenyi=セーチェーニ|Deák=デアーク|Ferenc=フェレンツ|Széll=セール|Kálmán=カールマーン|Vörösmarty=ヴェレシュマルティ|országhatár=国境|oh=国境|rendező=操車場|Rendező=操車場|Terminál=ターミナル|Gyártelep=工場|elágazás=分岐|kocsiszín=車庫|szent=セント|Wien=ウィーン|és=|M=M|H=H|HÉV=郊外電車|P+R=P+R""")
_HU=[('dzs','J_'),('dz','z_'),('sz','$'),('zs','Z_'),('cs','C_'),('gy','Y_'),('ty','T_'),('ny','N_'),('ly','j'),('s','S_'),('cz','c_'),('ch','C_'),('th$','t'),('w','v'),('x','k$'),('q','k'),('ö|ő','e'),('ü|ű','i'),('y$','i'),('y','i')]
def huk(w):
    w=w.lower();long={'á':'a','é':'e','í':'i','ó':'o','ú':'u','ő':'E','ű':'U'}
    for a,b in (('dzs','①'),('sz','②'),('zs','③'),('cs','④'),('ggy','⑤⑤'),('gy','⑤'),('tty','⑥⑥'),('ty','⑥'),('nny','⑦⑦'),('ny','⑦'),('ly','j'),('s','⑧'),('cz','c'),('ch','④'),('th$','t'),('w','v'),('x','k②'),('y$','i'),('y','i'),('q','k'),('ä','e')): w=re.sub(a,b,w)
    M={'①':['Z'],'②':['s'],'③':['Z'],'④':['C'],'⑤':['Z'],'⑥':['C'],'⑦':['N'],'⑧':['S']};L=[]
    for c in w:
        if c in M: L+=M[c]
        elif c in 'aeiou': L.append((c,0,0))
        elif c in 'öő': L.append(('e',int(c=='ő'),0))
        elif c in 'üű': L.append(('y',int(c=='ű'),0))
        elif c in 'áéíóú': L.append((dict(zip('áéíóú','aeiou'))[c],1,0))
        elif c in ROW: L.append(c)
    return re.sub('ニュ$|ニュ(?=[カ-ヂツ-ドハ-ポマ-モラ-ロワ])','ニ',syl(L,'hu'))
def hungarian(q):
    q=re.sub(r'\(.*?\)|\[H\]','',q);q=re.sub(r'(?i)\b(pályaudvar|pu\.|vasútállomás)','pályaudvar',q)
    q=re.sub(r'^Budapest[- ](Keleti|Nyugati|Déli) pályaudvar|^(Keleti|Nyugati|Déli) pályaudvar',lambda m:'Budapest'+{'Keleti':'東','Nyugati':'西','Déli':'南'}[m[1] or m[2]]+'駅',q)
    if q.startswith('Budapest') and q[8:9] in '東西南' and len(q)>8: return 'ブダペスト'+q[8:].strip()
    q=q.replace('–','-');o=[];W=[w for w in re.split(r'[\s\-/,;:]+',q) if w]
    for w in W:
        t='';b=w.strip('.')
        if b in XM: o.append(XM[b]);continue
        if re.fullmatch(r'[\dA-Z+]+|[IVX]+',b): o.append(b);continue
        for a,k in (('felső','上'),('alsó','下'),('külső','外')):
            if b.endswith(a) and len(b)>len(a)+2: t='・'+k;b=b[:-len(a)]
        o.append((XM.get(b) or huk(b))+t if re.search('[A-Za-zÀ-ž]',b) else b)
    TT='駅 停留所 通り 広場 環状通り 小路 橋 病院 大学 学校 墓地 空港 港 車庫 分岐 操車場 海水浴場'.split();s=''
    for x in o:
        if x: s+=('' if not s or x in TT else '・')+x
    return s or None
XK_=_t("""Bratislava=ブラチスラヴァ|Košice=コシツェ|Žilina=ジリナ|Zvolen=ズヴォレン|Prešov=プレショウ|Poprad=ポプラト|Nitra=ニトラ|Trnava=トルナヴァ|Trenčín=トレンチーン|Banská=バンスカー|Bystrica=ビストリツァ|Štiavnica=シュチアウニツァ|Tatry=タトリ|Vysoké=ヴィソケー|Starý=スタリー|Smokovec=スモコヴェツ|Štrbské=シュトルプスケー|Pleso=プレソ|Slovakia=スロバキア|obec=村|mesto=市内|predmestie=郊外|zastávka=停留所|stanica=駅|hlavná=中央|hlavné=中央|hl=中央|nám=広場|Námestie=広場|námestie=広場|most=橋|Železničná=ジェレズニチナー|nemocnica=病院|Nemocnica=病院|Letisko=空港|letisko=空港|cintorín=墓地|Cintorín=墓地|štátna=国|št=国|hranica=境|hr=境|odbočka=分岐|výhybňa=信号場|západ=西|východ=東|sever=北|juh=南|nad=ナト|pod=ポト|pri=プリ|na=ナ|v=フ|Čierna=チエルナ|Tisou=チソウ|Petržalka=ペトルジャルカ|kúpele=温泉|Kúpele=温泉|Wien=ウィーン|Váhom=ヴァーホム|Hronom=フロノム|jaskyňa=鍾乳洞""")
def slovakk(w):
    w=w.lower().replace('ľ','l').replace('ĺ','l').replace('ŕ','r').replace('ô','uo').replace('ä','e').replace('dz(?!i)','z')
    w=re.sub('ia','ja',w);w=re.sub('ie','je',w);w=re.sub('iu','ju',w)
    w=re.sub('de','dě',w);w=re.sub('te','tě',w);w=re.sub('ne','ně',w) if 0 else w
    return czk(w.replace('ě','e') if 1 else w)
def slovak(q):
    q=re.sub(r'\bhl\.? ?st\.?|hlavná stanica|Hlavná stanica','中央駅',q);q=re.sub(r'\(.*?\)','',q)
    m=re.match(r'(?:Námestie|Nám\.) (.+)$',q);q=m[1]+' námestie' if m else q
    return simple(q,{**XK_,'中央駅':'中央駅'},slovakk,'[A-Za-zÁ-ž]')
XR=_t("""București=ブカレスト|Bucuresti=ブカレスト|Cluj=クルージュ|Napoca=ナポカ|Timișoara=ティミショアラ|Iași=ヤシ|Constanța=コンスタンツァ|Craiova=クラヨーヴァ|Brașov=ブラショフ|Galați=ガラツィ|Ploiești=プロイェシュティ|Oradea=オラデア|Brăila=ブライラ|Arad=アラド|Sibiu=シビウ|Suceava=スチャヴァ|Sighișoara=シギショアラ|Sinaia=シナイア|Predeal=プレデアル|Mangalia=マンガリア|Gara=駅|Gară=駅|gara=駅|Gări=駅|Halta=停留所|Hm=停留所|Haltă=停留所|halta=停留所|h=停留所|hc=停留所|hm=停留所|de=デ|la=ラ|Nord=北|Sud=南|Est=東|Vest=西|Piața=広場|Piaţa=広場|Strada=通り|Str=通り|Bulevardul=大通り|Bd=大通り|Bd.=大通り|Calea=大通り|Șoseaua=街道|Spitalul=病院|Spital=病院|Universitatea=大学|Universitate=大学|Aeroport=空港|Aeroportul=空港|Port=港|Parc=公園|Parcul=公園|Stadion=スタジアム|Depou=車庫|Depoul=車庫|Cimitir=墓地|Triaj=操車場|Călători=旅客|Mărfuri=貨物|Oraș=市内|oraș=市内|Pod=橋|Podul=橋|Mare=マーレ|Mic=ミク|Mică=ミカ|Ramificație=分岐|Ramificația=分岐|Mureș=ムレシュ|Mocănița=モカニツァ|Budapest=ブダペスト|Nyírábrány=ニーラーブラーニ|Port=港|și=|Eroii=エロイイ""")
_RO=[('ş','ș'),('ţ','ț'),('â|î','Y_'),('ă','a'),('ce(?=a)','C_'),('ci(?=[aou])','C_'),('c(?=[ei])','C_'),('ge(?=a)','J_'),('gi(?=[aou])','J_'),('g(?=[ei])','J_'),('ch(?=[ei])','k'),('gh(?=[ei])','g'),('ș','S_'),('ț','c_'),('x','ks'),('j','J_'),('w','v'),('y','i'),('q','k')]
def rok(w):
    w=w.lower();R=[('ş','ș'),('ţ','ț'),*_AC[:0],('ce(?=a)','①'),('ci(?=[aou])','①'),('c(?=[ei])','①'),('ge(?=a)','②'),('gi(?=[aou])','②'),('g(?=[ei])','②'),('ch(?=[ei])','k'),('gh(?=[ei])','G'),('ș','③'),('ț','④'),('x','ks'),('j','②'),('w','v'),('y','i'),('q','k'),('â|î','u'),('ă','a'),('c','k'),('é','e'),('á','a'),('ö','e'),('ü','u')]
    for a,b in R: w=re.sub(a,b,w)
    w=re.sub(r'([^aeiou])\1',r'\1',w)
    w=w.replace('①','C').replace('②','Z').replace('③','S').replace('④','c').replace('G','g')
    w=re.sub('(?<=[SC])t?i$',lambda m:m[0],w)
    return syl([(c,0,0) if c in COL else c for c in w if c in COL or c in ROW],'ro')
def romanian(q):
    q=re.sub(r'\(.*?\)','',q).replace('ş','ș').replace('ţ','ț').replace('Ş','Ș').replace('Ţ','Ț');q=re.sub(r'(?i)\b(h\.?m\.?|h\.?c\.?|hmv|halta de mișcare|haltă|halta)\.?\s*$','',q)
    q=re.sub(r'(?i)^gara de nord$','北駅 ',q)
    if q.strip()=='北駅': return '北駅'
    q=_pre(q,"Piața|Strada|Str|Bulevardul|Bd|Calea|Șoseaua|Spitalul|Parcul|Gara|Gară|Halta|Podul")
    return simple(q,XR,rok,'[A-Za-zÀ-ž]')
XBG=_t("""София=ソフィア|Пловдив=プロヴディフ|Варна=ヴァルナ|Бургас=ブルガス|Русе=ルセ|Плевен=プレヴェン|Видин=ヴィディン|Драгоман=ドラゴマン|Свиленград=スヴィレングラード|Централна=中央|централна=中央|гара=駅|Гара=駅|спирка=停留所|Спирка=停留所|север=北|Север=北|юг=南|Юг=南|изток=東|Изток=東|запад=西|Запад=西|разпределителна=操車場|Разпределителна=操車場|разделен=分岐|пост=|РП=信号場|бул=大通り|булевард=大通り|ул=通り|улица=通り|пл=広場|площад=広場|ж.к=団地|автогара=バスターミナル|Автогара=バスターミナル|Автостанция=バスターミナル|ж.к.=団地|жк=団地|Депо=車庫|депо=車庫|Летище=空港|болница=病院|Болница=病院|МБАЛ=病院|Университет=大学|Стадион=スタジアム|стадион=スタジアム|мост=橋|Мост=橋|парк=公園|Парк=公園|и=・|на=ナ|кв=|кв.=|бани=温泉|Св=聖|Св.=聖|Константинопол=コンスタンティノープル""")
_BG=dict(zip('абвгдежзийклмнопрстуфхцчшщъьюя','a b v g d e Z z i j k l m n o p r s t u f h c C S St a _ ju ja'.split()))
def bgk(w):
    w=w.lower();w=re.sub('ия$','ия',w);z=''.join(_BG.get(c,'') for c in w);z=re.sub('_o','jo',z).replace('_','');z=re.sub('v(?=[ptksSCcfh])','f',z);z=re.sub('v$','f',z);z=re.sub('(?<=[aeiou])ja','ja',z)
    return syl([(c,0,0) if c in COL else c for c in z if c in COL or c in ROW],'bg')
def bulgarian(q):
    q=re.sub(r'\(.*?\)|"|„|“','',re.split(r'\s+/\s+',q)[0]);q=re.sub(r'^(?:гара|Гара|спирка|Спирка|сп\.|РП|рп\.)\s+(?=\S)','',q)
    m=re.match(r'(Централна|Товарна) (?:жп |ЖП |ж\.п\. )?гара ?(.*)$',q)
    if m: return (bulgarian(m[2]) if m[2] else 'ソフィア')+('中央駅' if m[1][0]=='Ц' else '貨物駅')
    q=q.replace('автогара','автогара ')
    if not re.search('[а-яА-Я]',q): return sloven(q)
    m=re.match(r'(?:бул\.|ул\.|пл\.|ж\.к\.|жк|булевард|улица|площад|МБАЛ|Стадион)\s*(.+)$',q);q=m[1]+' '+re.match(r'\S+?(?=\s|$|(?<=\.))',q)[0].rstrip('.') if m else q
    return simple(q,XBG,bgk,'[а-яА-Я]')
TL+=['環状通り','海水浴場','街道','大通り'];

# ---- アフリカ・中東など（英語・フランス語・ポルトガル語・アラビア語のつづりが混ざる所） ----
XF=_t("""Souk=スーク|Saida=サイダ|Saïda=サイダ|Dubreucq=デュブルク|Kef=ケフ|Ksar=クサール|Kebir=ケビール|Nador=ナドール|Taza=タザ|Hai=地区|Haï=地区|Hay=地区|Cité=シテ|Ras=ラース|Oum=ウム|Boumerdès=ブーメルデス|Boumediene=ブーメディエン|Boumédiène=ブーメディエン|Houari=ウアリ|Tizi=ティジ|Ouzou=ウズ|Touggourt=トゥグルト|Didouche=ディドゥシュ|DIDOUCHE=ディドゥシュ|Mourad=ムラド|MOURAD=ムラド|BEN=ベン|LAID=ライド|LARBI=ラルビ|KRIM=クリム|MED=モハメド|SAID=サイド|SAAL=サール|LES=|Les=|les=|Campus=キャンパス|Carrières=採石場|Cascade=滝|Ceinture=環状線|Centrales=発電所|Civile=市民|Cliniques=病院|Clubs=クラブ|Colonel=大佐|Docteur=博士|Droit=法学部|Eiffel=エッフェル|Fatima=ファーティマ|Financière=金融|Forces=軍|Frères=兄弟|frères=兄弟|Garage=車庫|Glacière=グラシエール|Hauts=オー|Plateaux=プラトー|Horloges=時計|Trois=3|Hôpitaux=病院|Institut=研究所|Libération=解放|Littoral=海岸|Maintenance=整備場|Marchandise=貨物|Maternité=産院|Médecine=医学部|Méditerranée=地中海|Nationale=国立|Opéra=オペラ|Panoramique=パノラミック|Physique=物理|Pépinière=苗園|Protection=防災|Résistance=レジスタンス|Routière=バスターミナル|routière=バスターミナル|Gare Routière=バスターミナル|Russie=ロシア|Salamandre=サラマンドル|Soleil=太陽|Sportive=スポーツ|Sports=スポーツ|Sûreté=警察|Technopark=テクノパーク|Tennis=テニス|Tombeau=墓|Train=列車|Tramway=路面電車|Transport=交通|Universitaire=大学|universitaire=大学|Victoire=勝利|Vitesse=速度|Voie=線路|voie=線路|Volontaire=ヴォロンテール|Zenith=ゼニット|cargaison=貨物|cimenterie=セメント工場|construction=工事中|industrielle=工業|juillet=7月|mai=5月|l'Oasis=オアシス|L'Hermitage=エルミタージュ|L'environnement=環境|l'Air=空軍|d'Alger=アルジェ|pharmacie=薬局|port=港|retour=帰り|viaduc=高架橋|vue=ヴュ|ferree=鉄道|ferrée=鉄道|ferroviaire=鉄道|fer=フェール|ligne=線|France=フランス|French=フレンチ|Milan=ミラノ|Projet=計画|Retour=帰り|Médina=メディナ|Medina=メディナ|Tangier=タンジェ|Tanger=タンジェ|International=国際|international=国際|Maraîchers=野菜農園|Construction=工事|Junkville=ジャンクヴィル|Limete=リメテ|Pointe=ポワント|Noire=ノワール|Louise=ルイーズ|Colobane=コロバン|Rufisque=リュフィスク|Ateliers=アトリエ|Atelier=アトリエ|Chemin=シュマン|Chemins=シュマン|Fer=フェール|Ancien=旧|Ancienne=旧|Anciens=旧|Cité=シテ|Université=大学|Bibliothèque=図書館|Abattoirs=食肉処理場|Administrative=行政|Algeria=アルジェリア|Armée=軍|Aérogare=空港ターミナル|Aeroport=空港|Bataille=バタイユ|Beauséjour=ボーセジュール|Belle=ベル|Bifurcation=分岐点|Cimenterie=セメント工場|Construction=工事|Lac=湖|Mall=モール|Croisement=交差|Côte=海岸|Triage=操車場|Voyageurs=旅客|Marchandises=貨物|Ville=ヴィル|Vieux=旧|Vieille=旧|Nouveau=新|Nouvelle=新|Nouveaux=新|Rouge=ルージュ|Blanc=ブラン|Blanche=ブランシュ|Noir=ノワール|Vert=ヴェール|Bleu=ブルー|Saint=サン|Sainte=サント|Place=広場|Palais=宮殿|Justice=司法|Jardin=庭園|Jardins=庭園|Parc=公園|Quartier=地区|Faculté=学部|Facultés=学部|Lycée=高校|École=学校|Ecole=学校|Grande=グランド|Grand=グラン|Petit=プティ|Petite=プティット|Rue=通り|Boulevard=大通り|Bd=大通り|Ligne=線|Zone=地区|Industrielle=工業|Résidence=住宅|Résidences=住宅|Cimetière=墓地|Église=教会|Mosquée=モスク|Musée=博物館|Théâtre=劇場|Poste=郵便局|Plage=浜|Mer=海|Rivière=川|Fleuve=川|Colline=丘|Forêt=森|Carrière=採石場|Usine=工場|Dépôt=車庫|Entrée=入口|Sortie=出口|Polyclinique=総合病院|Clinique=病院|Préfecture=県庁|Wilaya=県庁|Hôtel=ホテル|Tour=塔|Tours=塔|Phare=灯台|Indépendance=独立|République=共和国|Liberté=自由|Nations=国連|Unies=|Martyrs=殉難者|Mohamed=モハメド|Mohammed=モハメド|Ahmed=アハメド|Abdelkader=アブデルカーデル|Abdelaziz=アブデルアジズ|Bou=ブー|bou=ブー|Aïn=アイン|Aîn=アイン|AIN=アイン|Ain=アイン|Oued=ウェド|OUED=ウェド|Hassi=ハシ|Belkacem=ベルカセム|Ali=アリ|Hassan=ハッサン|Hussein=フセイン|Casa=カサ|Sud=南|Nord=北|Mall=モール|Internationale=国際|International=国際|Railway=鉄道|du=デュ|aux=オ|sur=シュル|sous=スー|Extension=延伸|Provisoire=仮|Technologie=技術|Technologies=技術|Affaires=ビジネス|Center=センター|City=シティ|Louis=ルイ|Jean=ジャン|Beau=ボー|Bassin=バッサン|Rose=ローズ|Port=港|Hill=ヒル|Curepipe=キュールピップ|Vacoas=ヴァコア|Phoenix=フェニックス|Quatre=カトル|Bornes=ボルヌ|Barkly=バークリー|Coromandel=コロマンデル|Ebène=エベーヌ|Réduit=レデュイ|Cybercity=サイバーシティ|Trianon=トリアノン|Floreal=フロレアル|Floréal=フロレアル|Pailles=パイユ|Richelieu=リシュリュー|Franceville=フランスヴィル|Libreville=リーブルヴィル|Guinéen=ギニア|Orangers=オレンジ|Oranger=オレンジ|Oliviers=オリーブ|Pins=松|Palmiers=やし|Fontaine=噴水|Hippodrome=競馬場|Sportif=スポーツ|Complexe=センター|Stade=スタジアム|Piscine=プール|Foire=見本市|Exposition=展示|Commissariat=警察署|Mairie=市役所|Tribunal=裁判所|Fusillés=銃殺された人たち|Moulin=水車|Usines=工場|Ruisseau=リュイソー|Bananiers=バナニエ|Caroubier=カルビエ|Mimouni=ミムーニ|Cinq=5|Trois=3|Deux=2|Mai=5月|Juillet=7月|Novembre=11月|Mars=3月|Juin=6月|Janvier=1月|Décembre=12月|Août=8月|Septembre=9月|Octobre=10月|Avril=4月|Février=2月""")
XA=_t("""The=ザ|the=ザ|Mahattat=|Mhattet=|Mohamed=モハメド|Zayed=ザーイド|Abdulaziz=アブドゥルアズィーズ|Abdul=アブドゥル|International=国際|Afula=アフラ|Old=旧|Shohadaye=ショハダーイェ|Shahid=シャヒード|Shahrak=シャフラク|Emam=エマーム|Imam=エマーム|Meydan=メイダーン|Tehran=テヘラン|Mashhad=マシュハド|Karaj=キャラジ|Tabriz=タブリーズ|Isfahan=エスファハーン|Esfahan=エスファハーン|Shiraz=シーラーズ|Qom=ゴム|Yazd=ヤズド|Kerman=ケルマーン|Ahvaz=アフヴァーズ|Bandar=バンダレ|Hyderabad=ハイデラバード|Lahore=ラホール|Karachi=カラチ|Rawalpindi=ラワルピンディ|Peshawar=ペシャワール|Multan=ムルタン|Faisalabad=ファイサラバード|Quetta=クエッタ|Riyadh=リヤド|Jeddah=ジッダ|Makkah=メッカ|Mecca=メッカ|Madinah=メディナ|Medina=メディナ|Dammam=ダンマーム|King=キング|Prince=プリンス|Princess=プリンセス|Abdullah=アブドゥッラー|Mohammed=ムハンマド|Muhammad=ムハンマド|Mohammad=モハンマド|Ali=アリー|Dubai=ドバイ|Doha=ドーハ|Lusail=ルサイル|Baghdad=バグダード|Basra=バスラ|Mosul=モースル|Kirkuk=キルクーク|Aleppo=アレッポ|Damascus=ダマスカス|Homs=ホムス|Hama=ハマー|Beirut=ベイルート|Amman=アンマン|Aqaba=アカバ|Jerusalem=エルサレム|Haifa=ハイファ|Aviv=アビブ|Tel=テル|Ben=ベン|Gurion=グリオン|Beersheba=ベエルシェバ|Beer=ベエル|Sheva=シェバ|Ashdod=アシュドッド|Ashkelon=アシュケロン|Akko=アッコ|HaShalom=ハシャローム|HaHagana=ハハガナ|Kiryat=キリヤット|Qiryat=キリヤット|Emirates=エミレーツ|Energy=エナジー|Gate=ゲート|Mall=モール|Hajj=ハッジ|Mina=ミナー|Arafat=アラファト|Muzdalifah=ムズダリファ|Van=ファン|Alpha=アルファ|Botha=ボータ|Bothas=ボータズ|Sky=スカイ|Fairy=フェアリー|Oasis=オアシス|Pinetown=パインタウン|Marseilles=マルセイユ|Roux=ルー|Rouxville=ルーヴィル|Marais=マレ|Piet=ピート|Pieter=ピーター|Petrus=ペトルス|Britten=ブリテン|Highlands=ハイランズ|Greenlands=グリーンランズ|Redlands=レッドランズ|Headlands=ヘッドランズ|Grasslands=グラスランズ|Pinelands=パインランズ|Foxhill=フォックスヒル|Oakhill=オークヒル|Fernhill=ファーンヒル|Kingshill=キングスヒル|Muthill=ムットヒル|Carthill=カートヒル|Blackhill=ブラックヒル|Hillcrest=ヒルクレスト|Thornhill=ソーンヒル|Thornville=ソーンヴィル|Thornwood=ソーンウッド|Thorngrove=ソーングローブ|Hermitage=ハーミテージ|Hercules=ハーキュリーズ|Horseshoe=ホースシュー|Robertson=ロバートソン|Cottondale=コットンデール|Connaught=コノート|Umhlanga=ウムシュランガ|Bethlehem=ベスレヘム|Rust=ルスト|Die=ディー|Diep=ディープ|Koster=コスター|Klerk=クラーク|Rubbervale=ラバーヴェール|Fourteen=フォーティーン|Glencoe=グレンコー|Ladysmith=レディスミス|Harrismith=ハリスミス|Emmaus=エマウス|Kliptown=クリップタウン|Geduld=ヘドゥルト|Drummond=ドラモンド|Express=急行|Museum=博物館|Mossel=モッセル|Durban=ダーバン|Paarl=パール|Beaufort=ボーフォート|Said=サイド|Saïd=サイド|Klerksdorp=クラークスドープ|Kairouan=ケルアン|Germiston=ジャーミストン|Simons=サイモンズ|Pointe=ポワント|Noire=ノワール|Taourirt=タウリルト|Vereeniging=フェリーニヒング|Springs=スプリングス|Bellville=ベルヴィル|Queenstown=クイーンズタウン|Suef=スエフ|Souef=スエフ|Kolwezi=コルウェジ|Mwanza=ムワンザ|Matruh=マトルーフ|Obeid=オベイド|Thiès=ティエス|Bejaïa=ベジャイア|Béjaïa=ベジャイア|Ngaoundéré=ンガウンデレ|Hluhluwe=シュルシュルウェ|Station=駅|station=駅|Gare=駅|gare=駅|Railway=鉄道|Junction=ジャンクション|Jct=ジャンクション|Terminus=ターミナル|Terminal=ターミナル|Halt=停留所|Halte=停留所|Airport=空港|Aéroport=空港|Port=港|Harbour=港|University=大学|Université=大学|Hospital=病院|Hôpital=病院|Stadium=スタジアム|Stade=スタジアム|Road=通り|Rd=通り|Street=通り|Avenue=大通り|Square=広場|Place=広場|Marché=市場|Market=市場|Central=中央|Centrale=中央|Centre=中心|North=北|Nord=北|South=南|Sud=南|East=東|Est=東|West=西|Ouest=西|New=ニュー|Old=旧|Siding=側線|Yard=操車場|Mine=鉱山|Mines=鉱山|Bridge=橋|Pont=橋|Lake=湖|de=ド|du=デュ|des=デ|la=ラ|le=ル|Le=ル|La=ラ|et=・|and=・|of=オブ|Al=アル|El=エル|al=アル|el=エル|Ain=アイン|Sidi=シディ|Beni=ベニ|Bir=ビル|Abu=アブー|Abou=アブー|Bab=バブ|Kafr=カフル|Tel=テル|Tell=テル|Ville=市内|City=シティ|Town=タウン|Hill=ヒル|Park=パーク|Bay=ベイ|River=リバー|Saint=サン|St=セント|km=km|Km=km|PK=PK|Cairo=カイロ|Alexandria=アレクサンドリア|Giza=ギザ|Aswan=アスワン|Luxor=ルクソール|Suez=スエズ|Ismailia=イスマイリア|Mansoura=マンスーラ|Tanta=タンタ|Damanhur=ダマンフール|Asyut=アシュート|Sohag=ソハーグ|Qena=ケナ|Minya=ミニヤ|Khartoum=ハルツーム|Atbara=アトバラ|Halfa=ハルファ|Tunis=チュニス|Tunisie=チュニス|Sfax=スファックス|Sousse=スース|Gabès=ガベス|Gabes=ガベス|Alger=アルジェ|Algiers=アルジェ|Oran=オラン|Constantine=コンスタンティーヌ|Annaba=アンナバ|Casablanca=カサブランカ|Casa=カサ|Rabat=ラバト|Tanger=タンジェ|Fès=フェズ|Meknès=メクネス|Marrakech=マラケシュ|Kénitra=ケニトラ|Oujda=ウジダ|Agadir=アガディール|Nairobi=ナイロビ|Mombasa=モンバサ|Kampala=カンパラ|Kisumu=キスム|Nakuru=ナクル|Dar=ダル|es=エス|Salaam=サラーム|Dodoma=ドドマ|Arusha=アルーシャ|Moshi=モシ|Lagos=ラゴス|Ibadan=イバダン|Abuja=アブジャ|Kano=カノ|Kaduna=カドゥナ|Accra=アクラ|Kumasi=クマシ|Takoradi=タコラディ|Abidjan=アビジャン|Bouaké=ブアケ|Ouagadougou=ワガドゥグー|Dakar=ダカール|Bamako=バマコ|Conakry=コナクリ|Douala=ドゥアラ|Yaoundé=ヤウンデ|Libreville=リーブルヴィル|Brazzaville=ブラザヴィル|Kinshasa=キンシャサ|Matadi=マタディ|Lubumbashi=ルブンバシ|Luanda=ルアンダ|Lobito=ロビト|Benguela=ベンゲラ|Huambo=ウアンボ|Lusaka=ルサカ|Livingstone=リビングストン|Kitwe=キトウェ|Ndola=ンドラ|Harare=ハラレ|Bulawayo=ブラワヨ|Hwange=ワンゲ|Victoria=ヴィクトリア|Falls=フォールズ|Beira=ベイラ|Maputo=マプト|Nampula=ナンプラ|Nacala=ナカラ|Blantyre=ブランタイヤ|Lilongwe=リロングウェ|Gaborone=ハボローネ|Francistown=フランシスタウン|Windhoek=ウィントフック|Walvis=ウォルビス|Swakopmund=スワコプムント|Lüderitz=リューデリッツ|Lüderitzbucht=リューデリッツブーフト|Tsumeb=ツメブ|Johannesburg=ヨハネスブルク|Pretoria=プレトリア|Cape=ケープ|Durban=ダーバン|Bloemfontein=ブルームフォンテーン|Kimberley=キンバリー|Mafikeng=マフィケン|Mahikeng=マヒケン|Soweto=ソウェト|Stellenbosch=ステレンボッシュ|Worcester=ウスター|Pietermaritzburg=ピーターマリッツバーグ|Ladysmith=レディスミス|Newcastle=ニューカッスル|Elizabeth=エリザベス|Gqeberha=ケベハ|London=ロンドン|Richards=リチャーズ|Polokwane=ポロクワネ|Mbombela=ンボンベラ|Sandton=サントン|Rosebank=ローズバンク|Hatfield=ハットフィールド|Midrand=ミッドランド|Centurion=センチュリオン|Kruger=クルーガー|Krugersdorp=クルーガーズドープ|Umlazi=ウムラジ|KwaMashu=クワマシュ|Khayelitsha=カエリチャ|Antananarivo=アンタナナリボ|Toamasina=トアマシナ|Fianarantsoa=フィアナランツォア|Manakara=マナカラ|Addis=アディス|Ababa=アベバ|Djibouti=ジブチ|Dire=ディレ|Dawa=ダワ|Asmara=アスマラ|Massawa=マッサワ|Mekele=メケレ|Nouadhibou=ヌアディブー|Zouérat=ズエラット|Freetown=フリータウン|Monrovia=モンロビア|Lomé=ロメ|Cotonou=コトヌー|Porto=ポルト|Novo=ノヴォ|Tripoli=トリポリ|Benghazi=ベンガジ""")
_AC2=str.maketrans('áàâäãåéèêëíìîïóòôöõúùûüçñýÿšžčģāēīōūḥṭḍṣẓ',  'aaaaaaeeeeiiiiooooouuuucnyyszcgaeiouhtdsz')
def _gen(w,m):
    fa=m=='fa'
    if m=='sm': m='ar'
    if len(w)==1 and w.isupper(): return w
    if w.isupper() and 1<len(w)<5: return w      # 略号はそのまま
    w=w.lower().replace('aï','aj').replace('oï','oj');w=re.sub('é(?=e?s?$)','E',w.replace('ñ','N').replace('ç','$')).translate(_AC2)
    w=re.sub("[’'ʿʾ`]",'',w)
    if m in('fr','ar'):
        R=[('aj(?=[aeiou])','aj'),('aj','a%'),('oj','o%'),('eur(?![aeiou])','ur'),('oua','wa'),('oue(?!$)','we'),('oui','wi'),('ou','u'),('eau$|eau','o'),('au','o'),('ai(?=[^aeiou]|$)','e'),('tch','C'),('sch|ch|sh','S'),('dj','Z'),('gn','N'),('qu','k'),('gu(?=[ei])','G'),('g(?=[eiy])','Z'),('c(?=[eiy])','$'),('ph','f'),('kh','h'),('gh','G'),('th','t'),('dh','z')]
        if m=='fr': R+=[('(?<=[^aeiou])e$','_'),('(?<=[bcdfgjklmnpqrtvzS])s$',''),('(?<=[aeiou])s$','s')]
    else:
        R=[('hl','Sl'),('sch','sk'),('tsh|tch|ch','C'),('sh','S'),('oo','U'),('ee','I'),('ou','u'),('ph','p' if m=='za' else 'f'),('kh','h' if fa else 'k'),('zh','Z' if fa else 'z'),('gh','G'),('th','t'),('dh','d'),('bh','b'),('ck','k'),('c(?=[eiy])','$'),('qu','kw'),('gc|nq|[cq]','k'),('tj','C')]
    for a,b in R: w=re.sub(a,b,w)
    w=w.replace('E','e').replace('c','k');w=re.sub('^([mkbtl])w(?=[aeio])',r'\1uw',w)
    for a,b in (('ng(?=[aeiou])','ng'),('ny(?=[aeiou])','N'),('ts','c'),('dz','z'),('(?<=[aeiou])h$',''),('ah$','a'),('j','Z'),('y(?=[aeiou])','j'),('y','i'),('x','ks'),('q','k'),('G','g'),('[$]','s'),('%','i'),('_','')): w=re.sub(a,b,w)
    L=[]
    for c in re.sub(r'([bcdfgklmnprstvzZSC])\1',r'\1',w):
        if c=='U': L.append(('u',1,0))
        elif c=='I': L.append(('i',1,0))
        elif c in 'aeiou': L.append((c,0,0))
        elif c in ROW: L.append(c)
    r=syl(L,'x');return re.sub('ニュ$|ニュ(?=[^ァ-ョー])','ニ',r)
_EN=None
def _en(w):
    global _EN
    if _EN is None:
        import uk_kana;_EN=dict(uk_kana.D)
        f=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/en-places.txt'
        for l in open(f):
            if l[0]!='#':
                for a in l.strip().split('|'):
                    if '=' in a: _EN.setdefault(*a.split('=',1))
    return _EN.get(w)
XAR=_t("""محطة=駅|المحطة=駅|سيدي=シディ|عين=アイン|بئر=ビル|بير=ビル|بني=ベニ|أبو=アブー|ابو=アブー|بو=ブー|أم=ウンム|كفر=カフル|تل=タル|الجديدة=アル・ジャディーダ|الجديد=ジャディード|الجامعة=大学|جامعة=大学|المستشفى=病院|مستشفى=病院|المطار=空港|مطار=空港|الميناء=港|ميناء=港|ساحة=広場|شارع=通り|نهج=通り|حي=地区|الحي=地区|مدينة=市|الجمهورية=共和国|الحرية=自由|الاستقلال=独立|السلام=サラーム|الثورة=革命|تونس=チュニス|القاهرة=カイロ|الإسكندرية=アレクサンドリア|بغداد=バグダード|البصرة=バスラ|دمشق=ダマスカス|حلب=アレッポ|مكة=メッカ|الرياض=リヤド|محمد=ムハンマド|عبد=アブド|الله=アッラー|بن=ベン|ابن=イブン|الشمالية=北|الجنوبية=南|الشرقية=東|الغربية=西|المركزية=中央""")
import os as _os
ARN=dict(l.rstrip('\n').split('=',1) for l in open(_os.path.join(_os.path.dirname(__file__),'../src/ar-names.txt'),encoding='utf-8') if '=' in l and l[0]!='#')
def arabic(q):
    k=re.sub(r'\s*\[.*','',q,flags=re.S).strip()
    if k in ARN: return ARN[k]
    k=re.sub(r'\s*\(.*?\)\s*','',k.replace('\u200c',' '));k=re.sub(r'^(?:ایستگاه|ایستکاه|ایستگاهد)\s*(?:راه آهن|قطار|مترو)?\s*|^ایستگاهدقطار\s*|^محطة\s*(?:قطار|مترو|القطار)?\s*','',k).strip()
    if k in ARN: return ARN[k]
    q=re.sub('[\u064b-\u0652\u0640]','',q);o=[]
    for w in re.split(r'[\s\-–/_]+',q):
        if not w: continue
        r=XAR.get(w) or (None if re.search('[\u0600-\u06ff]',w) else w)
        if not r: return None      # 母音が書かれないので、知らない語は読みを作らない
        o.append(r)
    if len(o)>1 and o[0] in('駅','大学','病院','空港','港','広場','通り','地区','市'): return '・'.join(o[1:])+o[0]
    return '・'.join(o) or None
_CM=None
def _cmu(w):
    """英語の発音辞書（pip install cmudict）にある語か、英語らしい終わり方の語"""
    global _CM
    if _CM is None:
        import cmudict;_CM=set(cmudict.dict())
    l=w.lower().replace('’',"'");return len(l)>2 and (l in _CM or l[-2:]=="'s" and l[:-2] in _CM or bool(re.search('(?:.{3}(?:ton|ville|field|wood|vale|view|dale|town|ford|brook|worth|land|lands|hurst|mead|stone|side|cliffe?|ridge|heath|haven|ington|combe|grove|leigh|hill|moor|bourne|burn|glen|mere)|^glen.+|^mc.+|^fort.+)$',l)))
def _ew(w):
    import en_kana;r=en_kana.word(w)
    for a,b,c in (('dale','ダ[ーァ]*[ルレ]$','デール'),('vale','[バヴ]ァ?ー?ル$','ヴェール'),('grove','グルーブ$','グローブ')):
        if w.endswith(a): r=re.sub(b,c,r)
    return r
def africa(q,m='en'):
    """m: en 英語 za 南アフリカ fr フランス語 ar アラビア語のローマ字 pt ポルトガル語"""
    q=re.split(r'\s+/\s+|\s*;\s*',q)[0];q=re.sub(r'\(.*?\)|\[.*?\]','',q).strip()
    if re.search('[\u0600-\u06ff]',q):
        l=re.sub('[\u0600-\u06ff][\u0600-\u06ff\\s/|()-]*','',q).strip(' -/')
        if not re.search('[A-Za-z]{3}',l): return None
        q=l
    if re.search('[\u1200-\u137f]',q): return None
    if m=='pt': return portug(q)
    k=re.fullmatch(r'(?i)(?:p\.?k\.?|km)\.? ?(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?) ?km',q)
    if k: return (k[1] or k[2])+'km地点'
    q=_pre(q,"Gare|Halte|Station|Aéroport|Port|Hôpital|Université|Stade|Marché|Pont|Place|Avenue") if m=='fr' else q
    if m=='fr' and re.match("(?:[A-ZÉ][a-zéèêëïîôûç'-]+ ?){1,3}$",q) and re.search("ville$|court$|mont$|fontaine$|bourg$|Saint",q): return fr(q)
    def f(w):
        if m=='fr' and (w in XF or w.isupper() and w.capitalize() in XF): return XF.get(w) or XF.get(w.capitalize()) or ''
        r=XA.get(w) or XA.get(w.capitalize() if w.isupper() else w)
        if r: return r
        if m in('fa','sm') and len(w)<4: return _gen(w,m)
        if m in('en','za','fa','sm'):
            r=_en(w) or _en(w.capitalize())
            if r: return r
            if m=='za' and re.search('hoek|rivier|water$|skop$|kop$|klip|puts?$|bosch?$|brug$|weg$|hout|[bl]lou|eeu|ieu|heuwel|lands[a-z]|doorn|wag$|drift?$|hoogte|spoor|(?<![aeo])(?:een|eel|oor|oord)$|^vry|^wel[gv]|^groot|^klein|^swart|^wit(?!b)|^rooi|^blesb|^drie|^eer|^vaal|kuil|kuilen|dal$|sig$|tjie|mans?kop|nek$|straat$|plaas$|jag|lust$|stroom$|vlakte$|eind$|hof$|wen[dt]$|geluk$|goed|duin|ryk',w.lower()) and not re.match('water',w.lower()): return nl(w)
            if m=='za' and re.search('fontein$|burg$|dorp$|berg$|kraal$|rand$|spruit$|drif$|vlei$|bos$|kop$|laagte$|poort$|kloof$|stad$|rus$|oog$|pan$|ui|ij|uu|oe|aa|sk',w.lower()): return nl(w)
            if _cmu(w) and (w[-1] not in 'aiou' or w.lower() in('extra','area')): return _ew(w)
        return _gen(w,m)
    return simple(re.sub(r"[’']",'',q.replace('–','-')),XA,f,"[A-Za-zÀ-žḀ-ỿ]")
if __name__=='__main__':
    import random,sys
    random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 3);R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
    for r in sys.argv[1].split(','):
        S={(s.get('native') or s['name']):s['ll'] for L in json.load(open(R+f'regions/{r}.osm.json')) for b in L['branches'] for s in b['stations']}
        if r in('ch','fr'):
            w={x.capitalize() if x.isupper() else x for q in S for x in re.split(r"[\s\-–—/_,.:;()\[\]]+",q.replace('’',"'")) if x};preload(w,'fr');r=='ch' and preload(w,'de')
        f={'be':belgian,'nl':lambda q,l:nl(q),'pl':lambda q,l:polish(q),'by':lambda q,l:belarus(q),'do':lambda q,l:german(q),'ds':lambda q,l:german(q),'ch':swiss,'fr':lambda q,l:fr(q),'tr':lambda q,l:turkish(q),'ua':lambda q,l:ukr(q)}[r]
        for q in random.sample(sorted(S),min(90,len(S))): print(q,'=',f(q,S[q]),end=' | ')
        print()
