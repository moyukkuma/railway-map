# 鉄道路線図マップ

日本・樺太・台湾の鉄道を、現役線・廃線・計画線・未成線まで描き分けた路線図マップです。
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
| `tools/osm2src.py` | OpenStreetMap の国別データを `src/` に取り込む |

## データを直す

`src/regions/` のファイルを直して、作り直します。

    pip install tippecanoe shapely osmium
    python3 tools/build.py

`docs/tiles/` と `docs/data/` は毎回作り直されるので、直接編集しないでください。

路線1本の主な項目：`id`・`name`・`operator`・`color`・`status`・`summary`・`paths`（`status` と `coords`［経度, 緯度］）・`branches`（駅の列）・`notes`・`future`・`sources`。
`trunk: true` の路線は、広い範囲を見ているときにも描かれます。

`status`：active 現役／hsr 新幹線／freight 貨物線／suspended 運休中／abolished 廃線／former 旧日本領の路線／construction 建設中／planned 計画中／unbuilt 未成線／dedicated BRT専用道／road BRT一般道

## 国を足す

例：韓国

    wget https://download.geofabrik.de/asia/south-korea-latest.osm.pbf
    python3 tools/osm2src.py south-korea-latest.osm.pbf --id kr --name 韓国
    python3 tools/build.py

地域の一覧と表示範囲は自動で増えます。鉄道の多い国は `--trunk-only` で幹線だけにできます。
日本と台湾はすでに入っているので、この方法では足さないでください。二重になります。

GitHub に置けるのは1ファイル100MBまで、サイト全体で1GBまでです。ビルドの最後に各ファイルの大きさが出ます。

## 利用条件

[DATA_LICENSE.md](DATA_LICENSE.md) を必ず読んでください。**このままの形では商用利用できません。**
