"""フランス・スイス・ウクライナ・トルコの日本語名の表。python3 tools/make_eu_overrides.py [fr ch ua tr] で src/overrides/ に書き出す。
 駅の並びから線を切り分けるもの（スイス・ウクライナ）は src/eu-lines.txt、OSMの名前で決まるものは src/eu-named.txt、街の地下鉄・路面電車は下の CITY（路線の名前は osm2src.py が「街|種類|番号」にしている）。
 フランスの線は「Ligne de X à Y」という名前がそろっているので、「X〜Y線」と自動で付ける。駅名の読みは tools/eu_kana.py。"""
import json,math,os,re,sys
import in_ways,localize,eu_kana
from in_ways import d
from make_in_overrides import col
from make_sea_overrides import WP
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
Z=dict(fr='フランス',ch='スイス',ua='ウクライナ',tr='トルコ')
SRC=dict(fr=[WP('Rail transport in France','Rail_transport_in_France')],ch=[WP('Rail transport in Switzerland','Rail_transport_in_Switzerland')],ua=[WP('Ukrainian Railways','Ukrainian_Railways')],tr=[WP('Rail transport in Turkey','Rail_transport_in_Turkey')])
MD=dict(subway='地下鉄',tram='路面電車',light_rail='ライトレール',monorail='モノレール')
WAR='戦争のため、いまは走っていない区間や、地図と実際がちがう所があります。'
CITY={x.split('=')[0]:x.split('=')[1].split('/') for x in '''パリ=1900年7月19日に開業した、駅の入口のアール・ヌーヴォーのかざりで知られる地下鉄です。駅と駅の間が短く、街のどこからでも歩いて行けます。/パリの路面電車は1938年に街からなくなりましたが、1992年に郊外で復活しました。
リヨン=1978年に開業した地下鉄です。C線は歯車で坂を登ります。/2001年に復活した路面電車です。
マルセイユ=1977年に開業した地下鉄です。/68番の線は長く残り、2007年に新しい路面電車になりました。
リール=1983年に開業した、世界でも最初のころの、運転士のいない地下鉄（VAL）です。/1909年に開業した、リールとルーベ、トゥルコアンを結ぶ「モンジー」と呼ばれる路面電車です。
トゥールーズ=1993年に開業した、運転士のいない地下鉄です。/2010年に開業した路面電車です。
レンヌ=運転士のいない地下鉄です。a線は2002年、b線は2022年9月に開業しました。/
ルーアン=/1994年に開業した、街の中心では地下を走る路面電車です。
ストラスブール=/1994年に開業した路面電車です。2017年から、ライン川を渡ってドイツのケールまで走ります。
ナント=/1985年に、フランスで最初に復活した路面電車です。ほかの街のお手本になりました。
グルノーブル=/1987年に開業した、床の低い、だれでも乗りやすい路面電車の先がけです。
ボルドー=/2003年に開業しました。世界遺産の街では架線をなくし、地面の真ん中のレールから電気を取る、世界で最初のしくみです。
モンペリエ=/2000年に開業しました。つばめや花の絵の、はなやかな電車で知られます。2023年の終わりから、市民は無料で乗れます。
ニース=/2007年に開業した路面電車です。広場では架線がなく、電池で走ります。
オルレアン=/2000年に開業した路面電車です。
ル・マン=/2007年に開業した路面電車です。24時間の自動車レースのサーキットの近くまで走ります。
ブレスト=/2012年に開業した路面電車です。
アンジェ=/2011年に開業した路面電車です。
トゥール=/2013年に開業した路面電車です。
ディジョン=/2012年に開業した路面電車です。
ブザンソン=/2014年に開業した路面電車です。
ミュルーズ=/2006年に開業した路面電車です。トラムがそのまま鉄道の線路に入る「トラムトレイン」も走ります。
ヴァランシエンヌ=/2006年に開業した路面電車です。
ランス=/2011年に開業した路面電車です。電車の先は、シャンパンのグラスの形です。
カーン=/ゴムのタイヤの電車が故障で使えなくなり、2019年に、鉄の車輪の路面電車に造り直されました。
ル・アーヴル=/2012年に開業した路面電車です。
サンテティエンヌ=/1881年から、フランスで1度もとぎれずに走り続けている路面電車です。
クレルモン・フェラン=/2006年に開業した、1本のレールとゴムのタイヤで走る電車です。タイヤの会社ミシュランの街です。
アヴィニョン=/2019年に開業した路面電車です。
オーバーニュ=/2014年に開業した、だれでも無料で乗れる路面電車です。
チューリッヒ=/1882年に馬が引く軌道で始まり、1894年から電気で走る、青と白の路面電車です。
バーゼル=/1895年に開業した、緑と黄色の路面電車です。ドイツとフランスにも入る、めずらしい網です。
ベルン=/世界遺産の旧市街を走る赤い路面電車です。1890年に始まりました。
ジュネーヴ=/1862年に始まった、ヨーロッパでとても古い路面電車です。
ローザンヌ=m2は、2008年に開業した、急な坂を登るゴムのタイヤの地下鉄です。スイスでただ1つの本格的な地下鉄です。/m1は、1991年に開業した、大学へ向かう電車です。
イスタンブール=1989年に開業し、いまも延び続けている地下鉄です。/古い街とガラタ橋を通る1992年開業のT1線や、赤い昔の電車など、いろいろな路面電車があります。
アンカラ=1996〜97年に開業した首都の地下鉄です。/1996年に開業した、街の東西を結ぶ電車「アンカライ」などです。
イズミル=2000年に開業した地下鉄です。/2017年から走る、海辺の路面電車です。
ブルサ=2002年に開業した電車です。/街の中心を走る路面電車です。
アンタルヤ=/2009年に開業した路面電車です。空港へも行けます。
コンヤ=/1992年に開業した路面電車です。
アダナ=2010年に開業した電車です。/
ガズィアンテプ=/2011年に開業した路面電車です。
カイセリ=/2009年に開業した路面電車です。
エスキシェヒル=/2004年に開業した、学生の街の路面電車です。
サムスン=/2010年に開業した、黒海の岸の路面電車です。
コジャエリ（イズミット）=/2017年に開業した路面電車「アクチャライ」です。
キーウ=1960年に開業した地下鉄です。アルセナーリナ駅は深さ約105mで、世界でもっとも深い駅の1つです。2022年からの戦争では、多くの人が地下鉄の駅に避難しました。/1892年に、いまのウクライナで最初の電気の路面電車が走りました。
ハルキウ=1975年に開業した地下鉄です。戦争の中で、駅の中に学校が開かれています。/1882年に馬が引く軌道で始まった路面電車です。戦争で大きな被害を受けました。
ドニプロ=1995年に開業した、6つの駅の短い地下鉄です。/1897年に開業した路面電車です。
オデーサ=/1880年に馬が引く軌道で始まりました。海辺の保養地へ向かう線が人気です。
リヴィウ=/1894年から電気で走る路面電車です。世界遺産の旧市街のせまい道を通ります。
ザポリージャ=/1932年に開業した路面電車です。
クリヴィー・リフ=/細長い鉄鉱石の街を走ります。「メトロトラム」は、1986年に開業した、地下鉄のような駅のある速い路面電車です。
ミコライウ=/1915年から電気で走る路面電車です。
ヴィーンヌィツャ=/1913年に開業しました。スイスのチューリッヒからゆずられた、青い電車が走ります。
ジトーミル=/1899年に開業した路面電車です。いまは1つの線が残ります。
カミャンスケ=/1935年に開業した路面電車です。
マリウポリ=/1933年に開業した路面電車です。2022年に街が大きく壊され、もとの網の多くが失われました。
ドネツィク=/1928年に開業した路面電車です。
ルハンシク=/1934年に開業し、2015年になくなった路面電車です。
エナキエヴェ=/1932年に開業した路面電車です。
ホルリウカ=/1932年に開業した路面電車です。
コノトプ=/1949年に開業した、小さな街の路面電車です。
エウパトリヤ=/1914年に開業した、クリミアの海辺の街の狭い線路の路面電車です。'''.split('\n')}
PM={k:v for k,v in (x.split('=') for x in '''1=1900年に開業した、パリで最初の地下鉄です。凱旋門、ルーヴル美術館、バスティーユを通ります。いまは運転士がいません。|2=北側の高架を走り、モンマルトルのふもとを通ります。|3=オペラ座の前を通ります。|3bis=1971年に3号線から分かれた、4駅だけの短い線です。|4=街の真ん中を南北に走り、シテ島の下をくぐります。|5=オステルリッツ駅では、駅の建物の中をつらぬいて、セーヌ川を渡ります。|6=南側の高架を走り、ビル・アケム橋からエッフェル塔が見えます。|7=ルーヴル美術館とオペラ座を通ります。|7bis=1967年に7号線から分かれた短い線です。|8=バスティーユを通り、パリの外のクレテイユへ延びています。|9=シャンゼリゼの近くを通って、東のモントルイユへ走ります。|10=大学の街カルチェ・ラタンを通ります。|11=2024年6月に、東のロニーまで延びました。工芸の駅は、潜水艦のような銅の壁です。|12=モンマルトルの丘の下の、深い所を通ります。|13=南北に走る、とても混む線です。|14=1998年に開業した、はじめから運転士のいない線です。2024年6月に、北のサン・ドニから南のオルリー空港まで延びました。'''.split('|'))}
norm=lambda s:re.sub(r'\s+',' ',re.sub(r'\(.*?\)|«|»|"','',s).lower().replace('’',"'").replace('–','-')).strip()
SUF=dict(ua=['-пасажирський','-пасажирська','-головний','-головна',' i',' 1','-1','-і',' і','-центральний'],ch=['',' (bahnhof)',' sob',' sbb',' cff',', bahnhof',' stadt'],fr=[],tr=[])
def station(A,n,r):
    if '@' in n: return [tuple(float(x) for x in n.split('@')[1].split(','))]
    k=norm(n)
    for q in [k]+[k+s for s in SUF[r]]:
        if q in A: return A[q]
    if r=='ch': c=[v for y,vs in A.items() if y.startswith(k+' ') or y.startswith(k+'/') for v in vs];return c[:6]
    return []
