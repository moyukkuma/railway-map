"""src/overrides/<地域>.json の内容で、OSMから取り込んだ路線に日本語名・旧名・歴史を付ける（build.py から呼ばれる）。
もとの src/regions/<地域>.osm.json は書き換えないので、OSMを取り込み直しても付けた内容は消えない。
 lines   : 現地名 → name / color / text / wiki / nickname      stations: 現地名 → name / old（昔の駅名）/ rank
 drop    : 消す路線（隣の国の線など）                           add     : 駅と駅を結んで概略で描き足す線"""
from hangul import kana
import json,math,os,re,hashlib
from shapely.geometry import LineString,MultiLineString,Point,shape
from shapely.prepared import prep
from shapely.ops import linemerge,unary_union
Z='豐臺灣鐵萬華龍雙園圍區來歸會關驛廣縣澤溪鷄嶺櫻樓樹醫藥學實寶國圓當處號蘆舊體鹽麥黃點齊莊勝勞榮橫樂權歡歷歲氣沒淺淨滿潛濱濕瀧燒狀畫疊發眞稱經續總綠緣縱聲聽腦臟藝虛蟲觀譯證變讓賣輕邊郞鄕錢鎭鑄鑛隨靈靜顯餘驗髮鷗齒德惠內兩冷劍勸嚴圖團壓增壽奧寬對專將尙屬峯峽巖帶廢廳應戰拂收數斷晚條步淸溫爲甁產硏碎禮祕靑兒隱曺煕溏眾敎舘強靈瀋韓澁營舍佛莖藏衞戶曆黑爐豫寢煉壤穩濟假彌盡龜榮擴'
J='豊台湾鉄万華龍双園囲区来帰会関駅広県沢渓鶏嶺桜楼樹医薬学実宝国円当処号蘆旧体塩麦黄点斉荘勝労栄横楽権歓歴歳気没浅浄満潜浜湿滝焼状画畳発真称経続総緑縁縦声聴脳臓芸虚虫観訳証変譲売軽辺郎郷銭鎮鋳鉱随霊静顕余験髪鴎歯徳恵内両冷剣勧厳図団圧増寿奥寛対専将尚属峰峡巌帯廃庁応戦払収数断晩条歩清温為瓶産研砕礼秘青児隠曹熙溏衆教館強霊瀋韓渋営舎仏茎蔵衛戸暦黒炉予寝錬壌穏済仮弥尽亀栄拡'
assert len(Z)==len(J)
SIMP=str.maketrans('厅义镇长门间闸阳马连运达罗细线边乌车东区图开庆荣场龟丰','庁義鎮長門間閘陽馬連運達羅細線辺烏車東区図開慶栄場亀豊')
T=str.maketrans(dict(zip(Z,J)))
jn=lambda s:s.translate(SIMP).translate(T).strip(' ()（）').replace(' ','')
HG=re.compile('[가-힣]')
def d(a,b): return math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])
def order(ss):
    """駅を線路に沿った順に並べる（端から近い順にたどり、交差をほどく）"""
    n=len(ss)
    if n<3: return ss
    P=[s['ll'] for s in ss];D=[[d(a,b) for b in P] for a in P]
    i=max(range(n),key=lambda i:max(D[i]));o=[i];left=set(range(n))-{i}
    while left: j=min(left,key=lambda j:D[o[-1]][j]);o.append(j);left.remove(j)
    go=True;k=0
    while go and k<60:
        go=False;k+=1
        for a in range(-1,n-2):
            for b in range(a+2,n):
                x=(D[o[a]][o[b]] if a>=0 else 0)+(D[o[a+1]][o[b+1]] if b+1<n else 0);y=(D[o[a]][o[a+1]] if a>=0 else 0)+(D[o[b]][o[b+1]] if b+1<n else 0)
                if x<y-1e-9: o[a+1:b+1]=o[a+1:b+1][::-1];go=True
    return [ss[i] for i in o]
