"""名前の登録がない廃線（中国）を、周りの線・駅・町との位置関係と、調べた資料から分けて名前を付ける"""
import pickle,json,os,math,re,sys,collections,opencc
os.chdir('/home/claude/repo');sys.path.insert(0,'tools');import localize
s2t=opencc.OpenCC('s2t')
UK=len(sys.argv)>1
o=pickle.load(open(f'/tmp/un/{sys.argv[1]}.pkl' if UK else '/tmp/un/out2.pkl','rb'))
for x in o: x.setdefault('pa',[]);x.setdefault('pb',[])
PL={}
if UK and sys.argv[1]!='uk':   # 駅が遠いときに使う町の名前
    import osmium;from make_uk_overrides import kana as ek;from make_sea_overrides import vkana,pkana,tkana;from make_id_overrides import ik
    for r,f,K in(('irl','ireland-and-northern-ireland',ek),('vn','vietnam',vkana),('ph','philippines',pkana),('kh','cambodia',tkana),('th','thailand',tkana),('id','indonesia',ik)):
        if r not in sys.argv[1].split(','): continue
        PL[r]=[(q.location.lon,q.location.lat,q.tags.get('name:en') if r=='irl' and q.tags.get('name:en') else q.tags['name'],K) for q in osmium.FileProcessor(f'/home/claude/w/{f}-place.osm.pbf',osmium.osm.NODE) if q.tags.get('name') and (r not in('kh','th','id') or K(q.tags['name'])) and (r!='irl' or q.tags.get('place')!='suburb')]
    def town(r,p):
        q=min(PL[r],key=lambda t:math.hypot((t[0]-p[0])*math.cos(math.radians(p[1])),t[1]-p[1]));d=math.hypot((q[0]-p[0])*math.cos(math.radians(p[1])),q[1]-p[1])*111
        return (q[3](q[2]) or q[2]) if d<12 else None
PR=dict(bj='北京',tj='天津',he='河北省',sx='山西省',nw='内モンゴル西部',nm='内モンゴル東部',ln='遼寧省',jl='吉林省',hl='黒竜江省',sh='上海',js='江蘇省',zj='浙江省',ah='安徽省',fj='福建省',jx='江西省',sd='山東省',ha='河南省',hb='湖北省',hn='湖南省',gd='広東省',gx='広西',hi='海南省',cq='重慶',sc='四川省',gz='貴州省',yn='雲南省',xz='チベット',sn='陝西省',gs='甘粛省',qh='青海省',nx='寧夏',xj='新疆')
if UK: PR=dict(eng='イングランド',sct='スコットランド',wls='ウェールズ',nir='北アイルランド',irl='アイルランド',vn='ベトナム',ph='フィリピン',kh='カンボジア',th='タイ',id='インドネシア')
def J(n):
    n=re.sub('[^一-龥].*$','',n.strip());n=re.sub('(街道|社区|林场)$','',n)
    return localize.jn(s2t.convert(n)).translate(str.maketrans('獨鄉裏勻晉','独郷里匀晋'))
def place(st,pl):
    if st[1]<=(6 if UK else 2.5): return re.sub('（.*','',st[0])
    c=[p for p in pl if p[2]<=9 and len(J(p[1]))>1]
    return J(c[0][1]) if c else re.sub('（.*','',st[0]) if st[1]<15 else None
def loc(x):
    a,b=place(x['na'],x['pa']),place(x['nb'],x['pb'])
    if PL: a=a if a and x['na'][1]<4 else town(x['r'],x['a']) or a;b=b if b and x['nb'][1]<4 else town(x['r'],x['b']) or b
    if not a and not b: return None
    if not a or not b or a==b: return f'{a or b}の近く'
    if UK and x['km']>2.2*x['span']+2: return f'{a}・{b}の近く'
    return f'{a}〜{b}'
def spur(x):
    t=x['tags'];n=max(x['n'],1);s=sum(v for k,v in t.get('service',{}).items() if k in('spur','yard','siding','crossover'));return max(s,t.get('usage',{}).get('industrial',0))>=.4*n
