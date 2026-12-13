# お店・施設のマスタデータ（ナビ用）

都道府県ごとの SQLite（`JP-10.db.gz` など）と一覧（`manifest.json`）を作る。アプリは一覧を見て、新しい分だけ自動で入れ替える。

- 元データ: Overture Maps Foundation の places（CDLA-Permissive-2.0 / Apache-2.0）と divisions（都道府県の境界）
- 公共施設（役所・公民館・学校・消防署・警察署・交番・図書館・体育館・福祉施設など）: OpenStreetMap（Geofabrik の地方ごとの最新データを毎回取り、`osm_public.py` と osmium-tool で絞る。ODbL、画面に出典を出す）。Overture より優先し、同じ施設（名前が含み合い 150m 以内）の Overture の行は外す
- 元データの種類の誤り（中学校が「高校」など）は `genres.py` の `refine` が名前の言葉で直す
- 信号と交差点名・高速の IC・JCT の点（mark の表）: Overture の base/infrastructure（元は OpenStreetMap、ODbL。画面に出典を出す）。信号は 35m 以内を1つの交差点にまとめる
- 住所（town・block の表）: 国土交通省の位置参照情報（街区レベル a・大字町丁目レベル b）。新しい年度から順に探して取る。出典を画面に出す
- IC・JCT・SA・PA: 上と同じ motorway_junction の点。名前に SA・PA が入る物は kind=rest
- 項目: 名前・照合用の形（key）・読み（yomi、辞書は Sudachi）・住所・電話番号・種類（日本語）・ジャンルのまとまり・位置
- 種類の日本語は `genres.py`（Claude が付けた表）。元データに新しい分類が増えたら足す。電話番号などの事実は作らない（元データにある物だけ）
- 同じ名前で 40m 以内の物は1つにまとめる。確からしさ 0.4 未満と閉店は入れない

## 作る
```bash
pip install duckdb sudachipy sudachidict_core
python3 osm_public.py                  # 公共施設を取る（osmium-tool が要る。先に実行）
python3 build_places.py JP-10          # 群馬県だけ（約1分）
python3 build_places.py all            # 全都道府県
```
`out/` にファイルと `manifest.json` ができる。

## 自動更新（配布）
公開リポジトリ `GROWS-UP/navi-master` に、このフォルダの `build_places.py`・`genres.py`・`osm_public.py` と、`workflows/build.yml`（置き場所は `.github/workflows/build.yml`）を置く。
毎月4日に GitHub Actions が作り直し、Releases の latest に置く。アプリの既定の配布元は
`https://github.com/GROWS-UP/navi-master/releases/latest/download`。
アプリは 設定「データの自動更新」（切・1週間・1か月）の間隔で一覧を確かめ、取り込み済みの都道府県のうち新しくなった分だけ、指紋（sha256）を確かめてから入れ替える。

## 高さ・幅・重さの制限（2026-12-13 追加）
- `osm_public.py` が OpenStreetMap の maxheight・maxwidth・maxweight・maxlength を `osm_limits.ndjson` に出し、`build_places.py` が mark の表に kind `max_height`・`max_width`・`max_weight`・`max_length`（name は数。m または t）で入れる。
- アプリは、登録した車両の寸法を超える制限が道順の上にあれば注意（寸法制限）を出す。