def apply(root,region,ls):
    f=f'{root}/src/overrides/{region}.json'
    if not os.path.exists(f): return ls
    O=json.load(open(f));SO=O.get('stations',{});LO=O.get('lines',{});miss=set();c=f'{root}/src/clip/{region}.geojson';CL=prep(shape(json.load(open(c))).buffer(-O.get('clipShrink',.014))) if os.path.exists(c) else None
    han={s.get('native') or s['name']:jn(s['han']) for L in ls for b in L['branches'] for s in b['stations'] if s.get('han') and not HG.search(s['han'])}
    def sta(s,line=None):
        k=s.get('native') or s['name'];v=SO.get(k,{});own=jn(s['han']) if s.get('han') and not HG.search(s['han']) else None
        if O.get('prefer')=='ja' and not HG.search(s['name']):   # 登録済みの日本語名を優先。「フェギ(回基)」のような形は漢字だけにする
            q=re.search('[(（]([^)）]+)',s['name']);q=q[1] if q else s['name'];own=jn(re.sub('駅$','',q))
        old=v.get('old') if not v.get('on') or line in v['on'] else None;n=(jn(s['name']) if s.get('jw') else None) or v.get('name') or own or han.get(k) or (jn(s['name']) if not HG.search(s['name']) else k)
        if HG.search(n): n=kana(re.sub(r'\(.*?\)|역$','',n).strip()) or n
        if O.get('script')=='zh': n=re.sub(r'\s*[/]?\s*[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff\u0f00-\u0fff\u1800-\u18af\u200b-\u200f].*$','',n) or n;n=re.sub(r'\s*(駅|站)?[（(](廃止|廃棄|在建|予留|預留|建設中|規劃中|規画中|計画中|预留|予留|封閉改造中|待建|暂定|暫定|建设中|未開通)[)）]$','',n)
        r=dict(name=n,ll=s['ll'],status='abolished' if '폐지' in k else s['status'],rank=v.get('rank',s['rank']),_k=k,_x=(k,s.get('en')))
        y=kana(re.sub(r'\(.*?\)|역$','',k).strip())
        if y and HG.search(k) and y!=n and O.get('script')!='zh': r['kana']=y
        r['note']='、'.join(x for x in[f"旧名は{old}" if old and old!=n else '',f"{O['native']}：{k.replace('(폐지)','')}" if k!=n and k!=n+'駅' else ''] if x)
        return r
    city=lambda L:any(w in LO.get(L.get('native') or L['name'],{}).get('name','') for w in('地下鉄','路面電車'));CITY={}
    for L in ls:
        if city(L):
            for b in L['branches']:
                for s in b['stations']: CITY.setdefault(s.get('native') or s['name'],[]).append(s['ll'])
    for r in O.get('cut',[]):   # 別の街の同じ番号の地下鉄がまとまっているとき、目印の駅が入っている運転系統ごとに分ける
        new=[]
        for L in ls:
            if (L.get('native') or L['name'])!=r['line']: new.append(L);continue
            gs=[(n,[b for b in L['branches'] if any((s.get('native') or s['name'])==m for s in b['stations'])]) for n,m in r['groups']]
            gs=[(n,bs,[LineString([s['ll'] for s in b['stations']]) for b in bs if len(b['stations'])>1]) for n,bs in gs if bs];pp={n:[] for n,_,_ in gs}
            for q in L['paths']:
                m=LineString(q['coords']).interpolate(.5,normalized=True);pp[min(gs,key=lambda g:min((l.distance(m) for l in g[2]),default=9))[0]].append(q)
            for n,bs,_ in gs: pp[n] and new.append(dict(L,name=n,native=n,han=None,paths=pp[n],branches=bs))
        ls=new
    for r in O.get('near',[]):   # 街ごとに分ける（同じ番号の路面電車などが、街をまたいで混ざらないように）。重なった線路は1本にする
        H={};new=[]
        for L in ls:
            if not re.fullmatch(r['match'],L.get('native') or L['name']): new.append(L);continue
            for p in L['paths']:
                m=p['coords'][len(p['coords'])//2];z=min(((d(m,c[1:3]),c[0]) for c in r['cities']),default=(9,''));h=H.setdefault((z[1] if z[0]<r.get('radius',.6) else r['other'],p['status']),dict(L=L,ps=[],st={}));h['ps'].append(p)
            for b in L['branches']:
                for s in b['stations']:
                    z=min(((d(s['ll'],c[1:3]),c[0]) for c in r['cities']),default=(9,''));H.setdefault((z[1] if z[0]<r.get('radius',.6) else r['other'],s['status']),dict(L=L,ps=[],st={}))['st'].setdefault(s.get('native') or s['name'],s)
        for (n,s),h in H.items():
            if not h['ps']: continue
            u=unary_union([LineString(p['coords']) for p in h['ps']]);u=linemerge(u) if u.geom_type=='MultiLineString' else u;L=dict(h['L'],name=n,native=n,han=None,en=None,status=s,paths=[dict(status=s,coords=[list(c) for c in g.coords]) for g in getattr(u,'geoms',[u])],branches=[dict(title='停留所',stations=list(h['st'].values()))] if h['st'] else []);L.pop('route',None);L.pop('trunk',None);new.append(L)
        ls=new
    for r in O.get('assign',[]):   # 名前のない長い線のまとまりを、見本の線（名前と座標）のいちばん近いものごとに切り分ける
        from shapely.strtree import STRtree
        ref=[LineString(c) for _,c in r['lines']];nm=[n for n,_ in r['lines']];tol=r.get('tol',.02);TT=STRtree(ref);new=[]
        def who(q):
            z=sorted((ref[i].distance(q),i) for i in TT.query(q.buffer(tol)));z=[x for x in z if x[0]<tol]
            return min(i for v,i in z if v<z[0][0]+.0006) if z else None
        for L in ls:
            if not re.fullmatch(r['match'],L.get('native') or L['name']) or L['status'] in r.get('skip',()): new.append(L);continue
            H={}
            for p in L['paths']:
                c=p['coords'];runs=[]
                for u,w in zip(c,c[1:]):
                    k=who(Point((u[0]+w[0])/2,(u[1]+w[1])/2))
                    if runs and runs[-1][0]==k: runs[-1][1].append(w)
                    else: runs.append([k,[u,w]])
                m=[]
                for k,q in runs:   # 1kmに満たない切れ端は前の線に入れる
                    if m and (m[-1][0]==k or sum(d(a,b) for a,b in zip(q,q[1:]))<.009): m[-1][1]+=q[1:]
                    else: m.append([k,q])
                if len(m)>1 and sum(d(a,b) for a,b in zip(m[0][1],m[0][1][1:]))<.009: m[1][1]=m[0][1]+m[1][1][1:];m=m[1:]
                for k,q in m: H.setdefault(k,[]).append(dict(p,coords=q))
            st={}
            for b in L['branches']:
                for x in b['stations']: st.setdefault(who(Point(x['ll'])),[]).append(x)
            for k,ps in H.items():
                br=[dict(title='駅',stations=st[k])] if st.get(k) else []
                new.append(dict(L,paths=ps,branches=br) if k is None else dict(L,name=nm[k],native=nm[k],han=None,paths=ps,branches=br))
        ls=new
    for r in O.get('split',[]):   # 名前のない線のまとまりから、場所で分かるものを取り出して名前を付ける
        new=[]
        for L in ls:
            if not re.fullmatch(r['match'],L.get('native') or L['name']) or r.get('status') and L['status']!=r['status']: new.append(L);continue
            hit=lambda x,y:r['box'][0]<=x<=r['box'][2] and r['box'][1]<=y<=r['box'][3]
            if r.get('clip'):   # 1本につながった線を、枠の境目で切る
                q=[]
                for p in L['paths']:
                    run=[p['coords'][0]]
                    for u,w in zip(p['coords'],p['coords'][1:]):
                        run.append(w)
                        if hit(*u)!=hit(*w): q.append(dict(p,coords=run));run=[w]
                    len(run)>1 and q.append(dict(p,coords=run))
                L=dict(L,paths=q)
            mid=lambda p:LineString(p['coords']).interpolate(.5,normalized=True);a=[p for p in L['paths'] if hit(mid(p).x,mid(p).y)];st=[s for b in L['branches'] for s in b['stations'] if hit(*s['ll'])]
            if a: new.append(dict(L,name=r['name'],native=r['name'],han=None,paths=a,branches=[dict(title='駅',stations=st)]))
            z=[p for p in L['paths'] if not hit(mid(p).x,mid(p).y)]
            if z: new.append(dict(L,paths=z,branches=[dict(b,stations=[s for s in b['stations'] if not hit(*s['ll'])]) for b in L['branches']]))
        ls=new
    f2=f'{root}/src/overrides/{region}.auto.json'   # 名前のない廃線の割り当て（tools/unnamed_1〜4 が作る）。線の真ん中の点で見分ける
    if os.path.exists(f2):
        A=json.load(open(f2));LO={**LO,**{a['name']+'#':{k:v for k,v in a.items() if k!='points'} for a in A}};at={tuple(q):a['name']+'#' for a in A for q in a['points']};new=[]
        for L in ls:
            if '登録がない廃線' not in L['name']: new.append(L);continue
            H={}
            for p in L['paths']: c=p['coords'][len(p['coords'])//2];H.setdefault(at.get((round(c[0],5),round(c[1],5))),[]).append(p)
            for n,ps in H.items(): new.append(dict(L,paths=ps) if n is None else dict(L,name=n,native=n,han=None,paths=ps,branches=[]))
        ls=new
    for n,q in O.get('addStations',{}).items():   # 線はあるが駅の登録がない廃線に、町の位置をもとに駅を足す（線の上のいちばん近い点に置く）
        for L in ls:
            if (L.get('native') or L['name'])!=n: continue
            g=MultiLineString([p['coords'] for p in L['paths']]);b=[]
            for x,ll,*z in q:
                if z and z[0]!=L['status']: continue
                c=g.interpolate(g.project(Point(ll)));dd=d(ll,(c.x,c.y))*111
                if dd>4: print('駅が線から遠い',n,x,round(dd,1));continue
                b.append(dict(name=x,native=x,ll=[round(c.x,5),round(c.y,5)],status=L['status'],rank=2))
            L['branches']=L['branches'] or [dict(title='駅',stations=[])];L['branches'][0]=dict(L['branches'][0],stations=L['branches'][0]['stations']+b)
    G={}
    for L in ls:
        k=L.get('native') or L['name']
        if k not in LO and L['name'] in LO: k=L['name']
        if k in O.get('drop',[]): continue
        un='登録がない' in L['name'];v=LO.get(k,{});n=v.get('name')
        if not n:
            h=L.get('han') or '';q=k[:-1] if k.endswith('선') else k
            n=L['name'] if un else jn(h) if h and not HG.search(h) else han[q]+'線' if q in han else jn(L['name'])
            if HG.search(n): miss.add('線:'+k);n=re.sub('ソン$','線',kana(n))
        if v.get('status')=='dead': L=dict(L,status='abolished',paths=[dict(p,status='abolished') for p in L['paths']],branches=[dict(b,stations=[dict(x,status='abolished') for x in b['stations']]) for b in L['branches']]);L.pop('trunk',None);v=dict(v,status=None)   # OSMでは建設中・現役でも、実際は廃線
        if v.get('status')=='unbuilt': L=dict(L,status='unbuilt',paths=[dict(p,status='unbuilt') for p in L['paths']],branches=[dict(b,stations=[dict(x,status='unbuilt') for x in b['stations']]) for b in L['branches']])
        if v.get('status') or un and O.get('unnamed') and L['status']=='active' and '地下鉄' not in L['name'] and 'レール' not in L['name'] and '路面電車' not in L['name']:   # 旅客列車のない線を貨物線にする
            z=v.get('status') or O['unnamed'];L=dict(L,status=z if L['status']=='active' else L['status'],paths=[dict(p,status=z) if p['status']=='active' else p for p in L['paths']]);L.pop('trunk',None)
            if z=='construction': L['branches']=[dict(b,stations=[dict(x,status=z) if x['status']=='active' else x for x in b['stations']]) for b in L['branches']]
        if un and CL: L=dict(L,paths=[p for p in L['paths'] if CL.contains(LineString(p['coords']).interpolate(.5,normalized=True))])
        dead=L['status']=='abolished'
        e=G.setdefault((n,dead),dict(L,name=n,paths=[],branches=[],_s={},_n=[],_o=[]))
        e['paths']+=L['paths'];un or k.split('|')[-1] in e['_n'] or e['_n'].append(k.split('|')[-1])
        for x in L['operator'].split('、'): x and x not in e['_o'] and e['_o'].append(x)
        e.setdefault('_st',[]).append(L['status'])
        if L.get('trunk'): e['trunk']=True
        km=sum(LineString(p['coords']).length for p in L['paths']);e['_hs']=e.get('_hs',0)+km*(1 if L.get('hsr') else -1)   # 長さの半分より多くが高速の線なら、高速鉄道とする
        if v.get('color'): e.update(color=v['color'],colorSource='custom')
        for a in('text','nickname','wiki','src','future','operator','more'):
            if v.get(a): e[a]=[dict(when='予定',text=v[a])] if a=='future' and isinstance(v[a],str) else v[a]
        if L.get('route'):   # 運転系統の停車順がある路線は、その順番のまま使う
            many=v.get('branch')
            for i,b in enumerate(L['branches']):
                q=[sta(s,k) for s in b['stations'] if (s.get('native') or s['name']) not in O.get('dropStations',[])];e.setdefault('_r',[]).append([(many if not i else many+' '+b['title']) if many else b['title'],q])
            continue
        for b in L['branches']:
            for s in b['stations']:
                if (s.get('native') or s['name']) in O.get('dropStations',[]): continue
                if (s.get('native') or s['name']) in v.get('notHere',[]): continue   # すぐ近くを通るだけの駅
                # 地下鉄・路面電車の駅が、すぐそばを通る鉄道の駅に混ざらないようにする
                if not city(L) and any(d(s['ll'],q)<.006 for q in CITY.get(s.get('native') or s['name'],())): continue
                s=sta(s,k)
                e['_s'].setdefault(s['_k'],s)
    named={k for (n,dd),e in G.items() if '登録がない' not in n for k in e['_s']};out=[]
    for (n,dead),e in G.items():
        un='登録がない' in n;alive=(n,False) in G
        if not e['paths']: continue
        if dead and alive and not un: e['name']=n+'（廃止区間）';e.pop('trunk',None);e.pop('future',None);e.pop('nickname',None)
        e['status']=min(e.pop('_st'),key=lambda x:['active','freight','construction','planned','unbuilt','abolished'].index(x))
        u=[]
        for s in e['_s'].values():   # 表記だけ違う同じ駅（대구／대구역 など）を1つにする
            if not any(o['name']==s['name'] and d(o['ll'],s['ll'])<.006 for o in u): u.append(s)
        e['_s']={i:s for i,s in enumerate(u)}
        ss=order([s for s in e.pop('_s').values() if not(un and s['_k'] in named)])
        g=MultiLineString([p['coords'] for p in e['paths']]);ss=[s for s in ss if g.distance(Point(s['ll']))<.01]   # 線から離れた駅は除く
        for s in ss: s.pop('_k')
        rb=e.pop('_r',None)
        if rb:
            br=[];seen=set()
            if any(t_=='駅' for t_,q in rb): rb.sort(key=lambda b:(b[0]!='駅',-len(b[1])))
            else: rb.sort(key=lambda b:b[0])
            for t_,q in rb:
                for s in q: s.pop('_k',None)
                nw=[s['name'] for s in q if s['name'] not in seen]
                if not nw or (t_ in('駅','支線・ほかの系統の駅') and br and len(nw)<1): continue
                br.append(dict(title=t_ if br or t_!='支線・ほかの系統の駅' else '駅',stations=q));seen.update(s['name'] for s in q)
            ex=[s for s in ss if s['name'] not in seen and s['status'] in('construction','planned')]
            if ex: br.append(dict(title='計画・建設中の区間の駅',stations=ex))
            u=unary_union([LineString(p['coords']) for p in e['paths'] if p['status']=='active']);u=linemerge(u) if u.geom_type=='MultiLineString' else u
            e['paths']=[dict(status='active',coords=[list(c) for c in g_.coords]) for g_ in(u.geoms if u.geom_type=='MultiLineString' else [u])]+[p for p in e['paths'] if p['status']!='active']
        elif O.get('script')=='zh' and e['status'] in('construction','planned'): ss=[s for s in ss]
        nat=e.pop('_n');e['_x']=nat[:5];e['operator']=e['operator'] if any(LO.get(x,{}).get('operator') for x in nat) else '朝鮮鉄道省' if region=='kp' and not dead and not un and e['kind']=='rail' and '地下鉄' not in n and '路面電車' not in n and 'ケーブル' not in n and 'モノレール' not in n else '、'.join(dict.fromkeys(x for x in(O.get('ops',{}).get(x,x) for y in e['_o'] for x in y.split(';')) if not HG.search(x)));e.pop('_o')
        t=e.pop('text','');w=e.pop('wiki',[]) or [];src=e.pop('src',[]) or []
        if un: t={'廃線':'OpenStreetMapに名前なしで登録されている廃線をまとめたものです。','狭軌':'OpenStreetMapに名前なしで登録されている狭軌の線をまとめたものです。鉱山などの専用線が多く含まれます。'}.get('廃線' if '廃線' in n else '狭軌' if '狭軌' in n else '','OpenStreetMapに名前なしで登録されている線をまとめたものです。工場や鉱山への専用線、駅の側線などを含みます。')
        elif dead and alive: t=f'{n}のうち、いまは使われていない区間です。'+t
        m=e.pop('more','');t=t+('' if t.endswith('。') or not t else '。')+m if m else t
        e['summary']=t+('' if t.endswith('。') or not t else '。')+('' if dead or n.startswith('雲山線') or '地下鉄' in n or '路面電車' in n else O.get('note',''))
        if not e['summary']: e['summary']='OpenStreetMapから取り込んだ線です。' if not dead else 'OpenStreetMapで廃線として登録されている線です。廃止の時期は分かっていません。'
        x=sorted((k for k in nat if HG.search(k)),key=lambda k:(k[:1] in '구옛(' ,len(k)))[:2 if len(nat)<3 else 1]
        if x and not e.get('nickname'): e['nickname']='、'.join(dict.fromkeys(x)) if len(x)<3 else x[0]
        elif x: e['nickname']+='　'+x[0]
        e['branches']=br if rb else [dict(title='駅（もう使われていない駅を含む）' if dead else '駅',stations=ss)] if ss else []
        e['sources']=[['OpenStreetMap（ODbL）','https://www.openstreetmap.org/copyright']]+[[u.rsplit('/',1)[1].replace('_',' ')+' - Wikipedia',u] for u in w]+src
        if region=='kp' and n=='金剛山電気鉄道': e['sources'].append(['金剛山電気鉄道 - Wikipedia','https://ja.wikipedia.org/wiki/%E9%87%91%E5%89%9B%E5%B1%B1%E9%9B%BB%E6%B0%97%E9%89%84%E9%81%93'])
        e['id']=f"{region}-{hashlib.sha1((n+str(dead)).encode()).hexdigest()[:8]}"
        hs=e.pop('_hs',0)>0 and not re.search('短い線|近道|引込線|車庫|時刻表の番号|貨物|ハウトレイン|エアポート|BTS|試験線|登録がない',n) or bool(re.search('高速(?:新)?線|LGV|HSL',n)) and not re.search('バス|連結線|計画中',n)
        e.pop('hsr',None)
        if hs and e['status'] in('active','construction','planned'): e['hsr']=True
        for k in('native','han','en','route'): e.pop(k,None)
        out.append(e)
    raw={s.get('native') or s['name']:s for L in ls for b in L['branches'] for s in b['stations']}
    for a in O.get('add',[]):
        ss=[sta(raw[k]) for k in a['via']]
        for s in ss: s.pop('_k')
        out.append(dict(id=f"{region}-{hashlib.sha1(a['name'].encode()).hexdigest()[:8]}",name=a['name'],nickname=a.get('nickname',''),operator=a['operator'],kind='rail',color=a['color'],colorSource='custom',status=a['status'],region=region,summary=a['text'],paths=[dict(status=a['status'],approx=True,coords=[s['ll'] for s in ss])],branches=[dict(title='両端の駅',stations=ss)],sources=[[u.rsplit('/',1)[1].replace('_',' ')+' - Wikipedia',u] for u in a['wiki']]))
    for a in O.get('addRaw',[]):   # OSMに無い線を、駅の位置を指定して概略で描く
        out.append(dict(id=f"{region}-{hashlib.sha1(a['name'].encode()).hexdigest()[:8]}",name=a['name'],operator=a['operator'],kind='rail',color=a['color'],colorSource='custom',status=a['status'],region=region,summary=a['text'],paths=[dict(status=a['status'],approx=True,coords=a.get('coords') or [c for _,c in a['stations']])],branches=[dict(title='駅（概略の位置）' if a['status']=='active' else '駅跡（概略の位置）',stations=[dict(name=n,ll=c,status=a['status'],rank=2) for n,c in a['stations']])],sources=a.get('src') or []))
    if miss: print(f'日本語名が付いていないもの（{region}）:',len(miss),' '.join(sorted(miss)))
    return out