W=lambda t,u:[t,u]
XJ='柳園から西へ向かう蘭新線は、甘粛省と新疆の境で急な坂が続き、輸送のじゃまになっていました。電化の工事に合わせて、紅柳河〜煙墩に、坂をゆるくするためわざと遠回りする約155kmの新しい線を造り、もとの線の約105kmと、天湖・尾亜・景峡・思甜の4駅が使われなくなりました。砂漠の中に、もとの線路の跡が続いています。'
SX=[W('鉄路建設工程網（紅柳河〜煙墩の造り替え）','https://www.rebcenter.com.cn/projectInfo/projectInfoContent.action?id=327'),W('百度百科（蘭新鉄路）','https://baike.baidu.com/item/%E5%85%B0%E6%96%B0%E9%93%81%E8%B7%AF/4707242')]
ZG='東西の幹線の浙贛線は、2003年からの電化でカーブをまっすぐにし、江西省だけで何か所も新しい線に移りました。工事は2006年に終わり、もとの線は使われなくなりました。';SZ=[W('浙贛鉄路 - Wikipedia','https://zh.wikipedia.org/zh-cn/%E6%A0%AA%E8%90%8D%E9%93%81%E8%B7%AF'),W('新浪（2006年3月・江西日報）','https://news.sina.cn/sa/2006-03-09/detail-ikknscsi9775119.d.html')]
QG='2004〜2009年の造り替えで、山をまわる曲がりくねった線からトンネルと橋の新しい線に移り、長さは607kmから489kmになりました。その前の線路の跡です。';SQ=[W('中国新聞網（黔桂鉄路の歴史）','https://www.chinanews.com.cn/cj/2021/09-23/9571964.shtml'),W('Guizhou–Guangxi railway - Wikipedia','https://wikiwand.com/EN/Guizhou–Guangxi_railway')]
WS='蘭新線が高い烏鞘嶺の山をこえていた、昔の線です。1953年に造り始めました。大きな機械がなかったので、山の間を47kmもぐるぐるとまわって登り、7本のトンネルを掘りました。2006年3月に長さ約20kmの烏鞘嶺トンネルが開業して打柴溝〜龍溝が約30km短くなり、この線は使われなくなりました。'
SW=[W('経済網（烏鞘嶺をこえる）','https://i.ifeng.com/c/8wNWnFp2BER'),W('新浪（2006年3月）','http://finance.sina.com.cn/roll/20060331/0558624451.shtml')]
JX='建西の駅から山の中へ入った、線路の幅76cmの森林鉄道です。1958年に造り始め、1964年に全線ができました。支線や側線も入れて約143kmあり、中国の南で最も長い森林鉄道でした。木材や鉱石のほか人も運びましたが、道路が広がって荷物が減り、1992年4月に廃止、翌年7月にレールが外されました。一部は2024年に観光列車として復活しました。地図では、跡が分かっている部分だけを描いています。'
SJ=[W('中国新聞網（2014年11月）','http://news.sina.com.cn/c/p/2014-11-13/101831137563.shtml'),W('森林鉄路 - Wikipedia','https://zh.wikipedia.org/zh-hans/%E6%A3%AE%E6%9E%97%E9%93%81%E8%B7%AF'),W('建西県 - Wikipedia','https://zh.wikipedia.org/zh-cn/%E5%BB%BA%E8%A5%BF%E5%8E%BF')]
KY='昆明から西の一平浪まで、石炭と塩を運んだ線路の幅1mの鉄道です。戦争中に造りかけて止まった滇緬鉄路（昆明〜ビルマ）の跡を使い、1959年3月に一平浪まで線路が届きました。1970年に成昆線ができると、一平浪〜草鋪がすぐに撤去され、1980年にも一部が外されました。最後に残った昆明北〜石咀も、地下鉄の工事のため2017年12月に止まりました。禄豊〜一平浪の跡は道路になっています。'
SK=[W('昆一鉄路 - Wikipedia','https://zh.wikipedia.org/zh-cn/%E6%98%86%E4%B8%80%E9%93%81%E8%B7%AF'),W('鉄路網（昆一鉄路の思い出）','http://m.tielu.cn/58/88804.html')]
YS='禹州と、焼き物の町の神垕を結んだ、線路の幅76cmの貨物線です。許昌〜郸城の小さな鉄道（禹郸鉄路）を延ばす形で、1972年に造られました。石炭などを運び、2009年ごろに止まりました（2008年とする記録もあります）。'
SY=[W('許昌網（小さな鉄道の歴史）','http://www.21xc.com/content/202104/02/c478662.html'),W('河南の狭軌鉄道の記録','http://www.360doc.com/content/23/1217/10/80938719_1107846670.shtml')]
# 地域, 範囲[西,南,東,北], 名前, 色, 説明, 出典
DL='タップチャム〜ダラット線（ダラットの登山鉄道）';NM_='北本線（マニラ〜ダグパン〜サンフェルナンド・PNR）';BG='ボード・ナ・モナの泥炭の鉄道';CL='キャヴァン・アンド・リートリム鉄道';SG='ネグロス島の砂糖工場の鉄道'
WQ=[]
for r_,b_,n_,c_,t_ in (('th',[98.7,8.85,98.98,9.06],'キーリーラットニコム支線の西への延長の跡','#4a8a6a','キーリーラットニコムから西へ、アンダマン海の側へ線路を延ばそうとした跡とみられます。列車が走ったかどうかは確かめられていません。'),('vn',[108.4,11.5,109,12.0],DL,None,None),('ph',[120.25,16.3,120.5,17.0],NM_,None,None),('ph',[120.3,15.85,120.46,16.25],NM_,None,None),('ph',[121.0,13.7,121.2,14.02],'バタンガス線',None,None),
('ph',[120.5,15.44,121.05,16.0],'タルラックの東の支線（サンホセ線・サンキンティン線）','#5a6a2a','北本線のタルラックやパニキのあたりから東へ分かれ、米どころのサンホセやサンキンティンの方へ向かった線とみられます。'),
('ph',[121.22,14.1,121.5,14.35],'サンタクルス・パグサンハン線（ラグナ湖の南）','#3a7a6a','カレッジのあたりから、ラグナ湖の南の岸を通って、サンタクルスや、滝で知られるパグサンハンの方へ向かった線とみられます。'),
('ph',[122.5,10.7,123.2,11.6],SG,'#9a7a2a','ネグロス島のまわりで、サトウキビを工場へ運んだ小さな鉄道の跡とみられます。'),
('irl',[-10.1,53.2,-9.0,53.55],'クリフデン線（ゴールウェイ〜クリフデン）','#7a4a6a','ゴールウェイから、湖と山の美しいコネマラを通って大西洋の町クリフデンへ向かった線です。1895年に開業し、1935年に廃止されました。跡は「コネマラ・グリーンウェイ」という道にする工事が進んでいます。'),
('irl',[-9.95,54.05,-9.4,54.25],BG,None,None),('irl',[-7.85,52.55,-7.55,52.75],BG,None,None),
('irl',[-7.17,52.26,-6.5,52.5],'ニューロス線（ウォーターフォード〜ニューロス〜マクマイン）','#4a7a5a','ウォーターフォードから、川の港町ニューロスを通って、ダブリン〜ロスレア線へつながった線です。1963年に旅客列車がなくなりました。'),
('irl',[-9.1,53.7,-8.5,54.2],'西部鉄道回廊（リムリック〜ゴールウェイ〜スライゴー）',None,None),('irl',[-8.0,52.05,-7.3,52.25],'ウォーターフォード〜マロー線',None,None),('irl',[-10.35,51.88,-9.7,52.13],'ヴァレンティア・ハーバー線',None,None),
('irl',[-8.2,54.0,-7.6,54.15],CL,None,None),('irl',[-7.95,53.83,-7.75,54.05],CL,None,None),('irl',[-7.26,54.05,-6.6,54.2],'ダンドーク〜クローンズ〜エニスキレン線','#5a5a9a','ダンドークからクローンズを通ってエニスキレンへ、アイルランドの北を横切った線です。いまの国境を何度もまたいでいました。1957年に、北アイルランド側の決定でほとんどが廃止されました。'),
('irl',[-7.47,53.7,-7.3,54.02],'キャヴァン支線',None,None),('irl',[-8.3,54.45,-8.1,54.52],'エニスキレン・バンドラン鉄道',None,None)): WQ.append((r_,b_,n_,c_,t_,[]))
M=[('gs',[102.6,36.95,103.2,37.65],'蘭新線の旧線（烏鞘嶺ごえ）','#a0502b',WS,SW),
('xj',[93.6,41.4,95.1,42.7],'蘭新線の旧線（紅柳河〜煙墩）','#a0502b',XJ,SX),
('fj',[117.9,26.75,118.3,27.05],'建西森林鉄路','#4a7a3a',JX,SJ),
('ha',[113.2,34.05,113.48,34.2],'禹神鉄路（禹州〜神垕）','#8a5a3a',YS,SY),
('hi',[108.6,18.4,108.85,18.56],'鶯歌海塩田の専用線','#3a7a9a','海南島の南西にある、中国の南で最大の塩田の鶯歌海塩場から、塩を運び出した線です。1959年12月に黄流鎮の駅とつながり、1960年から塩を運びました。のちに塩田の中へも延びて約19kmになりました。生産が減り、2010年代の中ごろに最後の列車が走りました。塩田の中に、さびたレールが残っています。',[W('海南日報（2018年12月）','http://news.hndaily.cn/h5/html5/2018-12/17/content_22_2.htm'),W('百度百科（鶯歌海塩場支線鉄路）','https://baike.baidu.com/item/%E8%8E%BA%E6%AD%8C%E6%B5%B7%E7%9B%90%E5%9C%BA%E6%94%AF%E7%BA%BF%E9%93%81%E8%B7%AF/58978683')]),
('hl',[126.95,47.15,127.6,47.6],'綏稜森林鉄路','#4a7a3a','綏稜の駅から小興安嶺の山の中へ入った、線路の幅76cmの森林鉄道です。満洲国時代の1938年に始まったとされます（1942年とする資料もあります）。1980年代には、支線も入れて約300km、36駅ありました。道路に代わられて列車が減り、2014年に木材の切り出しも終わりました。一部は2021年6月に、観光用の蒸気機関車の列車として復活しました。',[W('綏化日報（綏稜の森林鉄道）','http://www.suihuaxw.org.cn/paper/shrb/pad/content/202107/01/content_34868.html'),W('澎湃新聞（2021年6月）','https://www.thepaper.cn/newsDetail_forward_13382239')]),
('sh',[121.57,31.17,121.68,31.24],'張江トラム','#b0506a','上海の浦東の張江ハイテク地区を走った、上海で最初の現代の路面電車です。ゴムタイヤで走り、1本の案内レールで向きを変えるフランスの「トランスロール」という方式でした。2009年12月31日に開業しました。長さは約9kmで、15駅ありました。地下鉄が延びて客が減り、車両の部品も手に入りにくくなって、2023年6月1日に廃止されました。',[W('界面新聞（2023年5月）','https://m.jiemian.com/article/9477379.html'),W('Zhangjiang Tram - Wikipedia','https://en.wikipedia.org/wiki/Zhangjiang_Tram')]),
('yn',[101.85,25.05,102.2,25.3],'昆一鉄路（昆明〜一平浪）','#8a4a7a',KY,SK),('yn',[102.55,25.0,102.66,25.1],'昆一鉄路（昆明〜一平浪）','#8a4a7a',KY,SK),
('yn',[102.68,25.0,102.76,25.09],'昆明の環状線の跡（環城鉄路）','#7a6a9a','昆明の市街をまわって、滇越鉄路や昆明北駅をつないだ、線路の幅1mの線の跡です。OpenStreetMapには1938〜1998年に使われたと登録されています。一部は歩く道になっています。',[]),
('gx',[107.6,22.3,107.85,22.6],'東羅鉄路の跡',None,None,None),('hi',[109.4,18.2,109.6,18.33],'三亜市街の旧線（海南西環線）',None,None,None),('bj',[115.7,39.8,115.95,39.95],'良陳線の跡（廃止区間の続き）','#6a7a5a','房山の大安山炭鉱のあたりにあった、線路の幅1mの線の跡です。',[]),
('gz',[106.86,27.55,107.0,27.75],'川黔線の旧線（遵義の市街）','#7a5a4a','遵義の市街を通っていた川黔線の昔の線路です。OpenStreetMapには2019年11月24日に廃止と登録されています。',[]),
('he',[114.8,40.74,114.95,40.86],'京包線の旧線（張家口の市街）','#8a2b2b','張家口の街の中の古い張家口駅へ入っていた線です。いまの列車は、街の外側を通ります。',[]),
('he',[115.0,40.55,115.12,40.68],'宣化製鉄所の専用線の跡','#6a5a5a','宣化の製鉄所（宣鋼）へ入っていた専用線です。いまは使われていません。',[]),
('nw',[100.1,40.4,101.2,41.2],'東風の砂漠の線の跡','#8a7a5a','東風（酒泉衛星発射センターのある町）の近くの砂漠に残る、長さ約80kmの線路の跡です。使われていた時期や目的は分かっていません。',[]),
('gd',[113.38,24.98,113.45,25.16],'京広線（旧 粤漢鉄路）',None,None,None),
('jl',[128.4,42.93,128.6,43.1],'敦化の山の中の廃線（森林鉄道とみられる）','#4a7a3a','敦化の東の林業の山の中に残る線路の跡です。まわりに林場（国の林業の事業所）があるので、木材を運んだ森林鉄道とみられますが、資料では確かめられていません。',[]),
('jl',[129.05,42.53,129.16,42.7],'八家子の廃線（森林鉄道とみられる）','#4a7a3a','八家子の林業局から南の山へ向かう線路の跡です。木材を運んだ森林鉄道とみられますが、資料では確かめられていません。',[]),
('hl',[121.9,52.6,122.4,52.95],'古蓮〜富克山の線の跡','#4a7a3a','中国の最も北を走る嫩林線の、古蓮駅から先の線路の跡です。大興安嶺の木材を運ぶための線とみられます。',[])]
HN=lambda h:'浙贛線' if ('浙贛' in h and '滬昆線' in h and '湘黔' not in h) else '湘黔・貴昆線' if '湘黔線' in h else '滬杭線' if '滬杭甬' in h else re.sub('（.*','',h)
import io,contextlib
HERE={}
for r in {x['r'] for x in o}:
    with contextlib.redirect_stdout(io.StringIO()): HERE[r]={L['name'] for L in localize.apply('.',r,json.load(open(f'src/regions/{r}.osm.json'))) if UK or L['status'] in('active','freight')}
    if UK: HERE[r]|={n.replace('（廃止区間）','') for n in HERE[r]}
