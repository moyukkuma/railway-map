#!/usr/bin/env python3
"""駅名を英語（ローマ字）とひらがなでも探せるようにするための一覧 src/search-names.json を作る。
  python3 tools/search_names.py <japan.osm.pbf> <taiwan.osm.pbf>
 jp    … 日本・樺太・台湾の駅。名前 → [[経度,緯度,英語名,検索用の読み],…]（OpenStreetMapの name:en / name:ja-Hira）
 guess … つづりから機械的に作ったローマ字。検索にだけ使い、画面には出さない
要: osmium pykakasi pypinyin unidecode"""
import json,re,sys,glob,os,collections,math,osmium,pykakasi
from pypinyin import lazy_pinyin
from unidecode import unidecode
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
KKS=pykakasi.kakasi()
JP='hokkaido tohoku kanto chubu kinki chugoku shikoku kyushu karafuto taiwan'.split()
base=lambda n:re.sub(r'[（(\[].*?[）)\]]|〔.*?〕|駅$|停留[場所]$','',n.split(' ')[-1]).replace('ヶ','ケ').replace('臺','台').strip()
O=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if not any(k in t for k in('railway','disused:railway','abandoned:railway','razed:railway','historic:railway','public_transport')) or not n.location.valid(): return
        nm=t.get('name:ja') or t.get('name')
        if not nm: return
        nm=re.sub(r'\d+$','',nm)
        en=t.get('name:en') or t.get('name:ja-Latn') or t.get('name:ja_rm') or '';hi=t.get('name:ja-Hira') or t.get('name:ja_kana') or ''
        en=re.sub(r'(?i)[\s-]*(railway |train )?\b(station|sta\.?|stop)$','',en.split(';')[0]).strip();hi=re.sub('(えき)?[\\d\\s]*(\\(.*)?$','',hi).strip()
        if (en or hi) and base(nm):
            for q in {base(nm),base(t.get('name') or nm)}-{''}: O[q].append((n.location.lon,n.location.lat,en,hi))
for f in sys.argv[1:]: H().apply_file(f)
def kks(n):
    r=KKS.convert(n);return ''.join(x['hepburn'] for x in r),''.join(x['hira'] for x in r)
D=collections.defaultdict(list);st=collections.Counter()
for r in JP:
    for f in glob.glob(R+f'regions/{r}.*.json'):
        for L in json.load(open(f)):
            for b in L.get('branches',[]):
                for s in b['stations']:
                    n=s.get('label') or s['name'];x,y=s['ll'];d=lambda o:math.hypot((o[0]-x)*.8,o[1]-y)
                    if any(d(o)<.01 for o in D[n]): continue
                    c=sorted(O.get(base(n),[]) or O.get(base(s['name']),[]),key=d);near=[o for o in c if d(o)<.03]
                    if r=='taiwan' and not near:   # 字体がちがう駅（左営と左營）は、同じ場所で1字でも同じならその駅とみなす
                        near=sorted((o for q,v in O.items() if set(q)&set(base(n)) for o in v if o[2] and d(o)<.004),key=d)
                    en=next((o[2] for o in near if o[2]),'');hi=next((o[3] for o in near if o[3]),'') or s.get('kana') or '';hi=hi if re.fullmatch('[ぁ-ゖー・ \u3000ァ-ヶ]+',hi) else '';g=0
                    k,kh=kks(base(n) or n);X=[]   # X は検索にだけ使う（同じ字の別の駅の読み、機械で付けた読み）
                    if hi: X=[kks(hi)[0]]
                    elif en: X=[]
                    elif not c: X=[k]
                    else: X=sorted({o[2] or kks(o[3])[0] for o in c if (o[0]<123)==(x<123)})[:4] or [k]
                    if r=='taiwan' and not en: X.append(''.join(lazy_pinyin(base(n) or n)))
                    if not en and hi: en=kks(hi)[0].capitalize()
                    if not en: g=1;st['guess']+=1
                    st['all']+=1;D[n].append([round(x,3),round(y,3),en,' '.join(dict.fromkeys(X))])
G={}
for f in sorted(glob.glob(R+'regions/*.osm.json')):
    r=os.path.basename(f).split('.')[0]
    if r in JP: continue
    for L in json.load(open(f)):
        for s in [L]+[s for b in L.get('branches',[]) for s in b['stations']]:
            q=s.get('native') or ''
            if not s.get('en') and re.search('[^\x00-\u024f\u1e00-\u1eff\u2000-\u206f]',q) and q not in G and '|' not in q and not re.search('[ぁ-ヶ]',q):
                G[q]=' '.join(lazy_pinyin(q)) if re.search('[\u4e00-\u9fff]',q) else unidecode(q).replace("'",'').strip()
LN={}   # 日本の路線名
for r in JP:
    for f in glob.glob(R+f'regions/{r}.*.json'):
        for L in json.load(open(f)): LN[L['id']]=kks(re.sub('（.*?）','',L['name']))[0]
json.dump(dict(jp=dict(sorted(D.items())),guess=dict(sorted(G.items())),lines=dict(sorted(LN.items()))),open(R+'search-names.json','w'),ensure_ascii=False,separators=(',',':'))
print(st,len(G),len(LN))
