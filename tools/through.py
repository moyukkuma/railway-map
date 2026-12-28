"""直通運転の組（日本）。1行が「同じ列車が走り通す路線の並び」。路線名を番号に直して docs/through.json に書く。python3 tools/through.py
定期列車が走る組だけを入れる。路線名が地図にないときは止まる。"""
import json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T='''みなとみらい線 東急東横線 東京メトロ副都心線 西武有楽町線 西武池袋線
みなとみらい線 東急東横線 東京メトロ副都心線 東武東上線
東京メトロ有楽町線 西武有楽町線 西武池袋線
東京メトロ有楽町線 東武東上線
相鉄本線 相鉄いずみ野線 相鉄新横浜線 東急新横浜線 東急東横線 東京メトロ副都心線 東武東上線
相鉄本線 相鉄いずみ野線 相鉄新横浜線 東急新横浜線 東急目黒線 東京メトロ南北線 埼玉高速鉄道
相鉄本線 相鉄いずみ野線 相鉄新横浜線 東急新横浜線 東急目黒線 都営三田線
相鉄本線 相鉄新横浜線 相鉄・JR直通線 JR埼京線 JR川越線
東急田園都市線 東京メトロ半蔵門線 東武伊勢崎線 東武日光線
東京メトロ日比谷線 東武伊勢崎線 東武日光線
小田急小田原線 東京メトロ千代田線 JR常磐線
東京メトロ東西線 JR中央・総武線 東葉高速鉄道
京急本線 京急空港線 京急久里浜線 都営浅草線 京成押上線 京成本線 芝山鉄道
京急本線 京急空港線 都営浅草線 京成押上線 北総鉄道
京急空港線 京急本線 都営浅草線 京成押上線 京成成田空港線
都営新宿線 京王京王線 京王相模原線
東京臨海高速鉄道 JR埼京線 JR川越線
京成松戸線 京成千葉線
東武伊勢崎線 東武日光線 東武鬼怒川線 野岩鉄道会津鬼怒川線 会津鉄道
JR東海道本線 JR東北本線
JR東海道本線 JR高崎線
JR横須賀線 JR総武本線 JR内房線 JR外房線 JR成田線
JR京浜東北線 JR根岸線 JR横浜線
JR京葉線 JR内房線 JR外房線
JR中央線 JR青梅線
JR東海道本線 JR伊東線 伊豆急行
名古屋市営地下鉄鶴舞線 名鉄豊田線 名鉄犬山線
名古屋市営地下鉄上飯田線 名鉄小牧線
JR関西本線 伊勢鉄道 JR紀勢本線
JR上越線 北越急行ほくほく線 JR信越本線
しなの鉄道 JR信越本線
IRいしかわ鉄道線 あいの風とやま鉄道線
福井鉄道福武線 えちぜん鉄道三国芦原線
Osaka%Metro%御堂筋線 北大阪急行線
Osaka%Metro%中央線 近鉄けいはんな線
Osaka%Metro%堺筋線 阪急千里線 阪急京都本線
京都市営地下鉄烏丸線 近鉄京都線 近鉄奈良線
京都市営地下鉄東西線 京阪京津線
阪神本線 神戸高速東西線 山陽電鉄本線
阪神本線 阪神なんば線 近鉄難波線 近鉄大阪線 近鉄奈良線
阪急神戸本線 神戸高速東西線
JR東西線 JR片町線 JR福知山線
JR大阪環状線 JR阪和線 JR関西空港線
JR大阪環状線 JR関西本線
JR大阪環状線 JR桜島線
南海高野線 南海泉北線
福岡市地下鉄空港線 JR筑肥線
仙台空港アクセス線 JR東北本線
阿武隈急行 JR東北本線
IGRいわて銀河鉄道 JR花輪線
IGRいわて銀河鉄道 青い森鉄道
JR東海道新幹線 JR山陽新幹線
JR山陽新幹線 JR九州新幹線
JR東北新幹線 JR北海道新幹線
JR東北新幹線 JR上越新幹線
JR東北新幹線 JR上越新幹線 JR北陸新幹線
JR東北新幹線 JR奥羽本線（山形線）
JR東北新幹線 JR田沢湖線 JR奥羽本線'''
if __name__=='__main__':
    I=json.load(open(R+'/docs/data/index.json'))['catalogs'];N={}
    for i,c in enumerate(json.load(open(R+'/docs/data/cat.json'))):
        if I[i]['key'].endswith('.jp') or I[i]['region'] in 'hokkaido tohoku kanto chubu kinki chugoku shikoku kyushu'.split():
            for l in c:
                if l[2] in('active','partial'): N.setdefault(l[1],l[0])
    bad=[];o=[]
    for r in T.split('\n'):
        n=[x.replace('%',' ') for x in r.split(' ')];bad+=[x for x in n if x not in N];o.append([N.get(x) for x in n])
    if bad:
        import difflib
        for b in dict.fromkeys(bad): print('地図にない路線名',b,'→',[k for k in N if b[2:-1] in k][:6] or difflib.get_close_matches(b,N,5,.4))
        sys.exit(1)
    json.dump(o,open(R+'/docs/through.json','w'),separators=(',',':'));print(len(o),'組',len({x for r in o for x in r}),'路線')