def lines(X,r):
    ST={};T=[];bad=[]
    for L in X:
        if L.get('route'): continue
        for b in L['branches']:
            for s in b['stations']: ST.setdefault(norm(s.get('native') or s['name']),[]).append(tuple(s['ll']))
    for l in open(R+'eu-lines.txt'):
        a=l.rstrip('\n').split('|')
        if a[0]!=r: continue
        W=[]
        for q in a[2].split(';'):
            p=q.split('/');m=[];i=0
            while i<len(p):   # 「Biel/Bienne」のように / の入った駅名
                if i+1<len(p) and '@' not in p[i]+p[i+1] and station(ST,p[i]+'/'+p[i+1],r) and norm(p[i]+'/'+p[i+1]) in ST: n=p[i]+'/'+p[i+1];i+=2
                else: n=p[i];i+=1
                c=list(dict.fromkeys(station(ST,n,r)))
                if c: m.append((n,c))
                else: bad.append((a[1][:16],n))
            if len(m)<2: continue
            D=[0]*len(m[0][1]);bk=[]
            for u,w in zip(m,m[1:]):
                z=[min((D[i]+d(p,x),i) for i,p in enumerate(u[1])) for x in w[1]];D=[v for v,_ in z];bk.append([i for _,i in z])
            i=min(range(len(D)),key=lambda i:D[i]);P=[i]
            for b in bk[::-1]: i=b[i];P.append(i)
            W.append([(n,c[i]) for (n,c),i in zip(m,P[::-1])])
        T.append((a[1],W,a[3],a[4] if len(a)>4 else None))
    if bad: print('見つからない駅',bad)
    return T
