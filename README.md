# 鉄道路線図マップ

日本・樺太・台湾・韓国・北朝鮮の鉄道を、現役線・廃線・計画線・未成線まで描き分けた路線図マップです。
MapLibre GL JS と PMTiles で作っていて、サーバーのプログラムは不要です。GitHub Pages にそのまま置けます。

## GitHub Pages に置く

1. GitHub で空のリポジトリを作る（無料プランでは Public にする）。
2. このフォルダで次を実行する。

       git init -b main
       git add .
       git commit -m "鉄道路線図マップ"
       git remote add origin https://github.com/<ユーザー名>/<リポジトリ名>.git
       git push -u origin main

3. リポジトリの Settings → Pages で、Source を「Deploy from a branch」、Branch を `main` と `/docs` にして Save。

数分後に `https://<ユーザー名>.github.io/<リポジトリ名>/` で開けます。

手元で見るときは `python3 tools/serve.py` を実行して http://localhost:8000/ を開きます。
`python3 -m http.server` では、PMTiles に必要な Range リクエストに対応していないため線が出ません。

## 中身

| 場所 | 内容 |
|---|---|
| `docs/` | 公開されるサイト。`index.html`・`app.js`・`style.css` のほかは自動で作られる |
| `docs/tiles/` | 線路と駅のタイル（PMTiles）。利用条件ごとに1ファイル |
| `docs/data/` | 路線一覧・駅一覧・路線の詳細 |
| `src/config.json` | 地域、表示範囲、利用条件の一覧 |
| `src/regions/<地域>.<種類>.json` | 編集するもとのデータ |
| `tools/build.py` | `src/` から `docs/tiles/` と `docs/data/` を作る |
| `src/overrides/<地域>.json` | OSMから取り込んだ路線に付ける日本語名・旧名・歴史 |
| `tools/osm2src.py` | OpenStreetMap の国別データを `src/` に取り込む |

## データを直す

`src/regions/` のファイルを直して、作り直します。

    pip install tippecanoe shapely osmium
    python3 tools/build.py

`docs/tiles/` と `docs/data/` は毎回作り直されるので、直接編集しないでください。

路線1本の主な項目：`id`・`name`・`operator`・`color`・`status`・`summary`・`paths`（`status` と `coords`［経度, 緯度］）・`branches`（駅の列）・`notes`・`future`・`sources`。
`trunk: true` の路線は、広い範囲を見ているときにも描かれます。

`status`：active 現役／hsr 高速鉄道／freight 貨物線／suspended 運休中／abolished 廃線／former 昔は日本の路線だった現役の線／construction 建設中／planned 計画中／unbuilt 未成線／dedicated BRT専用道／road BRT一般道

## 国を足す

