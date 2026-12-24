"""アメリカ（ニューヨーク州・サンフランシスコ湾を除く）・カナダ・オーストラリア（シドニーを除く）の日本語名の表。
 python3 tools/make_am_overrides.py [une ugl upl use usc umt upc cae caw aue aun auw]
 名前で決まる線の説明は src/am-named.txt（~ 区切り）、街の電車は src/am-cities.txt、地名の読みは src/en-places.txt。
 「〇〇 Subdivision @ 会社」は「会社 〇〇線」になる（osm2src.py --split-operator）。"""
import json,math,os,re,sys
import en_kana
from make_in_overrides import col
from make_sea_overrides import WP
en_kana.places();EK=en_kana.name
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
Z=dict(une='アメリカ北東部',ugl='アメリカ五大湖',upl='アメリカ大平原',use='アメリカ南東部',usc='アメリカ南部',umt='アメリカ山岳部',upc='アメリカ太平洋側',uak='アラスカ・ハワイ',cae='カナダ東部',caw='カナダ西部',aue='オーストラリア南東部',aun='クイーンズランド',auw='オーストラリア西部・中央部')
US=[WP('Rail transport in the United States','Rail_transportation_in_the_United_States')];CA=[WP('Rail transport in Canada','Rail_transport_in_Canada')];AU=[WP('Rail transport in Australia','Rail_transport_in_Australia')]
SRC={r:US if r[0]=='u' else CA if r[0]=='c' else AU for r in Z}
OP=[(a,b) for a,b in (x.split('=') for x in '''BNSF=BNSF鉄道|Burlington Northern=BNSF鉄道|Union Pacific=ユニオン・パシフィック鉄道|^UP$=ユニオン・パシフィック鉄道|CSX=CSX|Norfolk Southern=ノーフォーク・サザン鉄道|^NS$=ノーフォーク・サザン鉄道|Canadian National=カナディアン・ナショナル鉄道|Canadien National=カナディアン・ナショナル鉄道|^CN$=カナディアン・ナショナル鉄道|Illinois Central=カナディアン・ナショナル鉄道|Wisconsin Central=カナディアン・ナショナル鉄道|Grand Trunk=カナディアン・ナショナル鉄道|Canadian Pacific=CPKC鉄道|CPKC|^CPKC=CPKC鉄道|^CP$=CPKC鉄道|Kansas City Southern=CPKC鉄道|Soo Line=CPKC鉄道|Dakota, Minnesota=CPKC鉄道|Amtrak=アムトラック|National Railroad Passenger=アムトラック|Conrail=コンレール|Consolidated Rail=コンレール|Florida East Coast=フロリダ・イースト・コースト鉄道|Metra=メトラ|MBTA=MBTA|Massachusetts Bay=MBTA|SEPTA=SEPTA|Southeastern Pennsylvania=SEPTA|NJ Transit=NJトランジット|New Jersey Transit=NJトランジット|Metro-North=メトロノース鉄道|Pan Am=CSX（旧パンナム鉄道）|Alaska Railroad=アラスカ鉄道|Iowa Interstate=アイオワ・インターステート鉄道|Montana Rail Link=BNSF鉄道（旧モンタナ・レール・リンク）|Kansas & Oklahoma=カンザス&オクラホマ鉄道|Genesee=ジェネシー&ワイオミング系の鉄道|VIA Rail=VIA鉄道|Via Rail=VIA鉄道|Metrolinx=メトロリンクス|Exo=exo|Ontario Northland=オンタリオ・ノースランド鉄道|Metrolink=メトロリンク|SCRRA=メトロリンク|Southern California Regional=メトロリンク|North County Transit=ノースカウンティ交通局|Tri-Rail=トライレール|South Florida Regional=トライレール|Virginia Railway=VRE|SunRail=サンレール|Watco=ワトコ系の鉄道|RailAmerica=ジェネシー&ワイオミング系の鉄道|OmniTRAX=オムニトラックス系の鉄道|Aurizon=オーリゾン|Pacific National=パシフィック・ナショナル|ARTC=ARTC|Australian Rail Track=ARTC|V/Line=Vライン|VLine=Vライン|Metro Trains=メトロ・トレインズ|Queensland Rail=クイーンズランド鉄道|Arc Infra=アーク・インフラストラクチャー|Terminal Railroad Assoc=セントルイス・ターミナル鉄道|^TRRA=セントルイス・ターミナル鉄道|Kansas City Terminal=カンザスシティ・ターミナル鉄道|Belt Railway=シカゴ・ベルト鉄道|New York Central=旧ニューヨーク・セントラル鉄道|Québec-Gatineau=ケベック・ガティノー鉄道|chemin de fer Cartier=カルティエ鉄道|New South Wales|Transport for NSW=|Los Angeles County=ロサンゼルス郡都市圏交通局|One Rail=オーリゾン|BHP=BHP|Rio Tinto=リオ・ティント|Fortescue=フォーテスキュー|TasRail=タスレール'''.split('|') if '=' in x)]
def op(o):
    for a,b in OP:
        if re.search(a,o,re.I): return b
    if not o or o=='?' or len(o)<3: return ''
    if re.fullmatch(r'[A-Z&]{2,6}',o): return o
    z=EK(re.sub(r',? (Inc|LLC|L\.L\.C|Corp\w*|Company|Co|Ltd|LP)\.?(?=,|$)','',o));return (z or '').replace('・レイルロード','鉄道').replace('レールロード','鉄道') if z and len(z)<28 else ''
