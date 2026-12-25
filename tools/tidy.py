"""日本語化のあとで、種別と重複を直す（build.py が海外のOSMの線に使う）
1 もとの線の真横にある「廃止区間」（2本目の線路を外しただけ）を落とす  2 src/merge.txt の重複をまとめる
3 旅客列車の系統が通らない線を貨物線にする（src/freight-paths.json。tools/find_freight.py が作る）
4 路線の種別は、長さがいちばん長い種別にする（ほかは also に入れる）  5 走っている線から「廃線」の名を外す  6 高速鉄道の印をそろえる"""
import collections,json,math,os,re
from shapely import STRtree
from shapely.geometry import LineString,MultiLineString
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
MG=collections.defaultdict(list)
if os.path.exists(R+'merge.txt'):
    for l in open(R+'merge.txt'):
        if l.strip() and l[0]!='#': a=l.rstrip('\n').split('~');MG[a[0]].append((a+['',''])[1:4])
FP={r:{tuple(p) for p in v} for r,v in json.load(open(R+'freight-paths.json')).items()} if os.path.exists(R+'freight-paths.json') else {}
K={'abolished':'廃線','reused':'廃線','freight':'貨物線','construction':'建設中','planned':'計画中','unbuilt':'未成線'}
km=lambda c:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1]) for a,b in zip(c,c[1:]))*111.2
LIVE=('active','hsr','freight','suspended')
# 名前は「廃線」だが、OSMでは線路がなくなっている側が正しいもの
DEAD=re.compile('鷹廈線の廃線跡の公園|河南省の地方鉄道の跡|三池淵線 旧線|ノース・オーストラリア鉄道（|プティット・サンチュール|アッテルト線（|ヌメア〜パイタ線の跡|ロタ島の製糖鉄道の跡')
REN=[('古い線路の跡（ラクナウのまわり）','ラクナウ〜ゴーラクプル線'),('カリームガンジの川の渡し場への線（廃線）','アガルタラ〜カリームガンジ線'),('エヒテルナッハへの線（廃線・シャルリとザウアー線）','ルクセンブルク〜エトランジュ線'),('道や水路になった廃線（','そのほかの短い線（'),('名前が道の名前だけの廃線（','そのほかの短い線（'),('そのほかの廃線・小さな鉄道','そのほかの小さな鉄道'),('そのほかの廃線（','そのほかの短い線（'),('番号のついた廃線','番号のついた短い線'),('短い廃線（','短い線（'),('短い線・線路の跡（','短い線（'),('線路の跡・短い線（','短い線（'),('支線・廃線','支線'),('専用線の跡','専用線'),('軍の鉄道の跡','軍の鉄道'),('ニューヨークの廃線','ニューヨークの短い線'),
 ('（廃線が多い）',''),('・廃線が多い',''),('・一部廃線',''),('・廃線）','）'),('（廃線・','（'),('（廃線）',''),('・廃止）','）'),('南島南部の廃線','南島南部の短い線')]
FORCE={'合肥トラム2号線（計画）':'planned','戦略鉄道の土手（ルール〜フランス方面・未成線）':'unbuilt'}
# 貨物列車だけが走ると分かっている線
CARGO=re.compile('^モンツェン線（|^アテュス〜マース線|街を回る貨物の線|クルー〜ノースウィッチ貨物線|ダディング・ヒル|Hamworthy 貨物線|カウナスの街をよける|操車場と鉱山への貨物|港の貨物線（オランダ|ベトゥーヴェ線|ベイ・リッジ支線|港や工場への貨物の線|サイロヴォ〜ルメンカ|大きな街をさける貨物の線|シドニーの貨物線|クローンシップカーオ〜ケンコーイ|ノース・ショア・工業引込線|プレーサービル・工業引込線')
HNO=re.compile('アウクスブルク〜ネルドリンゲン|ヴォルフガング〜ゲルンハウゼン|フランクフルト〜マンハイム・|ツェッペリーンハイム|ハノーファー〜ミンデン|ケルン〜アーヘン|ケルン〜デュースブルク|ベルリン〜ドレスデン|ベルリン〜ハンブルク|ベルリン〜ハレ|ルール地方〜|ローテンブルク〜|ハンブルク〜ハノーファー|レクヴィッツ|ライプツィヒ〜ドレスデン|ナンテンバッハ|十月鉄道|グレート・ウェスタン本線|オールド・ダルビー|^中央線$|^中部内陸線$|ヴェストフォル線|ラハティ直通線|タンペレ〜セイナヨキ|ラグアト線|アテネ空港〜|^蘭渝線')
HYES=re.compile('高速鉄道|高速線|高速新線|LGV|HSL|VSM|ハイスピード2|チェネリ基底|ゴッタルド基底|新しい西部線（|弾丸列車|リニア中央|成田新幹線|テルツォ・ヴァリコ')
HBAN=re.compile('地域高速|水色光明|連結線|連絡線|準備の線|試験線|テスト線|の駅（|エアポート|地方の|登録がない|短い線|バス|貨物|引込線|車庫')
def main(ls,dead_first=True):
    d=collections.Counter()
    for p in ls: d['現役' if K.get(p['status']) is None else K[p['status']]]+=km(p['coords'])
    return d