`src/osm-countries.json` に1行足して push すると、GitHub Actions（`.github/workflows/import-osm.yml`）が
[Geofabrik](https://download.geofabrik.de/) から OpenStreetMap の国別データをダウンロードし、取り込みとビルドをして自動でコミットします。

    "kr": {"name": "韓国", "url": "https://download.geofabrik.de/asia/south-korea/south-korea-latest.osm.pbf"}

- URL は Geofabrik の各国ページにある `.osm.pbf` のリンクを使います。
- 鉄道の多い国は `"trunkOnly": true` を付けると幹線だけになります。
- `"hold": true` を付けた国は、取り込むだけでサイトには出しません（日本語名などの準備用）。
- 最新のデータに更新するときは、Actions の「OSM取り込み」を国idを指定して実行します。
- 切り出しデータに隣の国が混ざるときは、`src/clip/<id>.geojson` に国の範囲（Polygon / MultiPolygon）を置きます。
- 日本語名・昔の駅名・歴史は `src/overrides/<id>.json` に書きます。取り込み直しても消えません。
- 手元で動かすときは `python3 tools/import_osm.py && python3 tools/build.py`。
- 日本と台湾はすでに入っているので、この方法では足さないでください。二重になります。

GitHub に置けるのは1ファイル100MBまで、サイト全体で1GBまでです。ビルドの最後に各ファイルの大きさが出ます。

## 利用条件

[DATA_LICENSE.md](DATA_LICENSE.md) を必ず読んでください。**このままの形では商用利用できません。**

## 貨物線（日本・台湾）

旅客線のデータを別に持っている日本と台湾は、OSMから貨物線だけを取り出しています。

1. Actions の「OSM取り込み」が `tools/osm_freight.py` で候補を `src/freight/` に書き出します（設定は `src/osm-freight.json`）。
2. `python3 tools/freight2src.py`（日本）と `python3 tools/freight2src_tw.py`（台湾）で、名前ごとにまとめて `src/regions/<地方>.osm.json` に書きます。説明文や除外の指定は `src/overrides/jp-freight.json` と `taiwan-freight.json` です。
3. `src/freight/moved.json` は、概略で描いていた線をOSMの位置に置き換えた路線の一覧です。

`src/osm-countries.json` では、`area`（行政区域の wikidata 番号）で範囲をしぼり、`spurs` で引込線も取り込めます。`hold` を付けると、取り込むだけで公開はしません。

## 香港・マカオ・深圳・福建省

地下鉄やトラムは、OSMの運転系統（route リレーション）と停車順から作っています（`routes` の指定）。駅名と路線名は、現地の漢字を日本の字体に直したものです。`src/overrides/{hk,mo,sz,fj}.json` で直せます。

## 中国東北部（遼寧省・吉林省・黒竜江省・内モンゴル東部）

旧満鉄・東清鉄道・満洲国鉄の路線名は路線名の「旧 〜」と説明文に、旧駅名は `src/overrides/{ln,jl,hl}.json` の `stations` の `old` に入れています。黒竜江省は `src/clip/hl.geojson` でロシア側を除いています。

## 北京・天津・河北

京奉・京張・京漢・津浦・正太鉄路などの旧名は、路線名の「旧 〜」と説明文に入れています。北京市と天津市の範囲は、河北省のデータに入っている行政区域から作ったもの（`src/clip/{bj,tj}.geojson`）を使います。

## 江蘇省・上海

津浦・滬寧・滬杭甬・江南鉄路などの旧名は、路線名の「旧 〜」と説明文に入れています。下関〜浦口の連絡船、蘇嘉鉄路、南京市鉄路、呉淞鉄路、上海の昔の路面電車と浦東の小鉄道は、`addRaw` で足した概略の線です。蘇州と南通の地下鉄は、OSMで路線名が重なるので `split` で分けています。

## 山東省から南の中国の海岸（山東・浙江・広東・広西・海南）

範囲は `src/clip/{sd,zj,gd,gx,hi}.geojson` です。山東省では、済南と青島の地下鉄の路線名がOSMで重なるので `split` で分けています。台棗鉄路と台趙支線は概略の線です。

## 中国の内陸（河南から新疆・チベットまでの17地域）

省をまたぐ幹線の名前・色・説明は、`tools/make_zh_overrides.py` の `NAT` にまとめてあり、どの省でも同じものを使います。省ごとの地下鉄や地方線は、各関数（`ha` `hb` `hn` `ah` `jx` `sx` `sn` `sc` `cq` `gz` `yn` `gs` `nx` `qh` `xj` `xz` `nw`）で付けています。

湖北・湖南の廃線は、線ごとに分けて歴史を付けています。`tools/localize.py` の `addStations` は、線はOSMにあっても駅の登録がない廃線に、町の位置をもとに駅を足す仕組みです（線の上のいちばん近い点に置き、4kmより遠い町は使いません）。

## 名前の登録がない廃線（中国）

OSMに名前なしで登録されている廃線は、`tools/unnamed_1〜4` で分けて `src/overrides/<地域>.auto.json` に書き出します。近くにまとまった線を1つのかたまりにし、両端がいまの線につながるものは「その線の旧線」、引き込み線の印が付いたものは「専用線の跡」、資料で確かめたもの（`unnamed_4_name.py` の `M`）は線の名前と歴史を付けます。どれでもないものは、近くの駅や町の名前で「○○〜○○の廃線（線名不明）」とします。旧線・専用線の区別は位置とタグからの推定です。

## イギリス（イングランド `eng`・スコットランド `sct`・ウェールズ `wls`・北アイルランド `nir`）

駅名と路線名のカタカナは `tools/uk_kana.py` の辞書から作ります。駅名は、すべての言葉が辞書にあるときだけカタカナにし、ないときは英語のままです。主な路線の名前・色・説明は `tools/make_uk_overrides.py` の `M` にあります。名前の登録がない廃線は、中国と同じ `tools/unnamed_1・2・4`（引数 `uk`）で分けています。マン島とチャネル諸島、アイルランド共和国は入っていません。

## アイルランド共和国（`irl`）・ベトナム（`vn`）・フィリピン（`ph`）

アイルランド共和国の名前と説明は `tools/make_uk_overrides.py` の `MI`、ベトナムとフィリピンは `tools/make_sea_overrides.py` にあります。ベトナム語とフィリピンの地名のカタカナは、つづりの規則から自動で作ります（慣用の読みは `VX` `PX`）。名前の登録がない廃線は `tools/unnamed_1・2・4`（引数 `irl,vn,ph`）で分けています。

建設中・計画中の区間が合わせて150kmより長い線は、引いた地図（ズーム3〜）でも表示します（`tools/build.py` の `LP`）。

## カンボジア・タイ

- 線は OpenStreetMap（ODbL）から作り、名前・色・説明は `tools/make_sea_overrides.py` の `KH`・`TH` の表で付けています。
- タイの駅名は、OSM の英字の読み（`tools/th_kh_names.json`）からカタカナに変え、主な駅は `TS`・`TX` の手書きの表で直しています。長音などは実際の発音とずれることがあります。
- 泰緬鉄道のミャンマー側、クラ地峡横断鉄道、パークナーム鉄道、プラプッタバート軌道、バンコクの路面電車、プノンクロムの小さな鉄道は OSM にないため、おおよその位置で手で描いています。
- デンチャイ〜チェンコーン線とバーンパイ〜ナコーンパノム線は、OSM で一部が営業中になっていますが、建設中として描いています。

## ラオス・ミャンマー・マレーシア・シンガポール

- 名前・色・説明は `tools/make_sea2_overrides.py` の表で付けています。
- ミャンマーの国鉄とマレーシアのKTMは、OSM では路線ごとの名前がほとんどありません。`WAY` の表に書いた町を順にたどって線路の上の最短の道を探し、いちばん近い線に割り当てています（`src/overrides/*.json` の `assign`、処理は `tools/localize.py`）。
- 駅が点ではなく建物の形で登録されている国は、`src/osm-countries.json` の `areaStations` で取り込みます（マレーシア・シンガポール・ミャンマー・ラオス・ベトナム・フィリピン）。
- ミャンマーの駅名は英字のつづりから自動でカタカナにしているため、実際の発音とずれることがあります。
- ジョホール木製鉄道、サラワク鉄道、ペナンの路面電車、シンガポールのタンクロード線と、ビエンチャン〜ブンアン、中国ミャンマー鉄道、クアラルンプール〜シンガポール高速鉄道の計画線は、おおよその位置で手で描いています。

## インドネシア

- 名前・色・説明は `tools/make_id_overrides.py` の表で付けています。表にない線は「Jalur Kereta Api A–B」の形から自動で「A〜B線」と名付けます。
- 製糖工場のトロッコ（ドコービル）の跡は数が多いので、西・中部・東ジャワの3つにまとめています。
- 駅名は現地のつづりから自動でカタカナにし、主な地名は手書きの表（`IX`・`FN`）で直しています。
- ジャカルタの路面電車、バリクパパンの石油の鉄道、ジャカルタ〜スラバヤ高速鉄道の計画は、おおよその位置で手で描いています。

## バングラデシュ・スリランカ

- 名前・色・説明は `tools/make_bd_lk_overrides.py` の表、駅名の読みは `tools/sa_kana.py`（英字のつづりとベンガル文字の両方）で付けています。
- バングラデシュは OSM の線名がばらばらなので、町を順にたどって線路に割り当てています（`WB` の表）。
- `status='dead'` は、OSM では建設中・現役でも、資料では廃線・休止中の線に使います（ルプシャ〜バゲルハット、フェニ〜ベロニア、シレット〜チャタク）。
- ダッカメトロ1号線、ケラニ谷線の廃線、ウダプッセッラーワ鉄道、コロンボの路面電車、計画線・取りやめの線は、おおよその位置で手で描いています。

## インド・ブータン

- インドは北部・中部・東部・北東部・南部・西部の6つ（`inn` `inc` `ine` `ini` `ins` `inw`）に分けています。分け方は州の境界です。
- 線の名前と説明は `src/in-lines.txt`（`名前|駅の記号|説明|予定`）です。`tools/in_ways.py` が駅の記号を順にたどって線路の上の道を求め、OSM の線をいちばん近い線に割り当てます。`?` の付いた駅は、遠回りになるときは使いません。
- 地下鉄・貨物専用線・廃線など、OSM の名前で決まるものは `src/in-named.txt`（タブ区切り）です。同じ「ピンクライン」などが街をまたいで混ざるものは `tools/in_table.py` の `SP` で場所ごとに分けています。
- 書き出しは `python3 tools/make_in_overrides.py`。駅名はヒンディー語の表記があればそれから、なければ英字のつづりから自動でカタカナにしています。
- ブータンには鉄道がないので、計画線だけを `src/regions/bt.own.json` に手で描いています。

## ロシア

- 9つ（極東 `rfe`・シベリア `rsi`・ウラル `rur`・ヴォルガ `rvo`・北西部 `rnw`・カリーニングラード `rkg`・中央部 `rce`・南部 `rso`・北カフカス `rnc`）に分けています。分け方は州や地方の境界です。サハリンは `karafuto.osm.json` に入れています。
- 線の名前と説明は `src/ru-lines.txt`（駅名を `/` で順にたどる）、OSM の名前で決まるものは `src/ru-named.txt`、路面電車の街は `src/ru-trams.txt` です。書き出しは `python3 tools/make_ru_overrides.py`。
- 路面電車は、街をまたいで同じ「2号線」などが混ざるので、`localize.py` の `near` で、いちばん近い街ごとにまとめています。
- 駅名は `tools/ru_kana.py` で自動でカタカナにしています。長くのばす音（アクセント）はつづりから分からないので、主な地名だけ表（`X`）で直しています。
- クリミアなどウクライナの領土は、ロシアには入れていません。

## ニューヨーク・サンフランシスコ・ニュージーランド・シドニー

- 名前と説明は `src/en-named.txt`（`~` 区切り・上の行が優先）。書き出しは `python3 tools/make_en_overrides.py ny sf nz syd`。英語の読みは `tools/en_kana.py`（表にない語は自動）です。
- 3kmに満たない無名同然の線は「短い線」にまとめています。

## ルクセンブルク

- `tools/make_lu_overrides.py` に駅名と線の表があります。

## フランス・スイス・ウクライナ・トルコ

- 書き出しは `python3 tools/make_eu_overrides.py fr ch ua tr`。駅の並びで切り分ける線（スイス・ウクライナ）は `src/eu-lines.txt`、OSM の名前で決まる線は `src/eu-named.txt` です。フランスの「Ligne de X à Y」は「X〜Y線」と自動で付けています。
- 地下鉄・路面電車は `src/cities.json` の街ごとに分け、路線の名前を「街|種類|番号」にして取り込みます（`tools/osm2src.py`）。
- 駅名の読みは `tools/eu_kana.py`。フランス語・ドイツ語は espeak-ng の発音記号から作るので、`pip install espeakng-loader phonemizer` が要ります。
- クリミアはウクライナに入れています。戦争で止まった線は、OSM の登録のままです。

## ベルギー・オランダ・ドイツ・ポーランド・ベラルーシ

- 書き出しは `python3 tools/make_eu_overrides.py be nl by pl dn dw dm ds do`。ドイツは5つの地域に分け、名前の表は `src/eu-named.txt` の `de` をいっしょに使います。ポーランドの「Linia kolejowa nr N」は「N号線（A〜B）」になります。
- 駅名の読みは `tools/eu_kana.py`（オランダ語は espeak-ng、ポーランド語とベラルーシ語はつづりの決まり）。機械で作った読みなので、地元の呼び方と少しちがうことがあります。

## アメリカ・カナダ・オーストラリア

- 書き出しは `python3 tools/make_am_overrides.py`。ニューヨーク州・サンフランシスコ湾・シドニーのまわりは、前からある `tools/make_en_overrides.py` のままです。
- 名前で決まる線は `src/am-named.txt`（`{BN:A|B}` は「BNSF の A か B という線区」）、街の電車の説明は `src/am-cities.txt`、地名の読みは `src/en-places.txt` です。
- アメリカとカナダは「〇〇 Subdivision」という同じ名前が各社にあるので、`tools/osm2src.py --split-operator` で会社ごとに分けて取り込みます（Subdivision などの線区。`src/clip/` の範囲で州ごとに切り分け）。

## オーストリア・チェコ・イタリア・スペイン・ポルトガル・バルカンの国々

- 地域は `at` `cz` `it` `es` `esc`（カナリア諸島） `pt` `si` `hr` `ba` `me` `al` `gr` `xk` `mk` `rs`。北極圏の `gl`（グリーンランド）と `sj`（スヴァールバル諸島）もここで作ります。
- 名前は `tools/make_eu_overrides.py` が付けます。大きな線と説明は `src/eu-named.txt`、駅の並びから切り分ける線は `src/eu-lines.txt`、駅名の読みは `tools/eu_kana.py`（つづりから読むので、現地の読みと少しちがうことがあります）。
- `src/overrides/sj.json` は手で書いたものです。北極圏の計画線は `tools/make_world_concepts.py` に入れています。

## 速く表示するしくみ

- 線のタイルは地域のまとまりごとに分かれ、画面に入ったまとまりだけを読みます（`index.json` の `cells`）。一度読んだ部品はブラウザに保存します。
- 路線の一覧（`cat.json`）は地図が出たあと、駅の一覧（`stations/`）は検索したときに読みます。
- `tiles/world.pmtiles` は「引いても全部の国の線を出す」をオンにしたときだけ読む、簡単にした地図です。
- 左上の「この画面／全部」の数は、拡大しているときは画面に描いた線と駅、引いているときは `count.json` の場所ごとの集計から数えます。

## 点検（2026年12月）

- 中国・ロシア・アメリカを地域ごとに点検し、廃止された路面電車（コムソモリスク・ナ・アムーレ、ジェルジンスク、トヴェリ）が現役になっていた点、モスクワのモノレールの名前が別の街の線に付いていた点、2026年に開業した中国の高速鉄道の日付などを直しました。

## 日本の構想線

- 東京湾横断モノレール、日韓トンネル、第二青函トンネルのような「構想だけの線」は `tools/make_jp_concepts.py` の表から書き出しています。位置はおおよそです。

## タイルの分け方

- OSM のタイルは、地域のまとまりごとに `osm`（日本・東アジア・東南アジアほか）、`osm_in`、`osm_ru`、`osm_eu` などに分けています（`tools/build.py` の `PART`）。GitHub の1ファイル100MBの上限をこえないようにするためです。

## 漏れの確認（2026年12月）

- `tools/add_missing.py` … 前に取り込んだ地域（中国・韓国・北朝鮮・アイルランド）で漏れていた、建物の形で登録された駅と、韓国・北朝鮮の引込線・専用線を足しました。
- `tools/make_jp_shinkansen.py` … リニア中央新幹線と北海道新幹線（札幌延伸）の線を、OpenStreetMapの建設中の線路から作ります。
- `tools/make_world_concepts.py` … 海外の海峡トンネルなどの構想線（位置はおおよそ）。

## 英語・ローマ字での検索

`tools/search_names.py <日本の抜き出し> <台湾の抜き出し>` が `src/search-names.json` を作り、`tools/build.py` が `docs/data/names/` に書き出します。日本の駅の英語名は OpenStreetMap の `name:en`・`name:ja-Hira` から取り、登録がない駅は機械で付けた読みを検索だけに使います（画面には出しません）。

## ハンガリー・スロバキア・ルーマニア・ブルガリア・南極

- `hu`・`ro`・`bg` は線の番号がそろっているので `src/eu-named.txt`、`sk` は名前のない線が多いので `src/eu-lines.txt` の駅の並びで分けています。
- 南極（`src/regions/aq.own.json`）は OpenStreetMap に線路の登録がないので、記録のある場所を手で書いたものです。

## 南アメリカ

`ar`・`cl`・`br`・`uy`・`py`・`bo`・`pe`・`ec`・`co`・`ve`・`gy`・`sr`・`gf`。会社の名前だけの線や名前のない線は `tools/sa_near.py` の表で地方ごとに分け、番号だけの線は `tools/ends.py` で両端の町の名前を付けています。公開の前に `tools/check_docs.py` で目次と一覧の番号がそろっているか確かめます。
名前のない線のうち、どの鉄道か町の位置から分かるものは `sa_near.py` の `W` で本当の名前に分けています。`tools/build.py` は、中身が変わらない地域の結果を `/tmp/railmap-tilecache` に置いて使い回します。

## 廃線・計画線・未成線の駅

OpenStreetMap の別の書き方の廃駅（`historic=railway_station`、古い駅舎の建物、`razed:railway` など）と、Wikidata の廃駅・計画駅（CC0）を `src/stations/<地域>.json` に置き、300〜500m以内を通る廃線・計画線・未成線に割り当てています。

    python3 tools/stations_sup.py collect <st-osm.json> <st-wd.json>   # 駅の点を地域ごとに作る
    python3 tools/stations_sup.py merge                                 # src/regions に割り当てる

`osm2src.py` で取り込みなおしたときも自動で割り当てます。Wikidata に日本語名がある駅は、その名前を使います。

## 種別と重複の直し方
- `tools/tidy.py` が、海外の線を日本語にしたあとで直します（種別は長さがいちばん長いもの、残りは「一部は…」）。
- 旅客列車の系統が通らない線は貨物線にします（`tools/find_freight.py` → `src/freight-paths.json`）。
- 2つの名前で入っている線は `src/merge.txt` でまとめます。
- 点検は `python3 tools/build.py` のあとで `TIDY=1 python3 tools/audit_lines.py`。

## 島と小さな国
- 記号は `x` で始めます（`xfj` フィジー、`xnr` ナウル など）。OpenStreetMap に線がある所は、ほかの国と同じように取り込んでいます。
- 線の登録がない島と国の廃線・計画線は `tools/make_island_lines.py` の表から `src/regions/<記号>.own.json` に書き出します。資料にある駅や町を結んだ、おおよその位置です。
- サンマリノ・バチカン・モナコ・リヒテンシュタインの線は、まわりの国（イタリア・フランス・スイス・オーストリア）のデータに入っています。
- `tools/add_gaps.py` は、取り込みのときに落ちた線（埋め立て地、国境ぎわ、`dismantled` と登録された廃線など）を探して書き足します。
- 線の登録も、道すじの分かる資料も見つかっていない国：アンドラ、カーボベルデ、ガンビア、ギニアビサウ、クック諸島、グレナダ、コモロ、サモア、セーシェル、セントビンセント及びグレナディーン諸島、セントルシア、ソロモン諸島、ツバル、ドミニカ国、トンガ、ニウエ、バヌアツ、バハマ、パプアニューギニア、東ティモール、マーシャル諸島、ミクロネシア、モルディブ。このうちいくつかには、昔、農園や鉱山の短い軌道がありました。

## 線路のつくり（トンネル・橋・速度など）
- `tools/track_info.py <OSMのpbf> <地域…>` が、OpenStreetMapの登録を線の位置から写して `src/track-info/<地域>.json` に書きます。いまは日本だけです。線の形を変えたらやり直します（合わなくなると `build.py` が知らせます）。
- 公開するのは `docs/data/geo/<地域>.<種類>.<番号>.json` です。`{v:1, lines:{路線id:[区間…]}}`、区間は次のとおり。別のツールから読めます。
  - `s` 状態、`a` おおよその線、`c` 線の位置 `[経度,緯度]`、`m` 写せた割合（0〜1）
  - `k` `[始点からm, 終点m, "t"トンネル / "b"橋・高架, 重なりの順（登録がなければnull）]`
  - `v` `[始m, 終m, 最高速度km/h]`、`n` `[始m, 終m, 並ぶ線路の数]`、`g` 線路の幅mm
- どのファイルかは `data/index.json` の `catalogs`（`geo` があるもの）と `data/cat.json` の5番目の値（番号）で分かります。形を変えるときは `v` を上げます。
- 標高と、計画線・未成線のトンネルなどは入れていません。ゲーム用の高さも入れません（ツール側で決める）。
- 選ぶモード：`?pick` を付けて別のページの中に表示すると、タッチした路線・駅を親のページに `postMessage` で知らせ、親から送られた線を重ねます（同じサイトの rail-blueprint だけが使う）。
- 日本以外は `tools/track_info_all.py <pbfのフォルダー>` でまとめて作ります。

## 線の途切れ
- `tools/gaps.py` が、同じ路線の離れた線を見つけ、`build.py` が短い線でつなぎます（400m以内、まっすぐ続くなら1500mまで。元のデータは変えない）。`python3 tools/gaps.py <地域…>` で一覧を出せます。つないだ線は、位置データでは `"j":1` です。廃線で150mをこえるものは、おおよその線として薄く描きます。
- 名前の登録がない線（引込線など）は、位置データ（`data/geo`）に入れていません。

## 共用の駅
- 1つの駅がいくつもの路線の駅になっている所で、片方の路線から抜けないようにする道具が2つあります。
- `tools/shared_stations.py <station_databaseのフォルダー> [--write]`：日本の営業中の路線を元の駅データと突き合わせ、抜けた駅と順番を直します。
- `tools/terminals.py`：世界の路線で、線の端が別の路線の駅まで届いているのに一覧にない駅を探し、`src/terminals.json` に書きます（`build.py` が足す）。途中の駅は調べません。
