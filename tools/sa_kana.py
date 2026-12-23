"""南アジアの地名の読み。英字のつづり（ベンガル語・シンハラ語・タミル語・ヒンディー語など）とベンガル文字をカタカナにする。"""
import re
from make_sea_overrides import ROW
from make_sea2_overrides import rom,I0
ROW.setdefault('sh',['シャ','シ','シュ','シェ','ショ']);ROW.setdefault('jj',['ジャ','ジ','ジュ','ジェ','ジョ'])
B={'b':'b','bh':'b','ch':'ch','chh':'ch','c':'k','ck':'k','d':'đ','dh':'đ','g':'g','gh':'g','h':'h','j':'jj','jh':'jj','k':'k','kh':'k','l':'l','m':'m','n':'n','p':'p','ph':'f','q':'k','r':'r','rh':'r','s':'s','sh':'sh','t':'t','th':'t','v':'w','w':'w','y':'y','z':'z','f':'f','x':'k','ny':'nh','gn':'nh'}
P={'b':'ブ','bh':'ブ','d':'ドゥ','dh':'ドゥ','g':'グ','gh':'グ','k':'ク','kh':'ク','p':'プ','ph':'フ','t':'トゥ','th':'トゥ','s':'ス','sh':'シュ','m':'ム','f':'フ','c':'ク'}
SI={k:(v,'') for k,v in B.items()}
for a,z in P.items():
    for b in 'rlwyvmn' if a in('s','sh') else 'rlwyv': SI[a+b]=({'v':'w'}.get(b,b),z)
SI['kw']=SI['kv']=('w','ク')
SV={k:tuple(v.split('/')) for k,v in (x.split(':') for x in 'a:a/ aa:a/ー i:i/ ee:i/ー ea:i/ー ii:i/ー u:u/ oo:u/ー uu:u/ー e:e/ o:o/ ai:a/イ au:a/ウ ou:o/ウ oi:o/イ ei:e/イ'.split())}
SF={'nk':'ンク','nd':'ンド','nt':'ント','nj':'ンジ','nch':'ンチ','nc':'ンチ','ng':'ン','n':'ン','m':'ム','k':'ク','kh':'ク','t':'ト','th':'ト','p':'プ','ph':'フ','b':'ブ','bh':'ブ','d':'ド','dh':'ド','g':'グ','gh':'グ','l':'ル','r':'ル','rh':'ル','s':'ス','sh':'シュ','ch':'チ','chh':'チ','j':'ジ','jh':'ジ','z':'ズ','f':'フ','v':'ヴ','w':'ウ','y':'イ','h':'','ck':'ック','q':'ッ','x':'クス','c':'ク','rt':'ルト','rd':'ルド','rn':'ルン','rm':'ルム','ld':'ルド','lt':'ルト','st':'スト','rj':'ルジ','rk':'ルク','lm':'ルム','ls':'ルス','ns':'ンス','ts':'ツ','ks':'クス'}
SI['x']=('sh','');SI['c']=('ch','');SF['x']='シュ';SF['c']='チ'
for b in 'rlwyvmn': SI['x'+b]=({'v':'w'}.get(b,b),'シュ')
def word(w):
    """th・sh・ch などの2文字を先に1文字（t・x・c）に直してから読む"""
    s=re.sub('[^a-z]','',w.lower()).replace('x','ks');s=s.replace('ck','kk');s=re.sub('c(?!h)','k',s)
    s=re.sub('tch|cch|kch(?=h)','ch',s) if 'tch' in s else s.replace('cch','ch')
    s=re.sub('chh?','c',s);s=re.sub('sh','x',s);s=re.sub('ph','f',s);s=re.sub('([tdkgbjr])h',r'\1',s)
    s=re.sub('(?<=[^aeiou])y$','i',s);s=re.sub(r'([kpdgbtjs])\1',r'q\1',s)
    for a,b in(('ll','l'),('mm','nm'),('rr','r'),('nq','n')): s=s.replace(a,b)
    x=rom(s,SI,SV,SF)
    return re.sub('ム(?=[バビブベボパピプペポ])','ン',x) if x else x