PRE=re.compile(r"^\s*(?:(?:[Aa]ncienne?s?|[Ee]x|[Pp]rojet d[eu])\s+)*(?:[Vv]oie\s*(?:unique|fret|\d+\s?(?:bis|BIS|est|ouest|[A-Z]\b)?)\s*)?(?:de la (?=ligne)|de (?=ligne))?(?:(?:[Aa]ncienne |[Ff]uture )?[Ll]igne(?: ferroviaire| nouvelle)?\s*)?(?::\s*)?(de l'|des |du |de |d'(?=[A-ZÉÈÎ]))?")
def fkey(k):
    k=re.sub(r'\s+',' ',k.replace('’',"'"));k=re.sub(r"(?i)^(?:ancien(?:ne)?s?\s+(?:chemin de fer(?: minier)?|tram|tracé tramway(?: départemental)?)|chemin de fer|prolongement de la)\s*(?:de |d'|:)?\s*(?=[a-zéè'’]*\s*[A-Zl])",'',k) if ' à ' in k or ' - ' in k or re.match('(?i)prolong',k) else k;m=PRE.match(k);a=k[m.end():].strip(' -')
    return ({'des ':'Les ','du ':'Le ',"de l'":"L'"}.get(m[1],'')+a) if ' à ' in a or ' au' in a else a