def quebec(x,y): return -79.5<x<-64 and y>45.02 and not(x<-74.4 and y<45.55) and not(x<-75.7 and y<45.9) and not(x<-77.5 and y<46.3) and not(x>-69.05 and y<47.3 and x>-68)
CITY={}
for l in open(R+'am-cities.txt'):
    if l[0]!='#' and l.strip(): a=l.rstrip('\n').split('~');CITY[a[0]]=a[1:]
CO=dict(Red='レッド',Blue='ブルー',Green='グリーン',Orange='オレンジ',Yellow='イエロー',Purple='パープル',Pink='ピンク',Brown='ブラウン',Silver='シルバー',Gold='ゴールド',White='ホワイト',Black='ブラック',Gray='グレー',Grey='グレー',Copper='コッパー')
# am-named.txt の {BN:A|B} は「A か B という線区で、会社が BNSF のもの」
MAC=re.compile(r'\{(\w\w):([^}]*)\}')
OPX=dict(BN='BNSF|Burlington|Montana Rail',UP='Union Pacific|UP',CX='CSX',NS='Norfolk|NS',CN='Canadian National|Canadien National|CN|Illinois Central|VIA|Via|Metrolinx|Hudson Bay|Arctic',CP='Canadian Pacific|CP|Kansas City|Soo|Metrolinx|Central Maine|Expo',AM='Amtrak|National Railroad|SEPTA|MBTA|Mass|Transit',XX='')
PX=re.compile(r"^(?:(?:BNSF|UPRR|UP|CNR?|CPKC|CPR?|NS|CSXT?|AMTK|KCS|MRL|NAR|SCRRA|Metrolinx|VIA|GO Transit|RCPE|INRD|LIRC|GRNW|WER|OVR|K&O RR|SLQ/SLR|NICTD|PRC)\s+(?:[-–]\s+)?)+(?=[A-Z])")
def nk(k):   # 線区の名前をそろえる（会社の頭文字を取る・Subdivision X を X Subdivision に）
    q,_,o=k.partition(' @ ');q=re.sub(r'Subdivis?s?i?z?on\b|Sudivision|Sub-?division\b','Subdivision',q);q=PX.sub('',q) if re.search(r'Sub|District|Line|Division|Branch|\d',q) else q
    m=re.fullmatch(r"(?:Sub(?:division)?)\.? (?:de |du |d'|des )?(.+)",q)
    if m: q=m[1]+' Subdivision'
    q=q.replace('Saint Louis','St. Louis').replace('Saint ','St. ') if ' Sub' in q else q
    return q+(' @ '+o if o else '')