# ---- ベンガル文字 ----
BC=dict(zip('কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ','k k g g ng ch ch jj jj n t t đ đ n t t đ đ n p f b b m Y r l sh sh s h'.split()));BC.update({'\u09dc':'r','\u09dd':'r','\u09df':'y','\u09ce':'t'})
BS={'\u09cb':'o','\u09cc':'ou','া':'a','ি':'i','ী':'i','ু':'u','ূ':'u','ৃ':'ri','ে':'e','ৈ':'oi','ো':'o','ৌ':'ou'};BV=dict(zip('অআইঈউঊঋএঐওঔ','ア ア イ イ ウ ウ リ エ オイ オ オウ'.split()))
BE={'k':'ク','g':'グ','ng':'ン','ch':'チ','jj':'ジ','n':'ン','t':'ト','đ':'ド','p':'プ','f':'フ','b':'ブ','m':'ム','r':'ル','l':'ル','sh':'シュ','s':'ス','h':'フ','y':'イ'}
def bengali(w):
    for a,b in(('\u09a1\u09bc','\u09dc'),('\u09a2\u09bc','\u09dd'),('\u09af\u09bc','\u09df'),('\u09c7\u09be','\u09cb'),('\u09c7\u09d7','\u09cc')): w=w.replace(a,b)
    u=[]   # [子音, 母音(None=文字だけ)]
    i=0
    while i<len(w):
        c=w[i]
        if c in BC:
            v='A'
            if i+1<len(w) and w[i+1] in BS: v=BS[w[i+1]];i+=1
            elif i+1<len(w) and w[i+1]=='্': v='';i+=1
            u.append([BC[c],v])
        elif c in BV: u.append(['V',BV[c]])
        elif c=='ং': u.append(['V','ン'])
        i+=1
    o='';pv=False
    for n,(c,v) in enumerate(u):
        if c=='V': o+=v;pv=True;continue
        if v=='A':
            nx=u[n+1] if n+1<len(u) else None
            cj=n and u[n-1][1]=='' and u[n-1][0]!='V'
            if nx is None and not cj or pv and nx and nx[0]!='V' and nx[1] not in('','A') and not cj: v=''
            else: v='a'
        if c=='Y': c='y' if n and u[n-1][1]=='' and v else 'jj'
        if v=='': o+=BE[c]
        elif v=='ri': o+=ROW[c][1]+'リ'
        else: o+=ROW[c]['aiueo'.index(v[0])]+('イ' if v=='oi' else 'ウ' if v=='ou' else '')
        pv=v!=''
    return re.sub('ム(?=[バビブベボパピプペポ])','ン',o)
