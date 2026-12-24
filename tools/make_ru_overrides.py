"""ロシアの日本語名の表。python3 tools/make_ru_overrides.py [地域…] で src/overrides/r??.json に書き出す。
 線の名前と説明は src/ru-lines.txt（駅名を順にたどって線路に割り当てる）、OSMの名前で決まるものは src/ru-named.txt、路面電車の街は src/ru-trams.txt。"""
import json,math,os,re,sys,pickle
import in_ways,localize
from in_ways import d
from ru_kana import name as K
from make_in_overrides import col
from make_sea_overrides import WP
from shapely.geometry import LineString,box
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
Z=dict(rfe='ロシア極東',rsi='ロシア・シベリア',rur='ロシア・ウラル',rvo='ロシア・ヴォルガ',rnw='ロシア北西部',rkg='カリーニングラード',rce='ロシア中央部',rso='ロシア南部',rnc='北カフカス')
RW=WP('Russian Railways','Russian_Railways');RT=WP('Trams in Russia','List_of_town_tramway_systems_in_Russia')
norm=lambda s:re.sub(r'\s+',' ',re.sub(r'\(.*?\)|«|»|"','',s).lower().replace('ё','е').replace('–','-')).strip()
XY={k:[float(x) for x in v.split(',')] for k,v in (l.split('=') for l in '''Красноярск-Пассажирский=92.832,56.006|Порт Байкал=104.807,51.87|Порт Эльга=137.0,53.9|Нижнеленинское=132.68,47.98|Ленинск I=132.62,47.95|Норильск=88.2,69.35|Ярки=97.6,58.6|Лугокан=119.5,51.75|Нарын 1=117.0,50.6|Москва Бутырская=37.588,55.795|Новгород-на-Волхове=31.262,58.525|Лахденпохья=30.2,61.52|Маленга=36.5,63.83|Каргалинская=46.49,43.73|Карланюрт=46.55,43.35|Аэропорт Домодедово=37.9,55.415|Приморско-Ахтарск=38.17,46.05|Усть-Джегута=41.98,44.09|Ростов-Ярославский=39.4,57.2|Хасавюрт=46.58,43.25|Суоярви I=32.36,62.08|Петрозаводск-Пассажирский=34.347,61.783|Дивное II=43.36,45.9|Кия-Шалтырь=88.35,55.2|Полуночное=60.4,60.87|Норильск=88.2,69.35'''.split('|'))}
def load(A):
    ST={}
    for r in Z:
        for L in A[r]:
            if L.get('route'): continue
            for b in L['branches']:
                for s in b['stations']: ST.setdefault(norm(s.get('native') or s['name']),{})[tuple(s['ll'])]=1
    ST={k:list(v) for k,v in ST.items()};T=[];bad=[]
    def find(n):
        k=norm(n)
        for q in(k,k+' 1',k.replace(' i','-1'),k.replace(' ii','-2'),k+'-1',k+' i',k+'-пассажирская',k+'-пассажирский',k+'-главный'):
            if q in ST: return ST[q]
        if n in XY: return [XY[n]]
        k=re.sub(r'(-пассажирск\w*|-пассажирская| i+|-главн\w*)$','',k)
        for q in(k,k+'-1',k+'-2',k+' 1',k+'-город',k+'-сортировочный',k+'-сортировочная',k+'-товарная'):
            if q in ST: return ST[q]
        q=[x for y,v in ST.items() if y.startswith(k) for x in v];return q if len(q)<40 else q[:40]
    for l in open(R+'ru-lines.txt'):
        if l[0]=='#' or not l.strip(): continue
        a=l.rstrip('\n').split('|');W=[]
        for s in a[1].split(';'):
            q=[(n.strip('?'),n.endswith('?'),find(n.strip('?'))) for n in s.split('/')]
            for n,o,c in q:
                if not c and not o: bad.append((a[0],n))
            q=[x for x in q if x[2]];m=[x for x in q if not x[1]]
            if len(m)<2: m=q
            if len(m)<2: continue
            D=[(0,None)]*len(m[0][2]);bk=[]   # 同じ名前の駅から、つながりのよいものを選ぶ
            D=[0]*len(m[0][2])
            for u,w in zip(m,m[1:]):
                z=[min((D[i]+d(p,x),i) for i,p in enumerate(u[2])) for x in w[2]];D=[v for v,_ in z];bk.append([i for _,i in z])
            i=min(range(len(D)),key=lambda i:D[i]);P=[i]
            for b in bk[::-1]: i=b[i];P.append(i)
            P=P[::-1];pos=dict((x[0],x[2][i]) for x,i in zip(m,P));z=[]
            for i,(n,o,c) in enumerate(q):
                if n in pos and not o or not [1 for x in q if not x[1]]: z.append((n,pos.get(n) or c[0]));continue
                u=next((pos[x[0]] for x in q[:i][::-1] if x[0] in pos),None);w=next((pos[x[0]] for x in q[i+1:] if x[0] in pos),None)
                e=u or w
                if not e: continue
                p=min(c,key=lambda p:d(p,u or w)+(d(p,w) if w and u else 0))
                if u and w and d(u,p)+d(p,w)>1.35*d(u,w)+.15 or not(u and w) and d(p,e)>1.5: continue
                z.append((n,p))
            W.append(z)
        T.append((a[0],W,a[2],a[3] if len(a)>3 else None))
    return T,bad