def main(rs):
    NT=[]
    for l in open(R+'am-named.txt'):
        if l[0]=='#' or not l.strip(): continue
        a=[x.strip() for x in l.rstrip('\n').split('~')];a+=['']*(7-len(a));a[1]=MAC.sub(lambda m:f"(?:{m[2]}) (?:Subdivision|Subdiv|Sub|District|Line|Main Line|Main)\\.?(?: @ .*(?:{OPX[m[1]]}).*)",a[1]);NT.append(a)
    HD={}
    for a in NT:
        if a[3]: HD.setdefault(a[2],a)
    for r in rs:
        A=json.load(open(R+f'regions/{r}.osm.json'));L={};S={};au=[];bad=[]
        ln=lambda l:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111 for p in l['paths'] for a,b in zip(p['coords'],p['coords'][1:]))
        if r=='cae':
            import eu_kana;eu_kana.preload({w.capitalize() if w.isupper() else w for l in A for b in l['branches'] for s in b['stations'] if quebec(*s['ll']) for w in re.split(r"[\s\-–—/_,.:;()]+",(s.get('native') or s['name']).replace('’',"'")) if w},'fr')
        def K(q,ll=None):
            if r=='cae' and ll and quebec(*ll) and not re.search(r'\b(Street|Road|Junction|Lake|Siding)\b',q): return eu_kana.fr(q)
            return EK(q)
        for l in A:
            for b in l['branches']:
                for s in b['stations']:
                    q=s.get('native') or s['name'];n={'UHealth | Jackson':'ジャクソン記念病院（UHealth）','Niagara Falls, Ontario':'ナイアガラフォールズ（オンタリオ州）'}.get(q) or K(q,s['ll'])
                    if n and not re.search('[a-z]{5}',n): S[q]=dict(name=n)
                    else: bad.append(q)
        nx={}
        for l in A:
            k=l.get('native') or l['name'];un='登録がない' in l['name'];km=ln(l);k2=nk(k)
            if ' @ ' not in k2 and re.search(r'\bSubdivision$',k2) and l.get('operator'): k2+=' @ '+l['operator']
            m=None if '|' in k else next((a for a in NT if (a[0]=='*' or r in a[0].split(',') or a[0]=='us' and r[0]=='u' or a[0]=='ca' and r[0]=='c' or a[0]=='au' and r[0]=='a') and (re.fullmatch(a[1],k) or re.fullmatch(a[1],k2) or re.fullmatch(a[1],l['name']))),None)
            if m:
                h=HD[m[2]];v={x:y for x,y in dict(name=m[2],color=h[3],text=h[4],src=SRC[r],future=h[5],status=h[6]).items() if y}
                if v.get('status') in('planned','freight') and l['status']!='active': v.pop('status')
                if h[6]=='dead' and l['status'] not in('active','freight'): v.pop('status',0)
                L[k if not un else l['name']]=v;continue
            if un: continue
            if k.count('|')==2:
                c,mo,ref=k.split('|');st=[s for b in l['branches'][:1] for s in b['stations']];e=''
                if len(st)>1:
                    e='〜'.join(S.get(s.get('native') or s['name'],dict(name=''))['name'] for s in(st[0],st[-1]));e=e+'を走ります。' if e[0]!='〜' and e[-1]!='〜' else ''
                v=CITY.get(c or '-',['','']);tx=v[1] if mo in('tram','light_rail') and len(v)>1 and v[1] else v[0]
                mm=dict(subway='地下鉄',light_rail='ライトレール',tram='路面電車',monorail='モノレール',funicular='ケーブルカー')[mo]
                y=re.sub(r'^(Metro|TRAX|MAX|DART|Link|CTA|RTA|Route|Line|Linea|Ligne) (?=\w)','',ref);w=y.split(' ')[0]
                SY={'ワシントン':dict(R='レッドライン',B='ブルーライン',O='オレンジライン',Y='イエローライン',G='グリーンライン',S='シルバーライン'),'デトロイト':dict(QLine='Qライン',DPM='ピープル・ムーバー'),'ニューアーク・ジャージーシティ':{'HBLR':'ハドソン・バーゲン・ライトレール','NLR':'ニューアーク・ライトレール','HOB–33':'PATH ホーボーケン〜33丁目','HOB–WTC':'PATH ホーボーケン〜世界貿易センター','JSQ–33':'PATH ジャーナルスクエア〜33丁目','JSQ–33 via HOB':'PATH ジャーナルスクエア〜ホーボーケン〜33丁目','NWK–WTC':'PATH ニューアーク〜世界貿易センター','AirTrain':'空港のエアトレイン'},'ボルティモア':dict(LR='ライトレール',M='メトロ'),'ミネアポリス・セントポール':{'901':'ブルーライン','902':'グリーンライン'},'カンザスシティ':{'601':'KCストリートカー'},'シンシナティ':{'100':'路面電車（コネクター）'},'ミルウォーキー':dict(L='レイクフロント線',M='M線'),'サンディエゴ':{'Copper Line':'コッパーライン'},'ソルトレイクシティ':{'701':'ブルーライン','703':'レッドライン','704':'グリーンライン','720':'Sライン'},'ニューオーリンズ':{'12':'セント・チャールズ線（12号線）','2':'リバーフロント線（2号線）','46':'ランパート線（46号線）','47':'カナル線（47号線・墓地方面）','48':'カナル線（48号線・市立公園方面）'},'モントリオール':{'1':'グリーンライン（1号線）','2':'オレンジライン（2号線）','4':'イエローライン（4号線）','5':'ブルーライン（5号線）','A1':'REM A1線','A3':'REM A3線','A4':'REM A4線'},'エドモントン':dict(Capital='キャピタル線',Metro='メトロ線',Valley='バレー線'),'ダラス・フォートワース':dict(BLUE='ブルーライン',GREEN='グリーンライン',ORANGE='オレンジライン',RED='レッドライン',SL='空港のスカイリンク'),'アデレード':dict(BTANIC='植物園方面',FESTVL='フェスティバル・プラザ方面',GLNELG='グレネルグ方面'),'ロサンゼルス':{'The Disneyland Monorial System':'ディズニーランドのモノレール','Waterfront Red Car Line':'サンペドロの赤い電車'},'ホノルル':{'Skyline - Eastbound':'スカイライン（東行き）','Skyline - Westbound':'スカイライン（西行き）'},'エルパソ':{'El Paso Streetcar':'ストリートカー'},'アトランタ':{'Atlanta Streetcar':'路面電車','SkyTrain':'空港のスカイトレイン','The Plane Train':'空港のプレーントレイン'}}.get(c,{}).get(ref)
                n=SY if SY else CO[w]+'ライン' if w in CO and re.fullmatch(r'\w+( Line)?',y) else y+'号線' if re.fullmatch(r'\d+[A-Za-z]?',y) else y+'線' if re.fullmatch(r'[A-Z]{1,3}\d*',y) else (K(y) or y)
                n=re.sub('・?(ライン)線$',r'\1',n);nn=(c+' ' if c else '')+(mm+' ' if mm not in n and 'PATH' not in n and '空港' not in n and 'ムーバー' not in n and 'メトロ' not in n else '')+n
                L[k]=dict(name=nn,color=l['color'] if l['colorSource']=='osm' and l['color'].upper()!='#FFFFFF' else col(nn),text=e+tx,src=SRC[r]);continue
            q,o=(k2.split(' @ ')+[''])[:2];q=re.sub(r'(?<=\w) (?:to|TO|To|à) (?=[A-Z])',' - ',q);q0=re.sub(r'\b(old|former|Former|Old|Abandoned|abandoned|Historic|Ex-?) ','',q)
            q1=re.sub(r"\s*[-–]?\s*\b(Subdivision|Sub|Subdiv|Railway Line|Railroad Line|Rail Line|railway line|Line|line|District|Division|Secondary|Main Line|Mainline|Main|Track|Lead|Industrial|Spur|Branch Line|Branch)\b\.?( Track| \d+| No\.? \d+)?$",'',re.sub(r'\s*\(.*?\)','',q0)).strip()
            ty='支線' if re.search(r'\bBranch\b',q0) else '引込線' if re.search(r'\b(Lead|Spur|Industrial)\b',q0) else '線'
            if not q1 and re.search('Main',q0): q1='本線'
            if q1.count(' ')<6 and (z:=next((b for a,b in OP if b[-2:]=='鉄道' and re.search(a,q1,re.I)),None)) and re.search('Rail|RR|Pacific|National|Southern$',q1): q1='';n=z+('の昔の線' if l['status']=='abolished' else 'の線')
            else:
                c=max(l['paths'],key=lambda p:len(p['coords']))['coords'];c=c[len(c)//2]
                if r=='cae' and quebec(*c) and q1!='本線':
                    q1=re.sub(r"^(Embranchement|Chemin de fer|Ligne|Corridor|Axe|Emb\.?)\s*(de la |du |de |des |de l'|d')?",'',q1);n=eu_kana.fr(q1)
                else: n=('本線' if q1=='本線' else EK(q1)) if q1 else None
            O=op(o or (l.get('operator') or '').split('、')[0]) if l['status'] in('active','freight') else ''
            if not n or re.search('[a-z]{5}',n) or km<(8 if ty!='引込線' else 12) or q1 and q1!='本線' and not re.search('[A-Za-z]{3}',q1) or len(n)>40:
                x=l['status']=='abolished';L[k]=dict(name=('そのほかの廃線' if x else '短い線・近道の線')+f'（{Z[r]}）',color='#8a8078' if x else '#8a96a0',text='短い区間や、名前だけではどこからどこまでか分からない線をまとめたものです。',src=SRC[r]);au.append((round(km),k));continue
            if n in('鉄道','線','旧線') or re.fullmatch('(?i)(old |abandoned |former )*(rail(road|way)?|train|track)s?( (grade|bed|line|right of way|row))?',q1): L[k]=dict(name=f'そのほかの廃線（{Z[r]}）' if l['status']=='abolished' else f'短い線・近道の線（{Z[r]}）',color='#8a8078',text='短い区間や、名前だけではどこからどこまでか分からない線をまとめたものです。',src=SRC[r]);continue
            if not re.search('(線|支線|鉄道|本線|地区線|支線区|側線|軌道|トレイル（線路跡の道）|電車|トレイル|道)$',n): n+=ty
            n=re.sub('支線区$','線',n);trail=re.search(r'(Trail|Greenway|Path|Parkway|Trace)$',q)
            t={'abolished':'いまは使われていない線です。','active':'','freight':'貨物の線です。','construction':'建設中の線です。','planned':'計画の線です。'}[l['status']]
            if trail: t='昔の線路の跡が、歩く道や自転車の道になった所です。'
            if O: t=f'{O}の線です。'+(t if t!='貨物の線です。' else '')
            sub=re.search(r'\b(Subdivision|Sub)\b',q)
            L[k]=dict(name=(O+' ' if O and O not in n else '')+n,color=col(O+n),text=t+(f'「{k.split(' @ ')[0]}」という線区の名前で、OpenStreetMapに登録されています。' if sub else f'現地の名前は「{k.split(' @ ')[0]}」です。'),src=SRC[r]);nx.setdefault(L[k]['name'],0);nx[L[k]['name']]+=km
        json.dump(dict(script='en',native='英語の表記' if r!='cae' else '現地の表記',clipShrink=0,lines=L,stations=S,drop=[],assign=[],addRaw=[]),open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        au.sort(reverse=True);print('##',r,'駅',len(S),'読めない',len(bad),bad[:20],'\n 短い',au[:40],'\n 自動',len(nx),[f'{a}:{round(b)}' for a,b in sorted(nx.items(),key=lambda x:-x[1])[:int(os.environ.get('N','60'))]])
if __name__=='__main__': main(sys.argv[1:] or list(Z))