def xy(k):
    q=re.sub(r"\((?!L).*?\)|\[.*?\]| par .*| via .*",'',k).strip();m=re.fullmatch(r"(.+?)\s+(?:à|aux|au) (.+)",q)
    if not m: m=re.fullmatch(r"(.+?)\s+(?:-|–|—)\s+(.+)",q)
    if not m: m=re.fullmatch(r"([^-–\s]+)\s*[-–]\s*([^-–\s]+)",q) if ' ' in q else None
    if not m: return None
    a,b=m[1],m[2]
    if re.search(r" à la (?=\S)",' '+q): b='La '+b if re.search(r" à la "+re.escape(b)+'$',q) else b
    if re.search(r" au "+re.escape(b)+'$',q): b='Le '+b
    if re.search(r" aux "+re.escape(b)+'$',q): b='Les '+b
    if b.count(' à ') or len(a)>45 or len(b)>45: return None
    return a.strip(),b.strip()
def main(rs):
    for r in rs:
        X=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};ng=set();K={'fr':lambda s:eu_kana.fr(s['q']),'ch':lambda s:eu_kana.swiss(s['q'],s['ll']),'tr':lambda s:eu_kana.turkish(s['q']),'ua':lambda s:eu_kana.ukr(s['q'])}[r];kn=lambda q,ll=(7.6,46.9):K(dict(q=q,ll=ll))
        if r in('fr','ch'):
            w={y for l in X for b in l['branches'] for s in b['stations'] for y in re.split(r"[\s\-–—/_,.:;()\[\]]+",(s.get('native') or s['name']).replace('’',"'")) if y}|({y for l in X for y in re.split(r"[\s\-–—/_,.:;()\[\]]+",fkey(l.get('native') or l['name'])) if y} if r=='fr' else set());w={x.capitalize() if x.isupper() else x for x in w}
            eu_kana.preload(w,'fr');r=='ch' and eu_kana.preload(w,'de')
        for l in X:
            for b in l['branches']:
                for s in b['stations']:
                    q=s.get('native') or s['name'];n=kn(q,s['ll'])
                    if n: S[q]=dict(name=n)
                    else: ng.add(q)
        NT=[]
        for l in open(R+'eu-named.txt'):
            if l[0]=='#' or not l.strip(): continue
            a=[x.strip() for x in l.rstrip('\n').split('~')];a+=['']*(7-len(a))
            if a[0]==r: NT.append(a)
        T=lines(X,r);sp=set();auto=[]
        for n,_,t,f in T: L[n]=dict(name=n,color=col(n),text=t,src=SRC[r],**(dict(future=f) if f else {}))
        for l in X:
            k=l.get('native') or l['name'];q=fkey(k) if r=='fr' else k
            for _,m,n,c,t,f,s in NT:
                if '|' in k: continue
                if re.fullmatch(m,k) or re.fullmatch(m,q):
                    L[k]=dict(L[n],name=n) if not c else {a:b for a,b in dict(name=n,color=c,text=t,src=SRC[r],future=f,status=s if l['status'] in('active','freight') or s=='dead' else '').items() if b};sp.add(k);break
            else:
                if '|' in k:
                    c,m,ref=k.split('|');v=CITY.get(c,['','']);t=v[0] if m=='subway' else v[1] or v[0]
                    if c=='パリ' and m=='subway' and ref in PM: t=PM[ref]+v[0]
                    st=[s for b in l['branches'][:1] for s in b['stations']];e=''
                    if len(st)>1: e=f"{S.get(st[0].get('native') or st[0]['name'],{}).get('name','')}〜{S.get(st[-1].get('native') or st[-1]['name'],{}).get('name','')}を走ります。"
                    y=ref.replace('Тр','').replace('М','M').replace('Т','T').replace('Tram ','').replace('Tramway ','').replace('bis','bis');y=re.sub('(Холодногірсько-Заводська|Салтівська|Олексіївська)',lambda z:eu_kana.ukr(z[1])+'線',y)
                    nn=y+('号線' if re.fullmatch(r'\d+\w{0,3}',y) else '' if y.endswith('線') else '線')
                    if re.search('[ぁ-ん一-龥]',y) or re.search(r'[A-Za-zА-я]{4}',y): nn=eu_kana.fr(y) if r=='fr' else kn(y) or y
                    if c=='ブルサ' or c in('アダナ',): mm='地下鉄'
                    mm=MD[m];mm='地下鉄' if r=='tr' and ref=='A' else 'メトロトラム' if c=='クリヴィー・リフ' and m=='light_rail' else '快速路面電車' if c=='キーウ' and m=='light_rail' else mm
                    nn={'S18線':'S18線（フォルヒ鉄道）','CDGVAL線':'シャルル・ド・ゴール空港のシャトル（CDGVAL）','Orlyval線':'オルリーヴァル（空港の無人電車）','スカイメテウ':'空港のスカイメトロ','Rhônexpress':'ローヌエクスプレス（空港線）'}.get(nn,nn)
                    L[k]=dict(name=f"{c or Z[r]} {mm} {nn}",color=l['color'] if l['colorSource']=='osm' and l['color'].upper()!='#FFFFFF' else col(c+ref),text=e+t+(WAR if r=='ua' else ''),src=SRC[r]);sp.add(k);continue
                if l.get('route'):
                    n=re.sub(r'^(FUN(?: [A-Z]+|:? ?[\d.]*):?|Funiculaire( de)?( :)?|Funicolare)\s*','',k);n=n.split(':')[0] if re.match('^[^:→]*bahn:',n) else n
                    z=[kn(re.sub(r'\(.*?\)','',x),l['branches'][0]['stations'][0]['ll'] if l['branches'] else (7.6,46.9)) for x in re.split(r'\s*(?:→|=>|⇒)\s*',n)][:2]
                    L[k]=dict(name='〜'.join(x for x in z if x)+'のケーブルカー' if len(z)>1 else (z[0] or k)+('（ケーブルカー）'),color=l['color'],text='坂を、つなで引かれて登るケーブルカーです。',src=SRC[r]);sp.add(k);continue
                if '登録がない' in l['name'] or k in L: continue
                if r=='fr':
                    p=xy(q)
                    if p:
                        z=[kn(x) for x in p]
                        if all(z): L[k]=dict(name=f'{z[0]}〜{z[1]}線',color=col(z[0]+z[1]),text=f'{z[0]}と{z[1]}を結んでいた線です。フランスでは、20世紀のなかばに自動車が広まって、地方の線がたくさんなくなりました。' if l['status']=='abolished' else f'フランスの、{z[0]}と{z[1]}を結ぶ線です。',src=SRC[r]);auto.append((k,L[k]['name']));continue
                    if l['status']=='abolished' and re.match(r"(?i)(voie|chemin|rue|route|coul|allée|impasse|avenue|boulevard|place|sentier|piste|promenade|venelle|cours|quai|passage|sente|rond|via|v\d)",k): L[k]=dict(name='名前が道の名前だけの廃線（フランス）',color='#8a8078',text='線路の跡が、道や自転車の道「緑の道（ヴォワ・ヴェルト）」になっている所です。',src=SRC[r]);continue
                if r=='tr' and l['status']=='planned': L[k]=dict(L.get('計画') or dict(name='計画中の高速線・新しい線（トルコ）',color='#8a8aa8'));continue
                if r=='ua': q=re.sub(r'(?i)(локальна|недобудована|ширококолійна|залізнична|промислова|колишня|дорога|гілка|лінія|ст\.)\s*','',k)
                p=[x.strip(' .,') for x in re.split(r'\s+[-–—/→]+\s*|\s*[-–—/→]+\s+|[–—]',re.sub(r'\(.*?\)|(?i:railway line|railway|line|demiryolu|hattı|hatti|залізнична лінія|залізниця|колишня|колія|гілка|бахнстреcке|bahnstrecke \d*:?|strecke|fahrplanfeld \d+|^\d+ )','',q)) if x.strip(' .,')][:3]
                z=[kn(x) if x else None for x in p]
                if len(z)>1 and all(z): L[k]=dict(name='〜'.join(z)+'線',color=col(k),text='OpenStreetMapに登録されている線です。'+(WAR if r=='ua' and l['status']=='abolished' else ''),src=SRC[r]);auto.append((k,L[k]['name']))
                else: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='短い区間や、駅を通らない近道をまとめたものです。');auto.append((k,'短'))
        for l in X:
            k=l.get('native') or l['name']
            if k not in L and '登録がない' not in l['name']: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='駅を通らない近道や、列車が行きちがうための線など、短い区間をまとめたものです。')
        O=dict(script='en',native='現地の表記',clipShrink=0,lines=L,stations=S,dropStations=sorted(ng),assign=[],drop=[],addRaw=[])
        if T:
            G=in_ways.graph(r,'路面電車|地下鉄|モノレール|ケーブルカー|引込線|[Вв]узькокол|дитяча',.012,lambda l:not l.get('route'))
            q=sorted(sp|{l['name'] for l in X if '登録がない' in l['name'] and not re.search('登録がない(鉄道|狭軌の鉄道)',l['name'])}|{l.get('native') or l['name'] for l in X if l['status'] in('abolished','planned')})
            O['assign']=[dict(match='(?!(?:'+'|'.join(map(re.escape,q))+')$).*',lines=in_ways.ways(T,*G)[1],tol=.012)]
        wr=lambda:json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        wr();km=lambda p:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111 for a,b in zip(p['coords'],p['coords'][1:]))
        Q={}
        for x in localize.apply(R+'..',r,json.load(open(R+f'regions/{r}.osm.json'))): Q[x['name'].replace('（廃止区間）','')]=Q.get(x['name'].replace('（廃止区間）',''),0)+sum(map(km,x['paths']))
        kp=[]
        for k,n in auto:
            if n!='短' and Q.get(n,0)<(12 if T else 6): L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='短い区間や、駅を通らない近道をまとめたものです。')
            elif n!='短': kp.append((k,n,round(Q.get(n,0))))
        wr();print('##',r,'駅',len(S),'読めない',sorted(ng)[:20],'\n 自動',len(kp),kp[:60],'\n 短い',[k for k,n in auto if n=='短'][:80])
if __name__=='__main__': main(sys.argv[1:] or list(Z))
