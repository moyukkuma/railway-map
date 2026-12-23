"""ルクセンブルクの日本語名の表。python3 tools/make_lu_overrides.py で src/overrides/lu.json に書き出す。"""
import json,re,os
import in_ways
from make_sea_overrides import WP,W
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
S=dict(x.split('=') for x in '''Alphonse Weicker=アルフォンス・ヴェイカー|Bascharage-Sanem=バシャラージュ・サネム|Belval Lycée=ベルヴァル・リセ|Belval-Rédange=ベルヴァル・レダンジュ|Belval-Université=ベルヴァル大学|Belvaux-Soleuvre=ベルヴォー・ソルーヴル|Berchem=ベルシェム|Bertrange-Strassen=ベルトランジュ・シュトラッセン|Bettembourg=ベッタンブール|Betzdorf=ベッツドルフ|Bois de Rodange=ボワ・ド・ロダンジュ|Burange=ビュランジュ|Capellen=カペレン|Cents-Hamm=ツェンツ・ハム|Clervaux=クレルヴォー|Colmar-Berg=コルマール・ベルク|Coque=コック（国立競技場）|Cruchten=クルフテン|Diekirch=ディーキルヒ|Differdange=ディフェルダンジュ|Dippach-Reckange=ディパッハ・レカンジュ|Doihl=ドイル|Doihl Galerie=ドイル坑道|Doihl Train 1900=ドイル（トラン1900）|Dommeldange=ドンメルダンジュ|Dommeldange (Charly)=ドンメルダンジュ（シャルリ）|Drauffelt=ドラウフェルト|Dudelange-Centre=デュドランジュ中央|Dudelange-Usines=デュドランジュ工場|Dudelange-Ville=デュドランジュ・ヴィル|Esch-sur-Alzette=エシュ・シュル・アルゼット|Ettelbruck=エッテルブルック|Europaparlament / Parlement européen=欧州議会|Faïencerie=ファイアンスリー|Findel - Luxembourg Airport=フィンデル・ルクセンブルク空港|Fond-de-Gras=フォン・ド・グラ|Fond-de-Gras Giedel=フォン・ド・グラ・ギーデル|Fuusbësch=フースベシュ|Gare Centrale=ルクセンブルク中央駅|Gare Howald=ホヴァルト駅|Goebelsmühle=ゲーベルスミューレ|Hamilius=アミリウス|Heisdorf=ハイスドルフ|Hollerich=ホレリヒ|Howald=ホヴァルト|Héienhaff P+R=ヘーエンハフ|Kautenbach=カウテンバッハ|Kayl=カイル|Kleinbettingen=クラインベッティンゲン|Kuebebierg=クエベビエルク|Laangfur=ラーンフール|Lamadelaine=ラマドレーヌ|Lasauvage-Carreau=ラソヴァージュ（鉱山）|Lasauvage-Église=ラソヴァージュ（教会）|Leschte Steiwer / Dernier Sol=レシュテ・シュタイヴァー|Leudelange=ルーデランジュ|Lintgen=リントゲン|Lorentzweiler=ローレンツヴァイラー|Luxembourg=ルクセンブルク|Luxexpo=ルクスエキスポ|Lycée Bouneweg=リセ・ブネヴェク|Lycée Lucius=リセ・ルシウス|Lycée Vauban=リセ・ヴォーバン|Mamer=マメール|Mamer Lycée=マメール・リセ|Manternach=マンテルナハ|Maulusmühle=マウルスミューレ|Merkholtz=メルクホルツ|Mersch=メルシュ|Mertert=メルテルト|Michelau=ミヒェラウ|Munsbach=ムンスバッハ|Nationalbibliothéik / Bibliothèque nationale=国立図書館|Niederkorn=ニーデルコルン|Noertzange=ネルツァンジュ|Oberkorn=オベルコルン|Oetrange=エートランジュ|Paradiso=パラディゾ|Paräisser Plaz / Place de Paris=パリ広場|Pfaffenthal-Kirchberg=プファッフェンタール・キルヒベルク|Philharmonie - MUDAM=フィルハーモニー・近代美術館|Place de Metz=メス広場|Pétange=ペタンジュ|Rodange=ロダンジュ|Roodt=ロート|Rout Bréck - Pafendall=赤い橋・プファッフェンタール|Rout Bréck-Pafendall=赤い橋・プファッフェンタール|Rumelange=リュムランジュ|Sandweiler-Contern=ザントヴァイラー・コンテルン|Schieren=シーレン|Schifflange=シフランジュ|Schouweiler=シャウヴァイラー|Scillas=シラス|Stadion=スタジアム|Stäreplaz / Étoile=エトワール|Theater=劇場|Troisvierges=トロワヴィエルジュ|Tétange=テタンジュ|Universitéit=大学|Waassertuerm=給水塔|Walferdange=ヴァルフェルダンジュ|Wasserbillig=ヴァッサービリヒ|Wecker=ヴェッカー|Wehrer=ヴェーラー|Wiltz=ヴィルツ|Wilwerwiltz=ヴィルヴェルヴィルツ|École Européenne=ヨーロッパ学校'''.split('|'))
C=[WP('Rail transport in Luxembourg','Rail_transport_in_Luxembourg'),WP('Trams in Luxembourg City','Trams_in_Luxembourg')]
F='2020年3月1日から、ルクセンブルクでは、国じゅうの列車、路面電車、バスにお金を払わずに乗れます。国全体では世界で最初です。'
WL=[('10号線（ルクセンブルク〜エッテルブルック〜トロワヴィエルジュ）','#0a7ac0','首都ルクセンブルクから北へ、深い谷を高架橋で渡り、アルデンヌの森と、写真展「人間家族」で知られる城の町クレルヴォーを通って、ベルギーのリエージュの方へ向かう線です。1862〜67年に開業しました。',[[6.134,49.6],[6.137,49.634],[6.11,49.752],[6.107,49.848],[6.025,50.062],[5.991,50.119]]),
('ディーキルヒ支線','#3a8ac0','エッテルブルックから、ビールの町ディーキルヒへ向かう短い支線です。昔はさらに、川にそってエヒテルナッハの方へ続いていました。',[[6.107,49.848],[6.154,49.865]]),
('ヴィルツ支線','#5a9ac0','カウテンバッハから、第二次世界大戦の「バルジの戦い」の町ヴィルツへ向かう支線です。昔はベルギーのバストーニュまで続いていました。',[[6.022,49.948],[5.927,49.966]]),
('30号線（ルクセンブルク〜ヴァッサービリヒ・ドイツのトリーア方面）','#c0602a','モーゼル川の方へ東へ向かい、ドイツのトリーアへつながる線です。1861年に開業しました。',[[6.134,49.6],[6.212,49.599],[6.258,49.603],[6.349,49.689],[6.499,49.713]]),
('50号線（ルクセンブルク〜クラインベッティンゲン・ベルギーのブリュッセル方面）','#2a8a4a','西へ、ベルギーのアルロン、ブリュッセルへ向かう線です。1859年に開業しました。',[[6.134,49.6],[6.06,49.613],[5.982,49.639],[5.917,49.644]]),
('90号線（ルクセンブルク〜ベッタンブール・フランスのメス方面）','#c0232c','南へ、フランスのティオンヴィル、メスへ向かう、国でいちばん列車の多い線です。1859年に開業した、国で最初の線の1つです。フランスから働きに来る人がたくさん乗り、パリへのTGVも走ります。',[[6.134,49.6],[6.134,49.543],[6.102,49.517],[6.108,49.47]]),
('60号線（ベッタンブール〜エシュ〜ペタンジュ〜ロダンジュ）','#8a5a2a','鉄鉱石がとれた「赤い土の国」の、製鉄の町をつなぐ線です。昔の製鉄所のあったベルヴァルは、いまは大学の街になりました。',[[6.102,49.517],[6.051,49.508],[5.985,49.494],[5.926,49.515],[5.892,49.523],[5.877,49.553],[5.845,49.551]]),
('リュムランジュ支線','#a07a4a','ネルツァンジュから、鉄鉱石の鉱山の町リュムランジュへ向かう支線です。',[[6.051,49.508],[6.033,49.46]]),
('デュドランジュ支線','#b07a3a','ベッタンブールから、製鉄の町デュドランジュを通ってフランスのヴォルメランジュへ向かう短い支線です。',[[6.102,49.517],[6.082,49.479],[6.075,49.465]]),
('70号線（ルクセンブルク〜ペタンジュ〜ロダンジュ）','#6a4a9a','ルクセンブルクと、国の南西の3つの国の境のロダンジュを結ぶ線です。フランスのロンウィ、ベルギーのアテュスへ続きます。1873年ごろに開業しました。',[[6.134,49.6],[6.059,49.587],[5.96,49.574],[5.877,49.553]])]
T=[('T1.*|Tram rapide|Place de l.*|Route d.Arlon|Boulevard Royal','ルクセンブルクの路面電車（T1）','#e4003a','2017年12月10日に、53年ぶりに復活した路面電車です。ヨーロッパの役所が集まるキルヒベルク、赤い橋、旧市街を通って、駅と空港、スタジアムを結びます。橋や旧市街では架線がなく、電池で走ります。2025年3月に空港まで延びました。',F+'新しい線や、エシュへの速い路面電車の計画があります。'),
('Sauerlinn|Ancienne ligne Luxembourg - Echternach|Pont entre.*|Ligne Luxembourg - Oetrange','エヒテルナッハへの線（廃線・シャルリとザウアー線）','#7a6a4a','踊りの行列の祭りの町エヒテルナッハへ向かった、「シャルリ」と呼ばれた狭軌の線と、ザウアー川にそった線の跡です。シャルリは1904〜54年に走りました。いまは自転車の道になっている所があります。',None),
('Jangeli|Ancienne ligne (Luxembourg - Remich|Bettembourg - Aspelt)','「ジャンゲリ」（ルクセンブルク〜モンドルフ〜レミヒ・廃線）','#8a7a3a','温泉のモンドルフと、ぶどう畑のレミヒへ走った狭軌の鉄道です。1882年に開業し、1955年に廃止されました。',None),
('Ancienne ligne (Pétange-Ettelbruck|Clemency.*|Noerdange.*)','アッテルト線（ペタンジュ〜エッテルブルック・廃線）','#6a7a4a','国の西側を南北に走った線です。1960年代までに旅客列車がなくなりました。',None),
('Ancienne ligne Cruchten.*|Ligne Diekirch - Vianden|Vennbahn','城の町への小さな線（ラロシェット・ヴィアンデン・廃線）','#7a5a6a','美しい城のあるラロシェットやヴィアンデンへ走った、小さな狭軌の線などの跡です。ヴィアンデンの線は1889〜1948年に走りました。',None),
('Train ?1900|Minièresbunn.*|Feldbunn.*|.*登録がない狭軌.*|Pony.*|Parkeisen.*','保存鉄道「トラン1900」とミニエールスブン（鉱山鉄道）','#a03a3a','南西のフォン・ド・グラで、蒸気機関車の列車と、鉄鉱石の坑道をくぐる小さな鉱山の列車に乗れます。',None),
('KBS 692.*|Ligne de Longuyon.*|A|B|Rue d.*|Ancienne courbe.*','国境の線・短い線（ルクセンブルク）','#8a96a0','となりの国の線の一部や、駅の近くの短い線です。',None)]
A=json.load(open(R+'regions/lu.osm.json'));L={}
for n,c,t,_ in WL: L[n]=dict(name=n,color=c,text=t+F,src=C[:1])
for l in A:
    k=l.get('native') or l['name']
    for m,n,c,t,f in T:
        if re.fullmatch(m,k) or re.fullmatch(m,l['name']): L[k]=dict(name=n,color=c,text=t,src=C,**(dict(future=f) if f else {}));break
