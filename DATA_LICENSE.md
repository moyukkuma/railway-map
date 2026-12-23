# データの出典と利用条件

利用条件が違うデータを混ぜないよう、ファイル名の種類（`<地域>.<種類>.json`、`<種類>.pmtiles`）で分けています。
データを足すときも、条件の違うものを同じ種類に入れないでください。

| 種類 | 内容 | 条件 |
|---|---|---|
| `jp` | 日本の路線。[station_database](https://github.com/Seo-4d696b75/station_database) を加工。計画線・未成線と一部の廃線は独自に描いた概略 | CC BY 4.0。出典の表示が必要 |
| `n05` | 1950年以降の日本の廃線など。[国土数値情報 鉄道時系列データ](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N05-2023.html)（国土交通省）を [transit-japan-3d](https://github.com/torifo/transit-japan-3d) 経由で加工 | **非商用に限る**。出典の表示が必要 |
| `osm` | 台湾の現役線など、BRTの経路、北朝鮮・韓国など `osm2src.py` で足した国。© [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | ODbL 1.0。出典の表示が必要。加工したデータも ODbL で公開する |
| `osm` のうち台湾の現役線 | [交通部TDX運輸資料流通服務](https://tdx.transportdata.tw/)、加工版は [taiwan-rail-live](https://github.com/siriushsu/taiwan-rail-live) のデータ | 上に加えて政府資料開放授權條款第1版 |
| `tsc` | 台湾の製糖鉄道。[louisliutw/tsc_railway_map](https://github.com/louisliutw/tsc_railway_map) を加工 | CC BY 3.0 TW |
| `own` | 樺太。[Natural Earth](https://www.naturalearthdata.com/) の線と独自の調査 | 線はパブリックドメイン |
| `land` | 白地図の陸地。Natural Earth | パブリックドメイン |

`n05` を外して商用にしたいときは、`src/regions/*.n05.json` を消してビルドし直します。その場合は背景の衛星写真も差し替えが必要です。

## 背景（公開時にそれぞれの配信元から読み込む）

- 地図：[OpenFreeMap](https://openfreemap.org/)、© OpenMapTiles、データは OpenStreetMap
- 航空写真：[国土地理院 地理院タイル](https://maps.gsi.go.jp/development/ichiran.html)
- 衛星写真：[EOxCloudless](https://cloudless.eox.at/) 2024（EOX IT Services GmbH、Contains modified Copernicus Sentinel data 2024）。無料で使えるのは非商用のみ

## プログラム

- MapLibre GL JS、PMTiles：BSD-3-Clause（`docs/vendor/`）

- 日本と台湾の貨物線・専用線（`src/freight/`、`src/regions/*.osm.json`）は OpenStreetMap から取り出したもので、ODbL 1.0 の対象です。
