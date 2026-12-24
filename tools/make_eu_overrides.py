"""フランス・スイス・ウクライナ・トルコの日本語名の表。python3 tools/make_eu_overrides.py [fr ch ua tr] で src/overrides/ に書き出す。
 駅の並びから線を切り分けるもの（スイス・ウクライナ）は src/eu-lines.txt、OSMの名前で決まるものは src/eu-named.txt、街の地下鉄・路面電車は下の CITY（路線の名前は osm2src.py が「街|種類|番号」にしている）。
 フランスの線は「Ligne de X à Y」という名前がそろっているので、「X〜Y線」と自動で付ける。駅名の読みは tools/eu_kana.py。"""
import json,math,os,re,sys
import in_ways,localize,eu_kana,sa_near
from in_ways import d
from make_in_overrides import col
from make_sea_overrides import WP
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/src/'
import nb_kana
from regions_ja import Z,AF,WE,LA,NB,IS
GEN=('cz','it','es','esc','pt','si','hr','ba','me','al','gr','xk','mk','rs','gl','hu','sk','ro','bg','ar','cl','br','uy','py','bo','pe','ec','co','ve','gy','sr','gf')
GEN+=tuple(AF)+LA+tuple(NB)+('md',)
DE=('dn','dw','dm','ds','do')
SRC=dict(fr=[WP('Rail transport in France','Rail_transport_in_France')],ch=[WP('Rail transport in Switzerland','Rail_transport_in_Switzerland')],ua=[WP('Ukrainian Railways','Ukrainian_Railways')],tr=[WP('Rail transport in Turkey','Rail_transport_in_Turkey')])
SRC.update(be=[WP('Rail transport in Belgium','Rail_transport_in_Belgium')],nl=[WP('Rail transport in the Netherlands','Rail_transport_in_the_Netherlands')],pl=[WP('Rail transport in Poland','Rail_transport_in_Poland')],by=[WP('Rail transport in Belarus','Rail_transport_in_Belarus')])
SRC.update(at=[WP('Rail transport in Austria','Rail_transport_in_Austria')],cz=[WP('Rail transport in the Czech Republic','Rail_transport_in_the_Czech_Republic')],it=[WP('Rail transport in Italy','Rail_transport_in_Italy')])
for _k,_e in dict(es='Spain',esc='Spain',pt='Portugal',si='Slovenia',hr='Croatia',ba='Bosnia_and_Herzegovina',me='Montenegro',al='Albania',gr='Greece',xk='Kosovo',mk='North_Macedonia',rs='Serbia').items(): SRC[_k]=[WP('Rail transport in '+_e.replace('_',' '),'Rail_transport_in_'+_e)]
for _k,_e in dict(hu='Hungary',sk='Slovakia',ro='Romania',bg='Bulgaria').items(): SRC[_k]=[WP('Rail transport in '+_e,'Rail_transport_in_'+_e)]
for _k,_e in dict(ar='Argentina',cl='Chile',br='Brazil',uy='Uruguay',py='Paraguay',bo='Bolivia',pe='Peru',ec='Ecuador',co='Colombia',ve='Venezuela',gy='Guyana',sr='Suriname',gf='French_Guiana').items(): SRC[_k]=[WP('Rail transport in '+_e,'Rail_transport_in_'+_e)]
for _k,_e in WE.items(): SRC[_k]=[WP('Rail transport in '+_e.replace('_',' '),'Rail_transport_in_'+_e)]
for _k,_v in IS.items(): SRC[_k]=[WP(_v[2].replace('_',' '),_v[2])]
SRC['gl']=[WP('Transport in Greenland','Transport_in_Greenland')]
for _ in DE: SRC[_]=[WP('Rail transport in Germany','Rail_transport_in_Germany')]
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
エウパトリヤ=/1914年に開業した、クリミアの海辺の街の狭い線路の路面電車です。
ブリュッセル=1976年9月に開業した地下鉄です。はじめは1969年から、路面電車が地下を走っていました。2・6号線は街を回る形、1・5号線は東西に走ります。北の地区へ延ばす「3号線」は、2026年に計画が小さくされました。/1869年に馬が引く軌道で始まった、いまも140km以上ある大きな路面電車の網です。
アントウェルペン=/1873年に始まった路面電車です。街の中心では地下のトンネルを走ります。
ヘント=/1874年に始まった路面電車です。中世の塔のならぶ旧市街を通ります。
シャルルロワ=/街を回る地下の線と、昔の田舎の軌道をあわせた軽い電車です。1970年代に大きな網が計画されましたが、できあがったのに長く使われない駅がありました。
リエージュ=/1967年に一度なくなり、2025年4月に、新しい路面電車が開業しました。
海岸トラム=/クノッケからデ・パンネまで、北海の海岸ぞいに約67km走る、世界でいちばん長い路面電車の線の1つです。1885年に始まりました。
アムステルダム=1977年10月に開業した地下鉄です。2018年7月に、運河の下をぬける南北線（52番）が開業しました。/1875年に馬が引く軌道で始まった、運河の街を走る青と白の路面電車です。
ロッテルダム=1968年2月に開業した、オランダで最初の地下鉄です。E線はデン・ハーグへ、B線は海辺の駅まで走ります。/1879年に始まった路面電車です。
デン・ハーグ=/1864年に始まった、オランダでいちばん古い路面電車です。街の中心では、駐車場と一体になった地下の駅を通ります。
ユトレヒト=/1983年に郊外へ向かって開業し、2019年に大学へ延びた、新しい路面電車です。
ハンブルク=1912年に開業した地下鉄（Uバーン）です。U3線は、港のそばの高架を走ります。/
ハノーファー=/1975年から地下を走るようになった、路面電車と地下鉄の間の電車「シュタットバーン」です。
ブレーメン=/1876年に始まった、赤い路面電車です。
ブラウンシュヴァイク=/1879年に始まった路面電車です。線路の幅が1,100mmと、めずらしい幅です。
ケルン=/1968年から地下を走る電車です。大聖堂のそばを通り、ボンまで走ります。2009年3月には、地下鉄の工事のために、市の歴史文書館がくずれる事故がありました。
ボン=/1975年に開業した、昔の西ドイツの首都を走る電車です。
デュッセルドルフ=/1981年から地下を走る電車です。2016年に、芸術家の作った駅の続く「ヴェーアハーン線」が開業しました。
クレーフェルト=/1883年に始まった路面電車です。
デュースブルク=/1881年に始まった路面電車です。1992年から街の下を走ります。
ミュールハイム・エッセン=/炭鉱と鉄の街だったルール地方の路面電車と地下の電車です。
ボーフム・ゲルゼンキルヒェン=/ルール地方の街と街をつなぐ路面電車です。1894年に始まりました。
ドルトムント=/1984年から地下を走る電車です。サッカーの大きなスタジアムへも行けます。
ヴッパータール=/
ビーレフェルト=/1991年から街の中心の地下を走る電車です。
フランクフルト=1968年に開業した、街の中心では地下を走る電車（Uバーン）です。/1872年に始まった路面電車です。郊外のオッフェンバッハへの線は、1884年に、ドイツでも早い電気の軌道として開業しました。
ダルムシュタット=/1886年に蒸気の軌道で始まった路面電車です。
マインツ=/1883年に始まった路面電車です。2016年に、大学とテレビ局への線ができました。
カッセル=/1877年に始まった路面電車です。町の外の鉄道にも入る「レギオトラム」が走ります。
マンハイム・ルートヴィヒスハーフェン=/3つの街を結ぶ路面電車の網です。1913年に始まった郊外の鉄道もつながっています。
マンハイム・ハイデルベルク=/3つの街を結ぶ路面電車の網です。ハイデルベルクでは、1885年に始まりました。
ザールブリュッケン=/1997年に開業した「ザールバーン」です。街では路面電車、外では鉄道の線路を走り、国境をこえてフランスのサルグミーヌまで行きます。
シュトゥットガルト=/1985年から、昔の狭い線路の路面電車を造り直した黄色い電車「シュタットバーン」です。歯車で坂を登る「ツァッケ」もあります。
カールスルーエ=/街の路面電車が、そのまま遠くの鉄道の線路を走る「カールスルーエ方式」が、1992年にここで始まりました。世界の街のお手本です。2021年12月に、中心の通りの地下のトンネルが開業しました。
ハイルブロン=/2001年に開業した、カールスルーエから続く電車です。
ウルム=/1897年に始まった路面電車です。2018年に2号線が開業しました。世界でいちばん高い教会の塔の街です。
フライブルク=/1901年に始まった、環境の街の路面電車です。旧市街の門の下をくぐります。
ミュンヘン=1971年10月、翌年のオリンピックの前に開業した地下鉄（Uバーン）です。/1876年に始まった、青と白の路面電車です。
ニュルンベルク=1972年3月に開業した地下鉄です。U3線は2008年に、ドイツで最初の運転士のいない地下鉄として開業しました。/1881年に始まった路面電車です。
アウクスブルク=/1881年に始まった路面電車です。
ヴュルツブルク=/1892年に始まった路面電車です。急な坂を登る線があります。
ベルリン=1902年2月に開業した、ドイツで最初の地下鉄（Uバーン）です。東西に分かれた時代は、西の列車が、閉じた東の「幽霊の駅」を止まらずに通りました。/1865年に馬が引く軌道で始まり、1881年には郊外で、世界で最初の電気の路面電車が走りました。西ベルリンでは1967年になくなったので、いまもおもに東側を走ります。
ポツダム=/1880年に始まった、宮殿の街の路面電車です。
フランクフルト（オーダー）=/1898年に始まった、ポーランドとの国境の街の路面電車です。
コトブス=/1903年に始まった、狭い線路の路面電車です。
ブランデンブルク=/1897年に始まった、狭い線路の路面電車です。
ロストック=/1881年に始まった、バルト海の港町の路面電車です。
シュヴェリーン=/1881年に始まった、湖と城の街の路面電車です。
ドレスデン=/1872年に始まった、黄色い路面電車です。線路の幅が1,450mmと、めずらしい幅です。
ライプツィヒ=/1872年に始まった、ドイツでも大きな路面電車の網です。線路の幅が1,458mmと、めずらしい幅です。
ケムニッツ=/1880年に始まった路面電車です。町の外の鉄道にも直通します。
ツヴィッカウ=/1894年に始まった路面電車です。街の線路に、鉄道のディーゼルカーも入ってきます。
プラウエン=/1894年に始まった、坂の街の路面電車です。
ゲルリッツ=/1882年に始まった、いちばん東の街の路面電車です。
マクデブルク=/1877年に始まった路面電車です。
ハレ=/1882年に始まり、1891年にはヨーロッパで早く、街じゅうが電気になった路面電車です。
デッサウ=/1894年に、ガスのエンジンの電車で始まりました。バウハウスの街です。
ハルバーシュタット=/1887年に始まった、小さな街の路面電車です。
ナウムブルク=/1892年に始まった、ドイツでいちばん小さな路面電車の1つです。昔の電車がいつも走ります。
エアフルト=/1883年に始まった路面電車です。
ゴータ=/1894年に始まった路面電車です。「テューリンゲンの森鉄道」が、山のふもとの町まで走ります。
イェーナ=/1901年に始まった、レンズの街の路面電車です。
ゲーラ=/1892年に始まった、ドイツで2番目に古い電気の路面電車です。
ノルトハウゼン=/1900年に始まった路面電車です。ディーゼルの発電機もつんで、ハルツの狭軌鉄道へ乗り入れます。
ワルシャワ=1995年4月に開業した地下鉄です。M2線は、2015年に、ヴィスワ川の下をくぐって開業しました。西の終点カロリンへの区間が、2027年に開業する予定です。/1866年に馬が引く軌道で始まりました。1944年に街がこわされたあと、作り直されました。
カトヴィツェ（シロンスク）=/1894年に蒸気の軌道で始まった、炭鉱の10以上の街をつなぐ、ヨーロッパでとくに長い路面電車の網です。
クラクフ=/1882年に始まった、古い都の路面電車です。街の中心では地下を走る線があります。
ウッチ=/1898年に、当時ロシアの支配したポーランドで最初の電気の路面電車として開業しました。となりの町へ向かう長い線がありました。
ヴロツワフ=/1877年に始まった路面電車です。
ポズナン=/1880年に始まった路面電車です。1997年に、道路と交わらない速い線「ペストカ」ができました。
グダニスク=/1873年に始まった路面電車です。
シュチェチン=/1879年に始まった路面電車です。
ビドゴシュチュ=/1888年に始まった、狭い線路の路面電車です。
トルン=/1891年に始まった、狭い線路の路面電車です。コペルニクスの街です。
エルブロンク=/1895年に始まった、狭い線路の路面電車です。
グルジョンツ=/1896年に始まった、ポーランドで小さな路面電車の1つです。
オルシュティン=/1965年に一度なくなり、2015年12月に、新しい路面電車が開業しました。
チェンストホヴァ=/1959年に開業した路面電車です。
ゴジュフ・ヴィエルコポルスキ=/1899年に始まった、狭い線路の路面電車です。
ミンスク=1984年6月に開業した、ベラルーシでただ1つの地下鉄です。3号線は2020年11月に開業し、2024年12月に3つの駅が増えました。南北へ延ばす工事が続き、街を回る4号線の計画もあります。/1892年に馬が引く軌道で始まりました。
ヴィーツェプスク=/1898年に、いまのベラルーシで最初の電気の路面電車として開業しました。画家シャガールの街です。
マズィル=/1988年に開業した、街と石油の工場を結ぶ速い路面電車です。
ノヴァポーラツク=/1974年に開業した、街と石油の工場を結ぶ速い路面電車です。
ウィーン=1978年2月に開業した地下鉄です。U4線とU6線は、建築家オットー・ヴァーグナーが駅をつくった、1898年からの市街鉄道を生まれかわらせた線です。U1〜U4線とU6線があり、U5線を造っています。/1865年に馬が引く軌道で始まり、1897年に電気になった、世界でもとくに大きな路面電車の網です。
グラーツ=/1878年に始まった路面電車です。2025年11月に、街の真ん中をよけて通る、ノイトーア通りの新しい線ができました。
リンツ=/1880年に始まった、線路の幅900mmのめずらしい路面電車です。中央駅の近くでは地下を走ります。
インスブルック=/1891年に始まった、線路の幅1,000mmの路面電車です。6番は山の森へ、STBはシュトゥーバイ谷のフルプメスへ登ります。
グムンデン=/1894年に開業した、世界でも小さな路面電車です。いまは郊外の線と直通して「トラウン湖トラム」になりました。
ザルツブルク=/
ブダペスト=1896年5月2日に開業したM1線は、ヨーロッパの大陸で最初の地下鉄です。M1線は世界遺産になっています。/1866年に馬が引く軌道で始まり、1887年に電気の電車が走りました。世界でもとくに大きな路面電車の街です。
デブレツェン=/1884年に蒸気の軌道で始まり、1911年に電気になりました。
ミシュコルツ=/1897年に開業した路面電車です。
セゲド=/1884年に馬が引く軌道で始まり、1908年に電気になりました。
ブラチスラヴァ=/1895年に開業した、線路の幅1000mmの路面電車です。ドナウ川をわたって、南のペトルジャルカまで走ります。
コシツェ=/1891年に馬が引く軌道で始まりました。R線は、町の南の大きな製鉄所へ働く人を運ぶ、速い路面電車です。
ブカレスト=1979年11月16日に開業した地下鉄です。/1871年に馬が引く軌道で始まり、1894年に電気の電車が走りました。
ティミショアラ=/1869年に馬が引く軌道で始まり、1899年に電気になりました。
アラド=/1869年に馬が引く軌道で始まりました。ぶどう畑の丘のギオロクまで行く、郊外の長い線もあります。
クルージュ・ナポカ=/1987年に開業した路面電車です。
ヤシ=/1900年に開業した、線路の幅1000mmの路面電車です。
オラデア=/1906年に開業した路面電車です。
クラヨーヴァ=/1987年に開業した、工場へ働く人を運ぶために造られた路面電車です。
プロイェシュティ=/1987年に開業した路面電車です。
ブライラ=/1900年に開業した路面電車です。
ガラツィ=/1900年に開業した路面電車です。
ボトシャニ=/1991年に開業した路面電車です。
レシツァ=/1988年に開業し、2011年にいったんやめたあと、造り直された路面電車です。
シビウ=/シビウと村を結んだ路面電車です。
ソフィア=1998年1月28日に開業した地下鉄です。M3線は2020年8月に開業し、2026年8月14日に東のレフスキ団地の方へ3駅延びました。/1901年1月に開業した路面電車です。線路の幅は1009mmですが、東の20・22・23番は1435mmです。
ブエノスアイレス=1913年12月1日に開業した、南アメリカで最初の地下鉄「スブテ」です。/1863年ごろに馬が引く軌道で始まり、世界でもとくに大きな路面電車の街でしたが、1960年代になくなりました。いまは短い線だけが走ります。
メンドーサ=/2012年に開業した「メトロトランビア」です。昔の鉄道の線路を使って走ります。
サンティアゴ=1975年9月に開業した、南アメリカでとくに長い地下鉄です。/
バルパライソ=/太平洋の港町バルパライソとビニャ・デル・マルを走る電車です。
コンセプシオン=/コンセプシオンのまわりを走る電車です。
サンパウロ=1974年9月に開業した、ブラジルで最初の地下鉄です。世界でもとくに混む地下鉄の1つです。/
リオデジャネイロ=1979年3月に開業した地下鉄です。/2016年のオリンピックに合わせて開業した「VLTカリオカ」や、1896年から電車が走る、丘のサンタ・テレーザの路面電車です。
ブラジリア=2001年に開業した地下鉄です。/
ベロオリゾンテ=1986年に開業した、地上を走る地下鉄です。/
レシフェ=1985年に開業した、地上を走る地下鉄です。/気動車で走る、近郊の線です。
フォルタレザ=2012年に開業した地下鉄です。/気動車で走る、近郊の線です。
サルヴァドール=2014年に開業した地下鉄です。/
ポルトアレグレ=1985年に開業した「トレンスルブ」です。/
サントス=/2016年に開業した、海のそばを走る新しい路面電車です。
モンテビデオ=/モンテビデオの昔の路面電車です。
リマ=2011年に開業した電車です。/
キト=2023年12月に開業した、標高約2,850mの所を走る地下鉄です。/
クエンカ=/2020年に開業した、世界遺産の街を走る新しい路面電車です。
コチャバンバ=/2022年に開業した、街と郊外を結ぶ電車「ミ・トレン」です。
メデジン=1995年11月に開業した、コロンビアで最初の都市の電車です。山の上へ登るロープウェイとつながって、街のくらしを変えたことで知られます。/2016年に全部が開業した、山の住宅地へ登る、ゴムのタイヤの路面電車です。
カラカス=1983年1月2日に開業した地下鉄です。/
マラカイボ=/2006年に走りはじめた、石油の街の電車です。
バレンシア=/2007年ごろに開業した、地下を走る電車です。
プラハ=1974年5月に開業した地下鉄です。A・B・C線があり、B線が国でいちばん長い線です。4本目のD線を造っています。/1875年に馬が引く軌道で始まり、1891年に電気の電車が走りました。世界でもとくに大きな路面電車の網です。
ブルノ=/1869年に、いまのチェコで最初の、馬が引く路面の軌道が走った街です。地元の人は電車を「シャリナ」と呼びます。
オストラヴァ=/1894年に蒸気の軌道で始まった、炭鉱と製鉄の街の路面電車です。森を通ってジェルホフやキヨヴィツェへ行く線もあります。
プルゼニ=/1899年に、技師フランティシェク・クジジークが始めた、ビールの街の路面電車です。
オロモウツ=/1899年に始まった、古い街の真ん中を通る路面電車です。
リベレツ=/1897年に始まった路面電車です。11番は、となりの街ヤブロネツまで行きます。
モスト・リトヴィーノフ=/1901年に始まった、2つの街を結ぶ速い路面電車です。
ミラノ=1964年11月に開業した、イタリアでいちばん長い地下鉄の網です。M4線は、2024年10月に全部が開業しました。/1876年に馬が引く軌道で始まりました。1928年から走る木の電車が、いまも街を走っています。
ローマ=1955年にB線、1980年にA線が開業しました。C線は、2025年12月16日にコロッセオ駅まで延び、駅の中で掘り出された遺跡が見られます。次のヴェネツィア広場駅は2032年の予定です。/1877年に始まった路面電車です。古い水道橋やコロッセオの横を通ります。
ナポリ=1993年に開業した地下鉄です。芸術家がかざった美しい駅で知られ、トレド駅は世界でも美しい駅といわれます。/1875年に始まった路面電車です。
トリノ=2006年に開業した、イタリアで最初の、運転士のいない地下鉄です。/1871年に始まった、イタリアで最初の大きな路面電車の網です。
ジェノヴァ=1990年に開業した、短い地下鉄です。古いトンネルも使っています。/
ブレシア=2013年3月に開業した、運転士のいない地下鉄です。/
カターニア=1999年に開業した、イタリアでいちばん南の地下鉄です。エトナ山のまわりを走る鉄道の会社が動かしています。空港へ延ばす計画は、早くて2030年です。/
フィレンツェ=/2010年に開業した、新しい路面電車です。空港へ行くT2線は2019年に開業し、2025年1月にはサン・マルコ広場まで延びました。
パドヴァ=/2007年に開業した、1本のレールとゴムのタイヤで走る電車です。
ヴェネツィア=/2010年に開業した、1本のレールとゴムのタイヤで走る電車です。2015年に、海の上の橋を渡ってヴェネツィアの入口まで行くようになりました。
パレルモ=/2015年12月に開業した路面電車です。
メッシーナ=/2003年に開業した、海の岸を走る路面電車です。
カリアリ=/2008年に、昔の狭い線路の鉄道を使って開業した電車です。
サッサリ=/2006年に開業した、線路の幅950mmの電車です。
ベルガモ=/2009年に、昔の谷の鉄道の跡に開業した電車です。
トリエステ=/1902年に開業した、急な坂をケーブルカーのように押されて登る、オピチーナへの電車です。事故で2016年から止まっていましたが、2025年2月に走りはじめ、また直すために止まったあと、2026年7月に走りはじめました。
ペルージャ=2008年に開業した「ミニメトロ」です。小さな箱の車が、つなで引かれて、丘の上の街へ登ります。/
ボローニャ=2020年11月に開業した、中央駅と空港を結ぶモノレール「マルコーニ・エクスプレス」です。/新しい路面電車の線を造っていて、2026年9月に最初の車両が公開されました。
マドリード=1919年10月に、国王が開業を祝った地下鉄です。長さ約290kmの、ヨーロッパでもとくに長い網です。12号線は、南の5つの街を輪のように結びます。/2007年に開業した電車「メトロ・リヘロ」です。
バルセロナ=1924年に開業した地下鉄です。L9・L10線は、つながると約48kmの、運転士のいない長い線になります。/2004年に復活した路面電車です。「トラムバイシュ」と「トラムベソス」の2つの網を、ディアゴナル通りでつなぐ工事をしています。
バレンシア=1988年に、昔の狭い線路の鉄道を街の地下でつないで開業した地下鉄です。/1994年に、スペインで最初に復活した路面電車です。
ビルバオ=1995年11月に開業した地下鉄です。建築家ノーマン・フォスターの、ガラスの入口「フォステリート」で知られます。/2002年に開業した、グッゲンハイム美術館の横を走る路面電車です。
セビリア=2009年に開業した地下鉄です。3号線を造っています。/2007年に開業した路面電車です。大聖堂の前では、架線なしで走ります。
マラガ=2014年に開業した地下鉄です。/2014年に開業した電車です。
グラナダ=/2017年9月に開業した、街の中心は地下を走る電車です。
アリカンテ=/1999年に始まった、海の岸を走ってベニドルムやデニアへ行く電車です。
サラゴサ=/2011年に開業した路面電車です。古い街では架線なしで走ります。
ビトリア・ガステイス=/2008年に開業した、芝生の上を走る路面電車です。
ムルシア=/2011年に全部が開業した路面電車です。
パルマ=/2007年に開業した、大学へ行く地下鉄の線です。
カディス=/2022年10月に開業した、カディス湾の街を結ぶ「トラムバイーア」です。ふつうの鉄道の線路にも入ります。
パルラ=/2007年に開業した、街をぐるりと回る路面電車です。
テネリフェ=/2007年に開業した、カナリア諸島の路面電車です。サンタ・クルスとラ・ラグーナを結びます。
リスボン=1959年12月に開業した、ポルトガルで最初の地下鉄です。駅のタイルの絵が美しいことで知られます。/1873年に馬が引く軌道で始まり、1901年に電気になりました。28番の黄色い小さな電車が、急な坂の古い街を登ります。
ポルト=/2002年12月に開業した電車「メトロ・ド・ポルト」です。D線は、高い2階建てのドン・ルイス1世橋の上を渡ります。/
アルマダ=/2007年に開業した、テージョ川の南の街の電車です。
シントラ=/1904年に開業した、シントラの町から海岸のプライア・ダス・マサンスへ行く、古い路面電車です。
ザグレブ=/1891年に馬が引く軌道で始まり、1910年に電気になった、線路の幅1,000mmの青い路面電車です。
オシエク=/1884年に馬が引く軌道で始まった、東の街の路面電車です。
サラエヴォ=/1885年に馬が引く軌道で始まり、1895年に電気になりました。ヨーロッパでも早く、1日じゅう走る路面電車の1つでした。戦争で止まり、1994年に再び走りました。
リュブリャナ=/'''.split('\n')}
PM={k:v for k,v in (x.split('=') for x in '''1=1900年に開業した、パリで最初の地下鉄です。凱旋門、ルーヴル美術館、バスティーユを通ります。いまは運転士がいません。|2=北側の高架を走り、モンマルトルのふもとを通ります。|3=オペラ座の前を通ります。|3bis=1971年に3号線から分かれた、4駅だけの短い線です。|4=街の真ん中を南北に走り、シテ島の下をくぐります。|5=オステルリッツ駅では、駅の建物の中をつらぬいて、セーヌ川を渡ります。|6=南側の高架を走り、ビル・アケム橋からエッフェル塔が見えます。|7=ルーヴル美術館とオペラ座を通ります。|7bis=1967年に7号線から分かれた短い線です。|8=バスティーユを通り、パリの外のクレテイユへ延びています。|9=シャンゼリゼの近くを通って、東のモントルイユへ走ります。|10=大学の街カルチェ・ラタンを通ります。|11=2024年6月に、東のロニーまで延びました。工芸の駅は、潜水艦のような銅の壁です。|12=モンマルトルの丘の下の、深い所を通ります。|13=南北に走る、とても混む線です。|14=1998年に開業した、はじめから運転士のいない線です。2024年6月に、北のサン・ドニから南のオルリー空港まで延びました。'''.split('|'))}
norm=lambda s:re.sub(r'\s+',' ',re.sub(r'\(.*?\)|«|»|"','',s).lower().replace('’',"'").replace('–','-')).strip()
SUF=dict(ua=['-пасажирський','-пасажирська','-головний','-головна',' i',' 1','-1','-і',' і','-центральний'],ch=['',' (bahnhof)',' sob',' sbb',' cff',', bahnhof',' stadt'],fr=[],tr=[],at=['',' hauptbahnhof',' hbf',' bahnhof',' bf'],cz=['',' hlavní nádraží',' zastávka'],it=['',' centrale',' fs'])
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
        X=json.load(open(R+f'regions/{r}.osm.json'));EN={s['native']:s['en'] for l in X for s in [l]+[s for b in l['branches'] for s in b['stations']] if s.get('native') and s.get('en')};L={k:dict(v,src=SRC[r]) for k,v in sa_near.extra(r).items()};S={};ng=set();PL=lambda q:eu_kana.polish(re.sub(r'(?<=[a-ząćęłńóśźż]) (?:[A-Z]{1,3}\d*[a-z]?|T ?\w{1,3}|[Rr]\d+|R\.?\d+|za T\d+)$','',re.sub(r'(?<=[a-ząćęłńóśźż]) (?:[A-Z]{1,3}\d*[a-z]?|T ?\w{1,3}|R\d+)$','',q)));K={**{x:lambda s:eu_kana.spanish(s['q'],s['ll']) for x in('es','esc')},'pt':lambda s:eu_kana.portug(s['q']),**{x:lambda s:eu_kana.sloven(s['q']) for x in('si','hr','ba','me','mk','rs')},'al':lambda s:eu_kana.albanian(s['q']),'xk':lambda s:eu_kana.balkan(s['q']),'gr':lambda s:eu_kana.greek(s['q']),'gl':lambda s:s['q'],**{x:lambda s:eu_kana.spanish(s['q'],s['ll']) for x in('ar','cl','uy','py','bo','pe','ec','co','ve','gy','sr')+LA},'gf':lambda s:eu_kana.fr(s['q']),**{x:(lambda z:lambda s:nb_kana.name(z,s['q']))(x) for x in NB},'md':lambda s:nb_kana.name('kz',s['q']) if re.search('[А-я]',s['q']) else eu_kana.romanian(s['q']),**{x:(lambda md:lambda s:eu_kana.ARN.get(s['q']) or eu_kana.africa(s['q'],md) or eu_kana.africa(re.sub(r'(?i)\s*(?:metro|railway|rail|train|subway|light rail)? *(?:station|halt|stop)$','',EN.get(s['q'],'؟')) or '؟',md if md in('pt','fa','sm','en') else 'ar') or eu_kana.arabic(s['q']))(AF[x]) for x in AF},'br':lambda s:eu_kana.portug(s['q']),'hu':lambda s:eu_kana.hungarian(s['q']),'sk':lambda s:eu_kana.slovak(s['q']),'ro':lambda s:eu_kana.romanian(s['q']),'bg':lambda s:eu_kana.bulgarian(s['q']),'cz':lambda s:eu_kana.czech(s['q']),'it':lambda s:eu_kana.italian(s['q'],s['ll']),'at':lambda s:eu_kana.austrian(s['q']),'be':lambda s:eu_kana.belgian(s['q'],s['ll']),'nl':lambda s:eu_kana.nl(s['q']),'pl':lambda s:eu_kana.polish(s['q']),'by':lambda s:eu_kana.belarus(s['q']) if re.search('[А-я]',s['q']) else eu_kana.polish(s['q']),**{x:lambda s:eu_kana.german(s['q']) for x in DE},'fr':lambda s:eu_kana.fr(s['q']),'ch':lambda s:eu_kana.swiss(s['q'],s['ll']),'tr':lambda s:eu_kana.turkish(s['q']),'ua':lambda s:eu_kana.ukr(s['q'])}[r];kn=lambda q,ll=(7.6,46.9):K(dict(q=q,ll=ll))
        if r in('fr','ch'):
            w={y for l in X for b in l['branches'] for s in b['stations'] for y in re.split(r"[\s\-–—/_,.:;()\[\]]+",(s.get('native') or s['name']).replace('’',"'")) if y}|({y for l in X for y in re.split(r"[\s\-–—/_,.:;()\[\]]+",fkey(l.get('native') or l['name'])) if y} if r=='fr' else set());w={x.capitalize() if x.isupper() else x for x in w}
            eu_kana.preload(w,'fr');r=='ch' and eu_kana.preload(w,'de')
        if r in DE or r in('nl','be','at'):
            w={y for l in X for q in [l.get('native') or l['name']]+[s.get('native') or s['name'] for b in l['branches'] for s in b['stations']] for y in re.split(r"[\s\-–—/_,.:;()\[\]=>&+]+",q.replace('’',"'")) if y}
            for g in dict(nl=['nl'],be=['nl','fr']).get(r,['de']): eu_kana.preload({x.capitalize() if x.isupper() else x for x in w} if g!='nl' else w,g)
        SUF.setdefault(r,[])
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
            if a[0]==r or a[0]=='de' and r in DE: NT.append(a)
        HD={a[2]:{k:v for k,v in dict(name=a[2],color=a[3],text=a[4],src=SRC[r],future=a[5]).items() if v} for a in NT[::-1] if a[3]}
        for q in sa_near.NEAR.get(r,[]):
            for n in {c[0] for c in q['cities']}:
                if n not in L and n in HD: L[n]=HD[n]
        T=lines(X,r);PA={};sp=set();auto=[]
        for n,_,t,f in T: L[n]=dict(name=n,color=col(n),text=t,src=SRC[r],**(dict(future=f) if f else {}))
        for l in X:
            k=l.get('native') or l['name'];q=fkey(k) if r=='fr' else k
            for _,m,n,c,t,f,s in NT:
                if k.count('|')==2 and '\\|' not in m: continue
                if re.fullmatch(m,k) or re.fullmatch(m,q):
                    L[k]=dict(L.get(n) or HD.get(n) or print('!! 行き先なし',n) or {},name=n) if not c else {a:b for a,b in dict(name=n,color=c,text=t,src=SRC[r],future=f,status=s if l['status'] in('active','freight') or s=='dead' else '').items() if b};(T and r not in('ch','ua','by') and re.search('昔|新しい|付けかえ|結んだ',n)) or sp.add(k);break
            else:
                if k.count('|')==2:
                    c,m,ref=k.split('|');v=CITY.get(c,['','']);t=v[0] if m=='subway' else v[1] or v[0]
                    if c=='パリ' and m=='subway' and ref in PM: t=PM[ref]+v[0]
                    st=[s for b in l['branches'][:1] for s in b['stations']];e=''
                    if len(st)>1: e=f"{S.get(st[0].get('native') or st[0]['name'],{}).get('name','')}〜{S.get(st[-1].get('native') or st[-1]['name'],{}).get('name','')}を走ります。"
                    y=ref.replace('Тр','').replace('М','M').replace('Т','T').replace('Tram ','').replace('Tramway ','').replace('bis','bis');y=re.sub('(Холодногірсько-Заводська|Салтівська|Олексіївська)',lambda z:eu_kana.ukr(z[1])+'線',y)
                    nn=y+('号線' if re.fullmatch(r'\d+\w{0,3}',y) else '' if y.endswith('線') else '線')
                    if re.search('[ぁ-ん一-龥]',y) or re.search(r'[A-Za-zА-я]{4}',y): nn=eu_kana.fr(y) if r=='fr' else kn(y) or y
                    if r in DE and re.match(r'S\d',ref) and m!='tram': m='S'
                    if c=='ブルサ' or c in('アダナ',): mm='地下鉄'
                    mm='Sバーン' if m=='S' else 'シュタットバーン' if r in DE and m=='light_rail' else MD[m];mm='地下鉄' if r=='tr' and ref=='A' else 'メトロトラム' if c=='クリヴィー・リフ' and m=='light_rail' else '快速路面電車' if c=='キーウ' and m=='light_rail' else mm
                    nn={'S18線':'S18線（フォルヒ鉄道）','CDGVAL線':'シャルル・ド・ゴール空港のシャトル（CDGVAL）','Orlyval線':'オルリーヴァル（空港の無人電車）','スカイメテウ':'空港のスカイメトロ','Rhônexpress':'ローヌエクスプレス（空港線）'}.get(nn,nn)
                    if m=='S': t='街と郊外を結ぶ近郊電車「Sバーン」の線です。'
                    if c=='フランクフルト' and ref[0]=='U': t=v[0]
                    if c=='ヴッパータール': t='1901年3月に開業した、ヴッパー川の上にぶら下がって走る「空中鉄道（シュヴェーベバーン）」です。約13.3kmの線を、毎日たくさんの人が使います。';mm='空中鉄道';nn=''
                    if c=='ナポリ' and m=='light_rail': mm='郊外の電車（EAV）';t='ヴェスヴィオ山のまわりや、西の海岸を走る、州の会社EAVの電車です。'
                    if r=='at' and k=='|subway|U': c='ゼルファウス';mm='小さな地下鉄';nn='';t='スキーの村ゼルファウスの下を走る、1985年に開業した、空気の力で浮いて進む小さな地下鉄です。'
                    L[k]=dict(name=f"{c or Z[r]} {mm} {nn}",color=l['color'] if l['colorSource']=='osm' and l['color'].upper()!='#FFFFFF' else col(c+ref),text=e+t+(WAR if r=='ua' else ''),src=SRC[r]);sp.add(k);continue
                if l.get('route'):
                    n=re.sub(r'^(FUN(?: [A-Z]+|:? ?[\d.]*):?|Funiculaire( de)?( :)?|Funicolare)\s*','',k);n=n.split(':')[0] if re.match('^[^:→]*bahn:',n) else n
                    z=[kn(re.sub(r'\(.*?\)','',x),l['branches'][0]['stations'][0]['ll'] if l['branches'] else (7.6,46.9)) for x in re.split(r'\s*(?:→|=>|⇒)\s*',n)][:2]
                    L[k]=dict(name='〜'.join(x for x in z if x)+'のケーブルカー' if len(z)>1 else (z[0] or k)+('（ケーブルカー）'),color=l['color'],text='坂を、つなで引かれて登るケーブルカーです。',src=SRC[r]);sp.add(k);continue
                if '登録がない' in l['name'] or k in L: continue
                if r in GEN:
                    dead=l['status']=='abolished';q=re.sub(r'\(.*?\)','',k);w=''
                    if r=='cz':
                        m=re.match(r'\s*(\d{3})(?: \d\d)?:?\s*([-–]?)\s*(.*)$',q);no=m and m[1];q=m[3] if m else q
                        if m: sp.add(k)
                    elif r=='hu':
                        m=re.match(r'\s*(\d{1,3}[A-Za-z]{0,2})\s*:\s*(.*)$',q);no=m and m[1];q=m[2] if m else q
                        q=re.sub(r'(?i)\b(?:oh|rh|eg|kk)\b\.?|elágazás|vasútvonal|vasút\b|kisvasút.*|\bGV\b\.?|\bAEGV\b|\bMÁV\b|\bAK\b|^régi |^egykori |^tervezett |gazdasági|elosztó|kiágazás','',q)
                        q=re.sub(r'\s*(?:–>|=>|/)\s*',' – ',q)
                        if len(re.findall('[–—]| - ',q))==0 and re.fullmatch(r'[A-ZÁÉÍÓÖŐÚÜŰ][\wÀ-ž]+(?:-[\wÀ-ž]+)+ *',q): q=q.replace('-',' – ')
                    elif r=='ro':
                        m=re.match(r'\s*(?:Secția|Linia|CFR line)\s*c?(\d+\w*):?\s*(?:-\s*)?(.*)$',q);no=m and m[1];q=m[2] if m else q
                        q=re.sub(r'(?i)^(?:fosta )?(?:cale[a]? ferat[aă]|mocănița|cf[rfi]|cf|narrow-gauge railway|terasamentul|îngustă|minieră|reabilitare|lot \d|[ ])+|forestry(?:/military)? railway|\.$|/\w+(?= -|$)','',q)
                    elif r in('ar','cl','uy','py','bo','pe','ec','co','ve')+LA:
                        no=None;q=re.sub(r'(?i)^(?:División \d+: |(?:ex|antiguo|trazado|original|del?|subramal|exramal|ramal|ferroviari[oa]|ferrocarril|ff?cc|fc|línea|san martín:|sarmiento:|división \d+:|gm-\d+|servicio|a oficina)\b[ .:-]*)+','',q);q=re.sub(r'^(?:[A-Z]{1,2}\d*(?= - | [A-Z])[ -]*)','',q);q=re.sub(r'(?i)\(suspendido\)|railway','',q)
                    elif r in NB+['md']:
                        no=None;q=re.sub(r"(?i)\b(?:jernbane|banen?|banan|nedlagte|rata|järnväg(?:ar)?|kaksoisraide|raja|raudtee(?:tamm)?|dzelzceļa līnija|tronson feroviar|railway(?: line)?|valsts robeža|šķir|demiryol\w*|железная дорога|линия|temir yo.?l\w*)\b\.?|\((?:I+|\d)\)|\d{4}-\d{4}|satamarata",'',q);q=re.sub(r'(?i)(?<=\w)-(?:rata|banen?|banan)?\s*$','',q)
                    elif r in AF:
                        no=None;q=EN.get(k,q) if re.search('[\u0600-\u06ff\u1200-\u137f]',q) else q
                        q=re.sub(r'(?i)\b(?:railway line|rail(?:way|road)?s?|sgr|mgr|hsr|branch line|line|branch|ligne ferroviaire|nouvelle ligne|chemins? de fer|voie ferrée|voie|ligne(?: de l.ouest)?|ferrovia|linha férrea|linha|ramal|caminhos? de ferro|under construction|abandoned|old|ancien|new|new alignment|extension|mixed passenger.*|phase \w+)\b|\(.*?\)|[\u0600-\u06ff].*$','',q);q=re.sub(r"^\s*(?:de|du|d'|do|:)\s*",'',q)
                    elif r=='br':
                        no=None;q=re.sub(r'(?i)^(?:(?:antig[oa]|leito|d[aoe]s?|estrada|ferro|ferrovia|linha|ramal|tronco|e\. f\.|ligação|variante|trecho|vlt|suposto trajeto|efcb:|-)\b[ .:-]*)+','',q)
                    elif r=='bg':
                        m=re.match(r'\s*Железопътна линия (\d+(?:\.\d)?):?\s*(.*)$',q);no=m and m[1];q=re.sub('(?i)теснолинейка|разпределителна|фериботна|-запад| запад|мина |Дунав мост 2','',m[2] if m else q)
                    elif r=='sk':
                        no=None;q=re.sub(r'(?i)^(?:pozůstatky|pozostatky|lesní|železnice|trasa|bývalej|bývalá|lesnej|železnica|modernizácia|trate|trať|ŽSR|\d+:?|[ ])+|\d+ mm|\d{4}-\d{4}|lesná železnica|, úsek.*','',q)
                        if ' - ' not in q and re.fullmatch('[A-Z][^-]+-[A-Z][^-]+',q): q=q.replace('-',' - ')
                    elif r!='it':
                        no=None;q=re.sub(r"(?i)^\s*(?:(?:l[ií]nea|l[ií]nia|liña|línea|ffcc|ff\.cc\.|f\.?c\.?|ferrocarril|antiguo?a?|antic|abandonat|directo|trazado|traçat|del?|proyecto|lav|alta|velocidad|linha|ramal|antiga|d[oae]s?|internacional|caminho|ferro|železniška|železnička|proga|pruga|bivša|[MRL]\d{3}|магистрална|регионална|локална|пруга|железничката?|жељезничка|линија|\d{3}|hekurudha|herkurudha|railway|σιδηροδρομική|γραμμή|παλαιά|νέα|κλάδος|\d{3} -)\b[ .:-]*)+",'',q);q=re.sub(r'(?i)railway line|railway|trenbidea|\bDG\b|\bHR\b|\bSRB\b|\bдг\b|d\.m\.|državna (?:meja|granica)|државна граница|\bкрак\b','',q)
                        if r in('es','esc','pt'): q=re.sub(r'(?<=[a-zà-ž]) a (?=[A-ZÀ-Ž])',' - ',q)
                    else:
                        no=None;t=re.search(r'(?i)\b(tran?m?via|tramvia|tranvie|tram)\b',q);w='路面電車' if t else ''
                        q=re.sub(r"(?i)^\s*(?:(?:vecchi[ao]|antica|ex|nuova|sedime|tracciato|raddoppio|tratta|prolungamento|progetto|greenway|variante|linea|ferroviaria|ferrovia|ferrovie|tranvia|tramvia|tranvie|rete|tranviaria|collegamento|canale|strada|abbandonata|incompiuta|di|del|della|originario|RFI L\.\d+|ferroviario|S\.F\.M\.)\b[ -]*)+",'',q);q=re.sub(r'\bC\.(?:le)?(?!\w)|\bA\.G\.|(?i:railway|vecchio tracciato)','',q);q=re.sub(r'(?<=\w)/(?=\w)',' - ',q)
                    p=[x.strip(' .,;:') for x in re.split(r'\s*(?:=>|→|–|—)\s*|\s+-+\s*|\s*-+\s+',q) if x.strip(' .,;:-')]
                    if len(p)==1 and '-' in q: p=[x.strip() for x in q.split('-')]
                    p=[x for x in p if x]
                    if len(p)>1 and all(x[:1].isupper() and len(x)<34 for x in p[:1]+p[-1:]):
                        z=[re.sub('（旧駅）|・?(中央駅|停留所|国境|・国・境)$','',kn(x,l['paths'][0]['coords'][0] if r!='it' else (9,44)) or '') for x in p];z=list(dict.fromkeys(x for x in z if x))
                        if len(z)>3: z=[z[0],z[len(z)//2],z[-1]]
                        if len(z)>1:
                            z=PA.setdefault((w,tuple(sorted((z[0],z[-1])))),z);n='〜'.join(z)+(w and 'の'+w or '線');a,b=z[0],z[-1]
                            t=dict(active=f'{a}と{b}を結ぶ線です。',freight=f'{a}と{b}を結ぶ線です。',abolished=f'{a}と{b}を結んでいた、いまはなくなった{w or "線"}です。').get(l['status'],f'{a}と{b}の間の、計画中か工事中の線です。')
                            if no and re.match(r'\s*\d{3}(?!\d)(?: \d\d)?\s*[-–]',k) and l['status'] in('active','freight'): t+=f'チェコの時刻表の{no}番です。'
                            if no and r in('hu','ro','bg') and l['status'] in('active','freight') and re.fullmatch(r'\d+\w?(\.\d)?',no): t+=f'{Z[r]}の鉄道の{no}番の線です。'
                            if w and dead: t+='イタリアの北の地方では、19世紀の終わりから、道の上を走る蒸気や電気の軌道がたくさんありました。'
                            L[k]=dict(name=n,color=col(n),text=t,src=SRC[r]);auto.append((k,n));continue
                    m=re.fullmatch(r"(?:Antig[ao] )?(Linha|Ramal) d[aeo]s? ([A-ZÀ-Ž][\w'’ -]+)",k) if r in('pt','br') else None
                    if m:
                        n=kn(m[2])+('線' if m[1]=='Linha' else '支線');L[k]=dict(name=n,color=col(n),text=f'「{k}」と呼ばれる'+('、いまはなくなった線です。' if dead else '線です。'),src=SRC[r]);auto.append((k,n));continue
                    m=re.fullmatch(r"(?:Gamla |Gamle |Gammel |Gamel |Vanha )?([A-ZÅÄÖÆØ][\w' ]+?)(?:banan|banen|bana|bane|sbanen|(?:kaupunki)?rata|n (?:kaupunki)?rata|metsärata|satamarata|Järnväg(?:ar)?|Jernväg|Jernbane|järnväg|raudtee(?:tamm)?|linjen)",k) if r in NB else None
                    if m:
                        z=re.sub('(?<=[^s])s$','',m[1]) if r in('se','no','dk') else m[1];n=(kn(z) or z)+'線'+('（昔の線）' if dead else '');L[k]=dict(name=n,color=col(n),text=f'「{k}」と呼ばれる'+('、いまはなくなった線です。' if dead else '線です。'),src=SRC[r]);auto.append((k,n));continue
                    m=re.fullmatch(r"(?:(?:Antigu?[ao]|Antígua) )?(?:Sub )?(Línea|Ramal|Ferrocarril|Linea|Enlace)(?: ferroviario)?(?: de(?: la| los)?| del| al?)? ([A-ZÑÁÉÍÓÚ0-9][\w'’. -]+)",k) if r in LA else None
                    if m and (m[1]!='Línea' or len(m[2])>3):
                        n=(kn(m[2]) or m[2])+dict(Ramal='支線',Enlace='連絡線',Ferrocarril='鉄道').get(m[1],'線')+('（廃線）' if dead else '');L[k]=dict(name=n,color=col(n),text=f'「{k}」と呼ばれる'+('、いまはなくなった線です。' if dead else '線です。'),src=SRC[r]);auto.append((k,n));continue
                    L[k]=dict(name=f'そのほかの廃線（{Z[r]}）',color='#8a8078',text='短い廃線や、名前だけではどこからどこまでか分からない廃線をまとめたものです。') if dead else dict(name=f'計画・工事中の短い線（{Z[r]}）',color='#8a8aa8',text='線路を増やしたり、付けかえたり、近道を造ったりする計画と工事をまとめたものです。') if l['status'] in('planned','construction') else dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='短い区間や、駅を通らない近道、名前だけではどこからどこまでか分からない線をまとめたものです。')
                    auto.append((k,'短'));continue
                if r in('pl','do','by'):
                    m=re.match(r'\D*?(?:nr|Nr|NR) ?(\d+)\S*(?:[: ,–-]+(.*))?$',k)
                    if m:
                        z=[PL(re.sub(r'\(.*?\)','',x).strip()) for x in re.split(r'\s+[-–—]\s+|[–—]',m[2] or '') if x.strip()];z=[x for x in z if x];z=z[:1]+z[-1:] if len(z)>1 else []
                        PA.setdefault(m[1],'〜'.join(z));e=PA[m[1]] or '〜'.join(z)
                        L[k]=dict(name=f'{m[1]}号線'+(f'（{e}）' if e else ''),color=col('PL'+m[1]),text=(f"{e.replace('〜','と')}を結ぶ線です。" if e else '')+f'ポーランドの鉄道には、1本ごとに番号があります。ここは{m[1]}番です。'+('いまは列車の走らない区間です。' if l['status']=='abolished' else ''),src=SRC[r]);continue
                if r in DE or r in('pl','be','nl','by'):
                    q=re.sub(r'\(.*?\)|\[.*?\]|(?i:railway line|railway|Streckenwechsel|Strw\b)[\d/ ]*|,? W ?\d+\b|,? Strw\.? ?[\d/]*|\bAbzw(?:eig(?:ung)?)?\.? | \d{4}(?:/\d{4})+|(?<=\w) (?:Rbf|Gbf|Hgbf|Pbf|Hp|Flm|HBF)\b','',k);q=re.sub(r'^(?:ehem\w*\.?|Ehem\w*\.?|alte|Alte|stillgelegte|Bahnstrecke|Eisenbahnstrecke|Strecke|Bahnlinie|Nebenbahn|KBS|VzG|NBS|ABS|Linia kolejowa|Dawna|dawna|Linia|Spoorlijn|spoorlijn|Spoorweg|Voormalige|Tracé|Ligne|ligne|Лінія|Чыгунка|[RSU]\w{0,4}\d+|\d{2,4}\w?(?:[.,/]\d+)*)(?:[: ]+|$)','',re.sub(r'^\s+','',q))
                    for _ in range(4): q=re.sub(r'^(?:Dawna|dawna|Dawny|Linia|linia|Tor|Bocznica|railway|ehem\w*\.?|Ehem\w*\.?|Bahnstrecke|Eisenbahnstrecke|Strecke|Bahnlinie|kolejowa|KBS|van|\d{2,4}\w?(?:[.,/]\d+)*)(?:[:, ]+|$)','',q)
                    p=[x.strip(' .,:') for x in re.split(r'\s*(?:=>|<=>|⇔|↔|→|<->|->|–|—)\s*|\s+-+\s*|\s*-+\s+',q) if x.strip(' .,:>')]
                    if len(p)==1 and re.fullmatch(r"[A-ZÄÖÜŁŚŻ][^-\s]+-[A-ZÄÖÜŁŚŻ][^-\s]+",q.strip()): p=q.strip().split('-')
                    if len(p)>1 and all(re.match(r"[A-ZÄÖÜŁŚŻĆА-ЯЎІ'’]",x) and len(x)<36 for x in p):
                        z=[kn(x) for x in (p[0],p[-1])]
                        if all(z) and z[0]!=z[1]:
                            z=[re.sub(r'・?(中央駅|旅客駅|貨物駅|駅|分岐|国境)$','',x) or x for x in z];z=PA.setdefault(tuple(sorted(z)),z);w='OpenStreetMapに登録されている線です。'
                            t=dict(active=f'{z[0]}と{z[1]}を結ぶ線です。',freight=f'{z[0]}と{z[1]}を結ぶ貨物の線です。',abolished=f'{z[0]}と{z[1]}を結んでいた、いまはなくなった線です。').get(l['status'],f'{z[0]}と{z[1]}を結ぶ計画の線です。')
                            L[k]=dict(name=f'{z[0]}〜{z[1]}線',color=col(z[0]+z[1]),text=t,src=SRC[r]);auto.append((k,L[k]['name']));continue
                    m=re.fullmatch(r"([A-ZÄÖÜ][\w\- ]+?)[- ]?(bahn|Bahn|strecke|Strecke|Eisenbahn|eisenbahn|Kleinbahn|kleinbahn|Kreisbahn|kreisbahn|Lokalbahn|lokalbahn|Industriebahn|Waldbahn|Hafenbahn|kurve|Kurve)",q.strip()) if r in DE else None
                    if m and not re.match('(Alte|Ehem|Die|Museum|Anschl|Klein|Park|Gruben|Feld|Güter|Industrie|Verbindung|Eisen|Straßen|S-|U-)',m[1]) and kn(m[1]):
                        t={'bahn':'鉄道','strecke':'線','kurve':'曲線'}.get(m[2].lower(),'')or{'eisenbahn':'鉄道','kleinbahn':'軽便鉄道','kreisbahn':'郡鉄道','lokalbahn':'地方鉄道','industriebahn':'工業鉄道','waldbahn':'森の鉄道','hafenbahn':'港の鉄道'}[m[2].lower()]
                        n=kn(m[1])+t;L[k]=dict(name=n,color=col(n),text=f'「{m[0]}」と呼ばれる'+('、いまはなくなった線です。' if l['status']=='abolished' else '線です。'),src=SRC[r]);auto.append((k,n));continue
                    L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='短い区間や、駅を通らない近道、名前だけではどこからどこまでか分からない線をまとめたものです。') if l['status']!='abolished' else dict(name=f'そのほかの廃線（{Z[r]}）',color='#8a8078',text='短い廃線や、名前だけではどこからどこまでか分からない廃線をまとめたものです。')
                    auto.append((k,'短'));continue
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
        O=dict(script='en',native='現地の表記',clipShrink=0,lines=L,stations=S,dropStations=sorted(ng),assign=[],drop=[],addRaw=[],near=sa_near.NEAR.get(r,[]))
        if T:
            SK='狭軌の|' if r in('by',) else ''
            G=in_ways.graph(r,SK+'路面電車|地下鉄|モノレール|ケーブルカー|引込線|[Вв]узькокол|дитяча',.012,lambda l:not l.get('route'))
            q=sorted(sp|{l['name'] for l in X if '登録がない' in l['name'] and not re.search('登録がない(鉄道|狭軌の鉄道)',l['name'])}|({l.get('native') or l['name'] for l in X if l['status'] in('abolished','planned')} if r in('ch','ua','by') else set()))
            O['assign']=[dict(match='(?!(?:'+'|'.join(map(re.escape,q))+')$).*',lines=in_ways.ways(T,*G)[1],tol=.012,**({} if r in('ch','ua','by') else dict(skip=['abolished','planned','construction'])))]
        wr=lambda:json.dump(O,open(R+f'overrides/{r}.json','w'),ensure_ascii=False,indent=0)
        wr();km=lambda p:sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111 for a,b in zip(p['coords'],p['coords'][1:]))
        Q={}
        for x in localize.apply(R+'..',r,json.load(open(R+f'regions/{r}.osm.json'))): Q[x['name'].replace('（廃止区間）','')]=Q.get(x['name'].replace('（廃止区間）',''),0)+sum(map(km,x['paths']))
        kp=[]
        for k,n in auto:
            if n!='短' and Q.get(n,0)<(0 if r in IS else 3 if r in GEN else 12 if T else 6): L[k]=dict(name=f'短い線・近道の線（{Z[r]}）',color='#8a96a0',text='短い区間や、駅を通らない近道をまとめたものです。') if L[k].get('text','')[-9:]!='なくなった線です。' else dict(name=f'そのほかの廃線（{Z[r]}）',color='#8a8078',text='短い廃線をまとめたものです。')
            elif n!='短': kp.append((k,n,round(Q.get(n,0))))
        wr();print('##',r,'駅',len(S),'読めない',sorted(ng)[:400],'\n 自動',len(kp),kp[:200],'\n 短い',[f"{n}:{z}" for z,n in sorted(((round(sum(km(p) for p in l['paths'])),l.get('native') or l['name']) for l in X if (l.get('native') or l['name']) in dict(auto) and L[l.get('native') or l['name']]['name'][:3] in('短い線','そのほ')),reverse=True)[:90]] if r in DE or r in('pl',)+GEN else [k for k,n in auto if n=='短'][:80])
if __name__=='__main__': main(sys.argv[1:] or list(Z))