def apply(region,ls):
    log=collections.Counter()
    # 2 重複をまとめる
    by={l['name']:l for l in ls}
    for a,b,n in MG.get(region,[]):
        x,y=by.get(a),by.get(b)
        if a=='-' and y: ls=[l for l in ls if l is not y];log['重複']+=1;continue
        if not x or not y: log['まとめられない:'+a+'/'+b]+=1;continue
        if x['status']==y['status'] and not x.get('branches'): x['branches']=y.get('branches',[])
        x['name']=n or a;ls=[l for l in ls if l is not y];log['重複']+=1
    # 1 真横の廃止区間
    AL=[LineString(p['coords']) for l in ls for p in l['paths'] if p['status'] in LIVE and len(p['coords'])>1];t=STRtree(AL) if AL else None
    by={l['name']:l for l in ls};out=[]
    for l in ls:
        base=l['name'].replace('（廃止区間）','')
        if t and l['status']=='abolished' and ('（廃止区間）' in l['name'] and base in by or '登録がない廃線' in l['name']):
            q=[]
            for p in l['paths']:
                g=LineString(p['coords']);n=max(4,int(g.length/.001));m=0
                for i in range(n+1):
                    c=g.interpolate(i/n,normalized=True);m+=len(t.query(c.buffer(.0003/math.cos(math.radians(min(75,abs(c.y))))),predicate='intersects'))>0
                if m>=.92*(n+1): log['真横の廃線']+=1;log['km']+=km(p['coords'])
                else: q.append(p)
            if not q: log['消えた廃止区間']+=1;continue
            if len(q)<len(l['paths']) and l.get('branches'):   # 残った区間から遠い駅も外す
                u=STRtree([LineString(p['coords']) for p in q])
                from shapely.geometry import Point
                for b in l['branches']: b['stations']=[s for s in b['stations'] if len(u.query(Point(s['ll']).buffer(.01),predicate='intersects'))]
                l['branches']=[b for b in l['branches'] if b['stations']]
            l['paths']=q
        out.append(l)
    ls=out;F=FP.get(region,())
    for l in ls:
        if l['name'] in FORCE:
            l['status']=FORCE[l['name']]
            for p in l['paths']: p['status']=l['status']
        # 5 名前
        if l['status']!='abolished':
            if DEAD.search(l['name']):
                l['status']='abolished'
                for p in l['paths']: p['status']='abolished'
                for b in l.get('branches',[]):
                    for s in b['stations']: s['status']='abolished'
                log['現役→廃線']+=1
            elif '廃' in l['name'] or '線路の跡' in l['name'] or 'の跡' in l['name']:
                o=l['name']
                for a,b in REN: l['name']=l['name'].replace(a,b)
                if l['name']!=o:
                    log['廃線の名を外す']+=1
                    if '廃線' in l.get('summary',''): l['summary']='OpenStreetMapに登録されている線です。'
        elif '廃線' in l['name']: l['name']=l['name'].replace('（廃止区間）','')
        # 3 貨物
        cg=CARGO.search(l['name'])
        for p in l['paths']:
            if p['status']=='active' and (cg or tuple(p['coords'][len(p['coords'])//2]) in F): p['status']='freight';log['貨物にした区間']+=1
        # 4 種別
        if l['status'] not in('partial','former','suspended') and l['kind']!='brt':
            d=main(l['paths']);t_=sum(d.values())
            if t_:
                m=max(d,key=d.get);z={'現役':'active','貨物線':'freight','建設中':'construction','計画中':'planned','未成線':'unbuilt','廃線':'abolished'}[m]
                if l['status']!=z and not(z=='abolished'): log[l['status']+'→'+z]+=1;l['status']=z
                a=[k for k,v in d.most_common() if k!=m and v/t_>=.05 and v>=.5]
                if a: l['also']=a
        # 名前は「建設中」のままだが、もう全部開業している線
        if l['status']=='active' and not set(l.get('also',[]))&{'建設中','計画中'} and re.search('（(建設中|工事中)）$',l['name']): l['name']=re.sub('（(建設中|工事中)）$','',l['name']);log['開業ずみ']+=1
        elif l['status']=='active' and l.get('also') and '一部' not in l['name']: l['name']=re.sub('(?<=[（・])(建設中|工事中)(?=[・）])',r'一部\1',l['name'])
        # 6 高速鉄道
        h=bool(l.get('hsr'))
        if h and HNO.search(l['name']): l.pop('hsr');log['高速を外す']+=1
        elif not h and l['status'] not in('abolished','freight') and HYES.search(l['name']) and not HBAN.search(l['name']): l['hsr']=True;log['高速にする']+=1
    # 名前がそろった線は1つにする
    G={};out=[]
    for l in ls:
        k=(l['name'],l['status']=='abolished')
        if k in G:
            g=G[k];g['paths']+=l['paths'];g['branches']=(g.get('branches') or [])+(l.get('branches') or []);log['同じ名前']+=1
            for x in('also',):
                if l.get(x): g[x]=sorted(set(g.get(x,[])+l[x]))
        else: G[k]=l;out.append(l)
    return out,log