G=in_ways.graph('lu','引込線',.012,lambda L:not L.get('route'))
o=in_ways.ways([(n,[[(str(i),tuple(q)) for i,q in enumerate(c)]],'','') for n,_,_,c in WL],*G)[1]
RAW=[dict(name='ルクセンブルクの昔の路面電車（廃線）',operator='ルクセンブルク市',color='#a05a3a',status='abolished',text='1875年に馬が引く軌道で始まり、1908年に電車になりました。バスに代わって、1964年9月5日に廃止されました。最後の電車は、いまも博物館に残っています。線と駅の位置はおおよそです。',src=C[1:],stations=[['中央駅',[6.133,49.6]],['アドルフ橋',[6.1275,49.6085]],['アミリウス',[6.126,49.611]],['リンペルツベルク',[6.123,49.6195]]])]
json.dump(dict(script='en',native='現地の表記',clipShrink=0,lines=L,stations={k:dict(name=v) for k,v in S.items()},assign=[dict(match='名前の登録がない(鉄道|計画).*',lines=o,tol=.012)],drop=[],addRaw=RAW),open(R+'overrides/lu.json','w'),ensure_ascii=False,indent=0)
print('読めない',{s.get('native') or s['name'] for l in A for b in l['branches'] for s in b['stations']}-set(S))