# ---- デーヴァナーガリー（ヒンディー語・マラーティー語） ----
DC=dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ','k k g g ng ch ch jj jj n t t đ đ n t t đ đ n p f b b m y r l w sh sh s h r'.split()));DC.update({'ड़':'r','ढ़':'r','क़':'k','ज़':'z','फ़':'f'})
DV={'ा':'aー','ि':'i','ी':'iー','ु':'u','ू':'uー','ृ':'ri','े':'eー','ै':'ai','ो':'oー','ौ':'au','ॉ':'oー','ॅ':'a'};DI={'अ':'ア','आ':'アー','इ':'イ','ई':'イー','उ':'ウ','ऊ':'ウー','ऋ':'リ','ए':'エー','ऐ':'アイ','ओ':'オー','औ':'アウ','ऑ':'オー'}
ROW.setdefault('v',['ヴァ','ヴィ','ヴ','ヴェ','ヴォ'])
def devanagari(w):
    for a,b in(('\u0921\u093c','ड़'),('\u0922\u093c','ढ़'),('\u0915\u093c','क़'),('\u091c\u093c','ज़'),('\u092b\u093c','फ़')): w=w.replace(a,b)
    for a,b in(('नगर','ナガル'),('गंज','ガンジ'),('गढ़','ガル'),('पुरम','プラム'),('पुर','プル'),('बाद','バード'),('गाँव','ガーオン'),('गांव','ガーオン')):   # よくある地名の後ろの部分
        if w.endswith(a) and len(w)>len(a)+1: h=devanagari(w[:-len(a)]+('ा' if 0 else ''));return (h or '')+b
    ks=sorted(DC,key=len,reverse=True);u=[];i=0
    while i<len(w):
        k=next((c for c in ks if w.startswith(c,i)),None)
        if k:
            i+=len(k);v='A'
            if i<len(w) and w[i] in DV: v=DV[w[i]];i+=1
            elif i<len(w) and w[i]=='्': v='';i+=1
            u.append([DC[k],v])
            continue
        c=w[i];i+=1
        if c in DI: u.append(['V',DI[c]])
        elif c in 'ंँ': u.append(['V','ン'])
    if not u: return None
    if u[-1][1]=='A' and u[-1][0]!='V' and len(u)>1 and not(u[-2][1]=='' and u[-2][0]!='V' and u[-1][0] in 'yrlw'): u[-1][1]=''
    for n in range(len(u)-2,0,-1):   # 語の中の弱い「ア」が落ちる所
        c,v=u[n]
        if v=='A' and c!='V' and (u[n-1][0]=='V' or u[n-1][1]!='') and u[n-1][1]!='ン' and u[n+1][0]!='V' and u[n+1][1]!='' : u[n][1]=''
    for n,(c,v) in enumerate(u):
        if c=='w' and v and (n==0 or v[0] in 'ie' and not(u[n-1][1]=='' and u[n-1][0]!='V')): u[n][0]='v'
    o=''
    for n,(c,v) in enumerate(u):
        if c=='V': o+=v;continue
        if v=='':
            nx=u[n+1][0] if n+1<len(u) else None
            if nx and (nx==c or c+nx in('kk','tt','đđ')) and c not in('n','m','l','r','s','sh','y','w'): o+='ッ'
            elif c=='m' and nx in('b','p','f','m'): o+='ン'
            elif c=='h' and nx: o+='フ'
            elif c in('t','đ') and nx in('r','w','y'): o+={'t':'ト','đ':'ド'}[c]
            else: o+={**BE,'z':'ズ','w':'ヴ','h':''}[c]
        elif v=='ri': o+=ROW[c][1]+'リ' if c in ROW else 'リ'
        else: o+=ROW[c]['aiueo'.index(v.replace('A','a')[0])]+(v[1:].replace('i','イ').replace('u','ウ'))
    o=re.sub('ー$','',o) if o.endswith('ー') and u[-1][1]=='aー' and len(u)>1 else o
    return re.sub('ム(?=[バビブベボパピプペポ])','ン',o.replace('ーー','ー').replace('ルル','ッル'))
DROP=r"\b(Rail(?:way)?|[Tt]rain|[Ss]ta(?:t)?ion|Staion|Railstation|Junction|Juncton|junction|station|railway|rail|Halt|Jct\.?|Rd|Road Station)\b|স্টেশন|ষ্টেশন|রেলওয়ে|রেল\b"
def name(k,e,X,join=''):
    """X は手書きの表（つづり→読み。語でも名前全体でもよい）"""
    for q in(e,k):
        if q and q in X: return X[q]
    q=e or k;q=re.split(r',|\(',q)[0]
    if q.strip() in X: return X[q.strip()]
    j='・ジャンクション' if re.search(r'\bJunct?i?on\b|\bJuncton\b|জংশন',q) else ''
    q=re.sub(DROP,'',q).replace('জংশন','').strip(" -.’'")
    if q in X: return X[q]+j
    o=[]
    for w in re.split(r"[\s\-–/]+",q):
        w=w.strip(".’'()")
        if not w: continue
        x=X.get(w) or (bengali(w) if re.search('[ঀ-৿]',w) else devanagari(w) if re.search('[ऀ-ॿ]',w) else w if re.fullmatch(r'[\dA-Z]+',w) else word(w))
        if not x: return None
        o.append(x)
    return join.join(o)+j if o else None