SKIP='路面電車|地下鉄|モノレール|ケーブルカー|引込線|[Тт]рамва|ВСМ|ВСЖМ|[Уу]зкокол|УЖД|[Дд]етская|горизонт|отвал|тупик'
AP='線と駅の位置はおおよそです。'
RAW=[dict(r='rce',name='モスクワ・モノレール（終了）',operator='',color='#5a7ac0',status='abolished',text='博覧会場VDNKhのそばを走った約4.7kmのモノレールです。2004年に開業し、2025年に運転を終えました。'+AP,src=[WP('Moscow Monorail','Moscow_Monorail')],stations=[['ティミリャーゼフスカヤ',[37.5748,55.8186]],['ミラーシェンコフ通り',[37.5913,55.8219]],['テレツェントル',[37.6094,55.8221]],['アカデミカ・コロリョーヴァ通り',[37.6272,55.8218]],['ヴィスタヴォーチヌィ・ツェントル',[37.6384,55.8241]],['セルゲイ・エイゼンシュテイン通り',[37.645,55.8294]]]),
dict(r='rfe',name='大陸〜サハリン連絡線（セリヒン〜間宮海峡〜ヌィシ・計画と造りかけ）',operator='',color='#8a3a4a',status='planned',text='バム鉄道のセリヒンから、間宮海峡のいちばん狭い所（約7km）を渡って、サハリンのヌィシへつなぐ、約580kmの線の計画です。スターリンの命令で1950年に海の下のトンネルの工事が始まり、2万人をこえる人が働きましたが、1953年にスターリンが亡くなると止まりました。セリヒンからアムール川の岸まで敷かれた線路は、いまも一部が残っています。橋をかける計画が何度も発表されましたが、始まっていません。'+AP,src=[WP('Sakhalin Tunnel','Sakhalin%E2%80%93Hokkaido_Tunnel')],stations=[['セリヒン',[137.55,50.37]],['チョールヌィ・ムィス',[138.55,51.3]],['デ・カストリ付近',[140.6,51.55]],['ラザレフ岬',[141.52,52.2]],['ポギビ岬',[141.85,52.22]],['ヌィシ',[142.9,51.55]]]),
dict(r='rnw',name='北極圏の港への線「ベルコムール」北の延長とインディガ港線（計画）',operator='',color='#4a6a9a',status='planned',text='コミ共和国のソスノゴルスクから、バレンツ海の凍らない港インディガへ向かう、約600kmの計画の線です。北極海航路の荷物を運ぶために考えられていますが、工事は始まっていません。'+AP,src=[RW],stations=[['ソスノゴルスク',[53.88,63.6]],['ウスチ・ツィリマ付近',[52.2,65.4]],['インディガ',[48.7,67.7]]])]
def main(rs):
    A={r:json.load(open(R+f'regions/{r}.osm.json')) for r in Z};pk='/tmp/ruways.pkl'
    T,bad=load(A);bad and print('見つからない駅',bad)
    if os.environ.get('WAYS')!='0':
        G=in_ways.graph(' '.join(Z),SKIP,.012,lambda L:not L.get('route'));_,o=in_ways.ways(T,*G);json.dump(o,open(pk,'w'))
    o=json.load(open(pk));TR=[l.rstrip('\n').split('|') for l in open(R+'ru-trams.txt') if l[0]!='#' and l.strip()]
    NT=[]
    for l in open(R+'ru-named.txt'):
        if l[0]=='#' or not l.strip(): continue
        a=[x.strip() for x in l.rstrip('\n').split('\t')];a+=['']*(7-len(a));NT.append(a)
    for r in rs:
        L={};S={};miss=[];ng=set();sp=set();auto=[];X=A[r]
        for n,_,t,f in T: L[n]=dict(name=n,color=col(n) if not n.startswith('シベリア鉄道') else '#c0392b',text=t,src=[RW],**(dict(future=f) if f else {}))
        for n in list(L):
            if n.startswith('バム鉄道'): L[n]['color']='#1a6a9a'
        my=[a for a in NT if a[0]=='*' or r in a[0].split(',')]
        tv={}
        for _,m,n,c,t,f,s in NT:
            if c and n not in tv: tv[n]={k:v for k,v in dict(name=n,color=c,text=t,src=[RW],future=f,status=s).items() if v}
        for l in X:
            k=l.get('native') or l['name']
            if '登録がない' in l['name'] and 'ケーブル' not in l['name'] and 'モノレール' not in l['name']: continue
            if re.search('[Тт]рамва',k): continue
            for a in my:
                if re.fullmatch(a[1],k) or re.fullmatch(a[1],l['name']):
                    v=dict(tv.get(a[2]) or L[a[2]])
                    if a[2]=='子ども鉄道': v['name']=f'子ども鉄道（{Z[r]}）'
                    if a[2].endswith('（ロシア）'): v['name']=a[2].replace('（ロシア）',f'（{Z[r]}）')
                    L[k]=v;sp.add(k);break
            else:
                if re.search(r'[Уу]зкокол|УЖД|ОУЖД|лесовоз|[Лл]есная железная',k): L[k]=dict(name=f'森林・泥炭などの狭軌鉄道（{Z[r]}）',color='#6a7a3a',text='森の木や、燃料にする泥炭（ピート）を運んだ、線路の幅75cmなどの小さな鉄道をまとめたものです。ロシアには昔、何千kmもありましたが、多くがなくなりました。',src=[RW]);sp.add(k)
        for l in X:
            for b in l['branches']:
                for s in b['stations']:
                    q=s.get('native') or s['name'];n={'Rassoloda':'ラッソロダ','Arsenyeva':'アルセーニエヴァ'}.get(q) or K(q)
                    if r=='rkg' and re.search('[a-z]{3}',q): import eu_kana;n=eu_kana.polish(q.split('/')[0]) if 'Szcz' in q else eu_kana.german(q)
                    if n: S[q]=dict(name=n)
                    else: ng.add(q)
        tc=[t for t in TR];tm='(.*[Тт]рамва.*|.*登録がない(路面電車|ライトレール).*|\\d+: .*|2С|(Бештау|Белая ромашка|улица Георгиевская) - .*|.*(Маяковского|Западное кольцо).*)';ot=f'そのほかの路面電車（{Z[r]}）'
        for t in tc: n=f'{t[0]}の路面電車';L[n]=dict(name=n,color=col(n),text=f'{t[0]}の街を走る路面電車です。'.replace('走る','走っていた' if '年に廃止されました' in t[3] else '走る')+t[3],src=[RT],**({'status':'dead'} if '年に廃止されました' in t[3] else {}))
        L[ot]=dict(name=ot,color='#8a5a4a',text='街の路面電車のうち、上のどれにも入らないものです。')
        bb=[q for l in X for p in l['paths'] for q in p['coords']];B=box(min(x for x,_ in bb),min(y for _,y in bb),max(x for x,_ in bb),max(y for _,y in bb))
        q=[k for l in X for k in [l.get('native') or l['name']] if k in sp or l.get('route') or '登録がない' in l['name'] and not re.search('登録がない(鉄道|計画)',l['name'])]+[t[0]+'の路面電車' for t in tc]+[ot]
        ls=[x for x in o if LineString(x[1]).intersects(B)]
        cut=f'[{Z[r]}]'
        O=dict(script='en',native='現地の表記',clipShrink=0,lines=L,stations=S,dropStations=sorted(ng),near=[dict(match=tm,cities=[[t[0]+'の路面電車',float(t[1]),float(t[2])] for t in tc],other=ot,radius=.45)],assign=[dict(match='(?!(?:'+'|'.join(map(re.escape,sorted(set(q))))+')$).*',lines=ls,tol=.02)],drop=[],addRaw=[{k:v for k,v in a.items() if k!='r'} for a in RAW if a['r']==r])
        for l in X:
            k=l.get('native') or l['name']
            if k in L or '登録がない' in l['name'] or re.fullmatch(tm,k): continue
            p=[x.strip(' .,') for x in re.split(r'\s+[-–—/→]+\s*|\s*[-–—/→]+\s+|[–—]',re.sub(r'\(.*?\)|(?i:железнодорожная линия:?|железная дорога|ж/д|[Рр]азобранная|\d+/\d+|линия|ветка|направление|railway|line|участок)','',k)) if x.strip(' .,')][:3]
            z=[K(x) if re.search('[А-Яа-я]',x) else None for x in p]
            if all(z) and len(z)>1: L[k]=dict(name='〜'.join(z)+'線',color=col(k),text='OpenStreetMapに登録されている線の、上の幹線・支線からはなれた区間です。',src=[RW]);auto.append((k,L[k]['name']))
            else: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='駅を通らない近道や、列車が行きちがうための線など、短い区間をまとめたものです。');auto.append((k,'短'))
        wr=lambda:json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        wr();Q={x['name']:sum(LineString(p['coords']).length for p in x['paths'])*85 for x in localize.apply(R+'..',r,json.load(open(R+f'regions/{r}.osm.json')))};keep=[]
        for k,n in auto:
            if n!='短' and Q.get(n,0)<25: L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='駅を通らない近道や、列車が行きちがうための線など、短い区間をまとめたものです。')
            elif n!='短': keep.append((k,n,round(Q[n])))
            else: keep.append((k,'短')) if 0 else None
        wr();print('##',r,'駅',len(S),'読めない',sorted(ng)[:20],'\n 自動',keep)
if __name__=='__main__': main(sys.argv[1:] or list(Z))
