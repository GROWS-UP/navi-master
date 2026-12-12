# navi-master

ナビ（自分用のカーナビアプリ）が使うマスタデータの配布元。都道府県ごとの SQLite（`JP-10.db.gz` など）と一覧（`manifest.json`）を、毎月 GitHub Actions で作り直して Releases に置く。

## 配布
- 置き場所: `https://github.com/GROWS-UP/navi-master/releases/latest/download/manifest.json`
- 各都道府県のファイルは `manifest.json` に名前・件数・指紋（sha256）を載せる。アプリは指紋を確かめてから入れ替える
- 作り直し: 毎月4日 3:17（日本時間）。手動は Actions の build-master から（都道府県の指定も可）。古い版は3つまで残す

## 中身
| 表 | 内容 | 元データ |
|---|---|---|
| お店・施設 | 名前・読み・住所・電話番号・種類（日本語）・位置 | Overture Maps Foundation places（CDLA-Permissive-2.0 / Apache-2.0） |
| mark | 信号のある交差点と交差点名、IC・JCT・SA・PA | Overture Maps base/infrastructure（元は OpenStreetMap、ODbL） |
| town・block | 町・番地の位置 | 国土交通省 位置参照情報（街区レベル・大字町丁目レベル） |

- 種類の日本語は `genres.py` の表。電話番号などの事実は作らず、元データにある物だけを使う
- 同じ名前で 40m 以内の物は1つにまとめる。確からしさ 0.4 未満と閉店は入れない

## 出典
- © Overture Maps Foundation
- © OpenStreetMap contributors（ODbL 1.0）
- 「位置参照情報」（国土交通省）を加工して作成

## 手元で作る
```bash
pip install duckdb sudachipy sudachidict_core
python3 build_places.py JP-10    # 群馬県だけ
python3 build_places.py all      # 全都道府県
```
`out/` にファイルと `manifest.json` ができる。