G={};stat=collections.Counter()
def put(r,n,x,**k):
    g=G.setdefault((r,n),dict(k,name=n,xs=[]));g['xs'].append(x)
for x in o:
    r=x['r'];m=x['paths'][len(x['paths'])//2]
    e=next((e for e in M+WQ if e[0]==r and e[1][0]<=m[0]<=e[1][2] and e[1][1]<=m[1]<=e[1][3]),None)
    if e and not(spur(x) and r not in('ha','hi','he','gs','xj','irl','vn','ph')): put(r,e[2],x,kind='m',color=e[3],text=e[4],src=e[5]);stat['資料か場所で特定']+=x['km'];continue
    if x['host'] and not spur(x):
        h=x['host']
        if '跡' in h or '旧線' in h: put(r,h,x,kind='m',color=None,text=None,src=None);stat['旧線']+=x['km'];continue
        put(r,h if h in HERE[r] else HN(h)+f'の旧線（{PR[r]}）',x,kind='h',host=h);stat['旧線']+=x['km'];continue
    if spur(x):
        if x['km']>=8 and loc(x): put(r,f'{loc(x)}の専用線の跡'.replace('の近くの','付近の'),x,kind='S')
        else: put(r,f'工場や鉱山への専用線の跡（{PR[r]}）',x,kind='s')
        stat['専用線']+=x['km'];continue
    if x['km']>=4.5 and loc(x): put(r,f'{loc(x)}の廃線（線名不明）'.replace('の近くの','付近の'),x,kind='B');stat['線名不明・場所だけ']+=x['km'];continue
    put(r,f'線名の分からない短い廃線（{PR[r]}）',x,kind='b');stat['線名不明・短い']+=x['km']
def lst(xs,k=6):
    q=[];xs=sorted(xs,key=lambda x:-x['km'])
    for x in xs:
        l=loc(x)
        if l and not any(l==a for a,_ in q): q.append((l,x['km']))
    s='、'.join(f'{l}（約{max(1,round(v))}km）' for l,v in q[:k]);return s+('など' if len(xs)>k else '')
def ends(xs):
    q=[]
    for x in xs:
        for d in x['tags'].get('end_date',{}): q.append(f'{loc(x)}は{d}')
    return 'OpenStreetMapには、'+'、'.join(q[:3])+'に廃止と登録されています。' if q else ''
OUT={}
for (r,n),g in G.items():
    xs=g['xs'];k=g['kind'];T=dict(name=n,points=[p for x in xs for p in x['paths']]);tot=round(sum(x['km'] for x in xs))
    if k=='m':
        for f in('color','text','src'):
            if g.get(f): T[f]=g[f]
    else:
        c={'h':'#8a6a4a','hs':'#8a6a4a','S':'#7a6a6a','s':'#7a6a6a','B':'#8a7a5a','b':'#8a7a5a'}[k];src=[]
        if k in'hhs' and k!='s':
            t='造り替える前の線路の跡などです。'
            if k=='h':
                if HN(g['host'])=='浙贛線': t+=ZG;src=SZ
                if n.startswith('黔桂線'): t+=QG;src=SQ
                if n.startswith('蘭新線') and r=='xj': t+='電化の工事で、全体の5分の1ほどが新しい場所に移りました。';src=SX
                if n.startswith('京包線') and r=='he': t+='狼山のあたりの線は、官庁ダムを造るときに移りました。'
            t+=('名前の登録はないものの、両端がこの線につながるので、続きか旧線と判断した所は、' if UK else '名前の登録はないものの、両端がいまの線につながるので旧線と判断した所は、')+lst(xs)+'です。' if lst(xs) else ''
        elif k=='S': t='工場や鉱山、倉庫などへ入っていた引き込み線の跡です。どこの専用線かは、OpenStreetMapに登録がありません。'
        elif k=='s': t='工場や鉱山、倉庫などへ入っていた引き込み線の跡をまとめたものです。長いものは'+lst(xs)+'です。'
        elif k=='B':
            w=re.sub('（.*','',xs[0]['one'] or '');t=(f'{w}から分かれていた線の跡です。' if w and '支線' not in w else '線路の跡です。')+'線の名前や使われた時期は、資料が見つかっていません。'
        else: t='線の名前も使われた時期も分からない、短い線路の跡をまとめたものです。'+(('場所は'+lst(xs)+'です。') if lst(xs) else '')
        T.update(**(dict(more=t.replace('造り替える前の線路の跡などです。','')+ends(xs)) if k=='h' and n in HERE[r] else dict(color=c,text=t+ends(xs))),**({'src':src} if src else {}))
    OUT.setdefault(r,[]).append(T)
import glob
for r,v in OUT.items(): json.dump(v,open(f'src/overrides/{r}.auto.json','w'),ensure_ascii=False,separators=(',',':'))
print({k:round(v) for k,v in stat.items()},len(G));print(collections.Counter(g['kind'] for g in G.values()))
for r in () if UK else ('gs','ln','sx'): print([ (a['name'],a.get('text','')[-70:]) for a in OUT[r]][:9])
