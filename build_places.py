#!/usr/bin/env python3
"""お店・施設のマスタデータを、都道府県ごとに作る。

元データ: Overture Maps の places（名前・住所・電話番号・分類・位置）と divisions（都道府県の境界）。
作る物: out/JP-10.db.gz のような SQLite（名前・照合用の形・読み・住所・電話番号・種類・位置）と manifest.json。
使い方: python3 build_places.py JP-10 [JP-11 ...]    （all で全都道府県）
必要: pip install duckdb sudachipy sudachidict_core
"""
import datetime
import gzip
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import unicodedata

import duckdb
from sudachipy import dictionary, tokenizer

RELEASE = os.environ.get("OVERTURE_RELEASE", "2026-11-18.0")
BASE = f"s3://overturemaps-us-west-2/release/{RELEASE}"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import genres  # noqa: E402

OUT = os.path.join(HERE, "out")
WORK = os.environ.get("MASTER_WORK", os.path.join(HERE, "work.duckdb"))
MIN_CONFIDENCE = 0.4
SAME_PLACE_M = 40.0
SCHEMA = 2

_tok = dictionary.Dictionary().tokenizer()
_MODE = tokenizer.Tokenizer.SplitMode.C
_KANA_ONLY = re.compile(r"^[ぁ-ゖァ-ヶー\s・]+$")
_POSTAL = re.compile(r"〒?\s*\d{3}-?\d{4}\s*")


def fold(s: str) -> str:
    """照合用の形。アプリの Kana.fold と同じ決まり（NFKC・カタカナ→ひらがな・小文字・空白なし）"""
    s = unicodedata.normalize("NFKC", s or "")
    out = []
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6:
            ch = chr(o - 0x60)
        if ch.isspace():
            continue
        out.append(ch.lower())
    return "".join(out)


def yomi(name: str) -> str:
    """読み（ひらがな）。かなだけの名前はそのまま、漢字は辞書で読む。記号は読まない"""
    n = unicodedata.normalize("NFKC", name or "")
    if _KANA_ONLY.match(n):
        return fold(n.replace("・", ""))
    parts = []
    for m in _tok.tokenize(n, _MODE):
        pos = m.part_of_speech()[0]
        if pos in ("補助記号", "空白"):
            continue
        parts.append(m.reading_form())
    return fold("".join(parts))


def tidy_addr(freeform, locality, pref_name: str) -> str:
    a = unicodedata.normalize("NFKC", freeform or "").replace("−", "-").replace("‐", "-").replace("ー", "ー")
    a = _POSTAL.sub("", a).strip(" ,、")
    a = re.sub(r"^日本[、,\s]*", "", a)
    if a.startswith(pref_name):
        a = a[len(pref_name):]
    loc = unicodedata.normalize("NFKC", locality or "").strip()
    if loc and a and loc not in a:
        # 「児玉郡上里町」と「上里町…」のように、郡を除いた町名が入っているなら足さない
        tail = re.sub(r"^.+郡", "", loc)
        if not a.startswith(tail):
            a = loc + a
    return (a or loc)[:80]


def tidy_phone(p) -> str:
    d = re.sub(r"\D", "", p or "")
    if d.startswith("81") and len(d) >= 11:
        d = "0" + d[2:]
    return d if 9 <= len(d) <= 11 else ""


def dist_m(a_lat, a_lon, b_lat, b_lon) -> float:
    k = math.cos(math.radians((a_lat + b_lat) / 2))
    return math.hypot((a_lat - b_lat) * 110_540.0, (a_lon - b_lon) * 111_320.0 * k)


def connect():
    con = duckdb.connect(WORK)
    con.execute("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial; SET s3_region='us-west-2'")
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy:
        con.execute(f"SET http_proxy='{proxy.split('://')[-1].rstrip('/')}'")
    ca = os.path.expanduser("~/.ccr/ca-bundle.crt")
    if os.path.exists(ca):
        try:
            con.execute(f"SET ca_cert_file='{ca}'")
        except Exception:
            pass
    con.execute(f"""CREATE TABLE IF NOT EXISTS region AS
        SELECT region AS code, names.primary AS name, bbox, geometry
        FROM read_parquet('{BASE}/theme=divisions/type=division_area/*', hive_partitioning=0)
        WHERE country='JP' AND subtype='region' AND bbox.xmin > 120 AND bbox.xmax < 155 AND bbox.ymin > 20 AND bbox.ymax < 47""")
    # OpenStreetMap の公共施設（osm_public.py が作る JSON）。あれば Overture より優先して入れる
    osm = os.environ.get("OSM_PUBLIC", os.path.join(HERE, "osm_public.ndjson"))
    con.execute("DROP TABLE IF EXISTS osm_public")
    if os.path.exists(osm) and os.path.getsize(osm) > 0:
        con.execute(f"""CREATE TABLE osm_public AS SELECT name, label, addr, phone, lat, lon
            FROM read_json_auto('{osm}', format='newline_delimited',
            columns={{name:'VARCHAR', label:'VARCHAR', addr:'VARCHAR', phone:'VARCHAR', lat:'DOUBLE', lon:'DOUBLE'}})""")
    else:
        con.execute("CREATE TABLE osm_public(name VARCHAR, label VARCHAR, addr VARCHAR, phone VARCHAR, lat DOUBLE, lon DOUBLE)")
    # 高さ・幅・重さの制限（osm_public.py が作る JSON）。mark の表に入れる
    lim = os.environ.get("OSM_LIMITS", os.path.join(HERE, "osm_limits.ndjson"))
    con.execute("DROP TABLE IF EXISTS osm_limits")
    if os.path.exists(lim) and os.path.getsize(lim) > 0:
        con.execute(f"""CREATE TABLE osm_limits AS SELECT kind, value, lat, lon
            FROM read_json_auto('{lim}', format='newline_delimited', columns={{kind:'VARCHAR', value:'DOUBLE', lat:'DOUBLE', lon:'DOUBLE'}})""")
    else:
        con.execute("CREATE TABLE osm_limits(kind VARCHAR, value DOUBLE, lat DOUBLE, lon DOUBLE)")
    return con


def fetch_limits(con, code: str):
    """都道府県の境界の中にある 高さ・幅・重さの制限。mark の行の形（kind, 値, key, yomi, 緯度, 経度）"""
    rows = con.execute(f"""
        SELECT o.kind, o.value, o.lat, o.lon FROM osm_limits o, (SELECT geometry g FROM region WHERE code='{code}') q
        WHERE ST_Contains(q.g, ST_Point(o.lon, o.lat))""").fetchall()
    seen, out = set(), []
    for kind, value, lat, lon in rows:
        key = (kind, round(lat * 1e5), round(lon * 1e5))
        if key in seen:
            continue
        seen.add(key)
        out.append((kind, f"{value:g}", "", "", key[1], key[2]))
    return out


def fetch_osm(con, code: str):
    """都道府県の境界の中にある OpenStreetMap の公共施設"""
    return con.execute(f"""
        SELECT o.name, o.label, o.addr, o.phone, o.lat, o.lon FROM osm_public o, (SELECT geometry g FROM region WHERE code='{code}') q
        WHERE ST_Contains(q.g, ST_Point(o.lon, o.lat))""").fetchall()


def fetch(con, code: str):
    """都道府県の境界の中にある place を取る（まず四角で絞り、次に境界で絞る）"""
    box = con.execute("select min(bbox.xmin), max(bbox.xmax), min(bbox.ymin), max(bbox.ymax), any_value(name) from region where code=?", [code]).fetchone()
    if box[0] is None:
        raise SystemExit(f"都道府県が見つからない: {code}")
    rows = con.execute(f"""
        WITH raw AS (
            SELECT names.primary AS name, basic_category AS cat, taxonomy.primary AS tax,
                   addresses[1].freeform AS freeform, addresses[1].locality AS locality, phones[1] AS phone,
                   confidence, operating_status AS status, ST_X(geometry) AS lon, ST_Y(geometry) AS lat
            FROM read_parquet('{BASE}/theme=places/type=place/*', hive_partitioning=0)
            WHERE bbox.xmin BETWEEN {box[0]} AND {box[1]} AND bbox.ymin BETWEEN {box[2]} AND {box[3]}
        )
        SELECT raw.* FROM raw, (SELECT geometry g FROM region WHERE code='{code}') q
        WHERE ST_Contains(q.g, ST_Point(raw.lon, raw.lat))
    """).fetchall()
    return box[4], rows


SAME_CROSSING_M = 35


def fetch_marks(con, code: str):
    """信号（交差点名つき）と 高速の IC・JCT の点。元は OpenStreetMap（Overture の base/infrastructure）"""
    box = con.execute("select min(bbox.xmin), max(bbox.xmax), min(bbox.ymin), max(bbox.ymax) from region where code=?", [code]).fetchone()
    return con.execute(f"""
        WITH raw AS (
            SELECT class AS kind, names.primary AS name, ST_X(geometry) AS lon, ST_Y(geometry) AS lat
            FROM read_parquet('{BASE}/theme=base/type=infrastructure/*', hive_partitioning=0)
            WHERE bbox.xmin BETWEEN {box[0]} AND {box[1]} AND bbox.ymin BETWEEN {box[2]} AND {box[3]}
              AND class IN ('traffic_signals', 'motorway_junction') AND ST_GeometryType(geometry) = 'POINT'
        )
        SELECT raw.* FROM raw, (SELECT geometry g FROM region WHERE code='{code}') q
        WHERE ST_Contains(q.g, ST_Point(raw.lon, raw.lat))
    """).fetchall()


def crossings(rows):
    """信号は、交差点の入口ごとに点があることが多い。近い点を1つの交差点にまとめ、名前は多い物を取る"""
    cell = {}
    groups = []
    for kind, name, lon, lat in sorted(rows, key=lambda r: (r[3], r[2])):
        name = unicodedata.normalize("NFKC", name or "").strip()
        if kind == "motorway_junction":
            # 「藤岡IC;藤岡PA(上り)」のように、1つの点に複数の名前が入っていることがある
            for part in re.split(r"[;、,]", name):
                part = part.strip()
                if part:
                    rest = re.search(r"(SA|PA|サービスエリア|パーキングエリア)", part) is not None
                    groups.append({"kind": "rest" if rest else "junction", "pts": [(lat, lon)], "names": [part]})
            continue
        key = (int(lat * 2000), int(lon * 2000))
        hit = None
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for g in cell.get((key[0] + dy, key[1] + dx), []):
                    la = sum(p[0] for p in g["pts"]) / len(g["pts"])
                    lo = sum(p[1] for p in g["pts"]) / len(g["pts"])
                    if dist_m(lat, lon, la, lo) < SAME_CROSSING_M:
                        hit = g
        if hit is None:
            hit = {"kind": "signal", "pts": [], "names": []}
            groups.append(hit)
            cell.setdefault(key, []).append(hit)
        hit["pts"].append((lat, lon))
        if name:
            hit["names"].append(name)
    out = []
    for g in groups:
        la = sum(p[0] for p in g["pts"]) / len(g["pts"])
        lo = sum(p[1] for p in g["pts"]) / len(g["pts"])
        name = max(set(g["names"]), key=g["names"].count) if g["names"] else ""
        out.append((g["kind"], name, fold(name) if name else "", yomi(name) if name else "", round(la * 1e5), round(lo * 1e5)))
    return out


ISJ = "https://nlftp.mlit.go.jp/isj/dls/data"
CACHE = os.path.join(HERE, "cache")


def isj_csv(code: str, kind: str):
    """国土交通省の位置参照情報（kind: a=街区レベル、b=大字・町丁目レベル）。新しい年度から順に探す"""
    import csv, io, urllib.request, zipfile
    os.makedirs(CACHE, exist_ok=True)
    num = code.split("-")[1]
    for v in range(30, 14, -1):
        name = f"{num}000-{v}.0{kind}.zip"
        path = os.path.join(CACHE, name)
        if not os.path.exists(path):
            try:
                with urllib.request.urlopen(f"{ISJ}/{v}.0{kind}/{name}", timeout=120) as r:
                    data = r.read()
            except Exception:
                continue
            if data[:2] != b"PK":
                continue
            open(path, "wb").write(data)
        z = zipfile.ZipFile(path)
        for n in z.namelist():
            if n.lower().endswith(".csv"):
                rows = list(csv.reader(io.StringIO(z.read(n).decode("cp932"))))
                return f"{v}.0{kind}", rows[1:]
    raise SystemExit(f"位置参照情報が取れない: {code} {kind}")


def addresses(code: str):
    """町（大字・町丁目）の一覧と、番地（街区符号・地番）の位置"""
    vb, towns_b = isj_csv(code, "b")
    va, blocks_a = isj_csv(code, "a")
    towns, order = {}, []
    for r in towns_b:
        key = (r[3], r[5])
        if key not in towns:
            towns[key] = [float(r[6]), float(r[7]), r[2]]
            order.append(key)
    sums, blocks = {}, {}
    for r in blocks_a:
        if len(r) < 12 or r[12:13] == ["1"]:   # 更新前の古い行は使わない
            continue
        key = (r[1], r[2])
        la, lo = float(r[8]), float(r[9])
        acc = sums.setdefault(key, [0.0, 0.0, 0])
        acc[0] += la; acc[1] += lo; acc[2] += 1
        no = unicodedata.normalize("NFKC", r[4]).strip()
        # 同じ番地が複数あるときは、代表の点を残す
        if no and ((key, no) not in blocks or r[11] == "1"):
            blocks[(key, no)] = (la, lo)
    for key, (sla, slo, n) in sums.items():
        if key not in towns:
            towns[key] = [sla / n, slo / n, ""]
            order.append(key)
    ids = {key: i + 1 for i, key in enumerate(order)}
    town_rows = [(ids[k], k[0], k[1], yomi(k[0]), yomi(k[1]), round(towns[k][0] * 1e5), round(towns[k][1] * 1e5)) for k in order]
    block_rows = [(ids[k], no, round(la * 1e5), round(lo * 1e5)) for (k, no), (la, lo) in blocks.items()]
    return f"{va}・{vb}", town_rows, block_rows


def build(con, code: str) -> dict:
    pref_name, rows = fetch(con, code)
    marks = crossings(fetch_marks(con, code)) + fetch_limits(con, code)
    isj_ver, town_rows, block_rows = addresses(code)
    items = []
    for name, cat, tax, freeform, locality, phone, conf, status, lon, lat in rows:
        name = unicodedata.normalize("NFKC", name or "").strip()
        if not name or (conf or 0) < MIN_CONFIDENCE or (status or "") in ("permanently_closed", "closed"):
            continue
        lab = genres.label(tax, cat, name)
        items.append((conf or 0, name, fold(name), tidy_addr(freeform, locality, pref_name), tidy_phone(phone), lab, genres.group(lab), lat, lon))
    # OpenStreetMap の公共施設（新しい）。Overture の同じ施設は外す
    osm_rows = fetch_osm(con, code)
    osm_items = [(0.95, n, fold(n), tidy_addr(a, None, pref_name), tidy_phone(p), lab, genres.group(lab), la, lo) for n, lab, a, p, la, lo in osm_rows]
    if osm_items:
        public = genres.PUBLIC_LABELS
        def same_facility(r):
            if r[5] not in public:
                return False
            for o in osm_items:
                if abs(o[7] - r[7]) < 0.002 and abs(o[8] - r[8]) < 0.002 and dist_m(o[7], o[8], r[7], r[8]) < 150 and (o[2] in r[2] or r[2] in o[2]):
                    return True
            return False
        items = [r for r in items if not same_facility(r)] + osm_items
    # 同じ名前で近い物は1つにまとめる（確からしさの高い方、住所や電話番号のある方を残す）
    items.sort(key=lambda r: (-(r[0]), -len(r[3]), -len(r[4])))
    kept, seen = [], {}
    for r in items:
        near = seen.setdefault(r[2], [])
        if any(dist_m(r[7], r[8], la, lo) < SAME_PLACE_M for la, lo in near):
            continue
        near.append((r[7], r[8]))
        kept.append(r)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{code}.db")
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE meta(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE place(id INTEGER PRIMARY KEY, name TEXT NOT NULL, key TEXT NOT NULL, yomi TEXT NOT NULL,
            addr TEXT NOT NULL, phone TEXT NOT NULL, genre TEXT NOT NULL, grp TEXT NOT NULL, lat INTEGER NOT NULL, lon INTEGER NOT NULL);
        CREATE TABLE mark(id INTEGER PRIMARY KEY, kind TEXT NOT NULL, name TEXT NOT NULL, key TEXT NOT NULL, yomi TEXT NOT NULL, lat INTEGER NOT NULL, lon INTEGER NOT NULL);
        CREATE TABLE town(id INTEGER PRIMARY KEY, city TEXT NOT NULL, town TEXT NOT NULL, cyomi TEXT NOT NULL, yomi TEXT NOT NULL, lat INTEGER NOT NULL, lon INTEGER NOT NULL);
        CREATE TABLE block(town INTEGER NOT NULL, no TEXT NOT NULL, lat INTEGER NOT NULL, lon INTEGER NOT NULL, PRIMARY KEY(town, no)) WITHOUT ROWID;
    """)
    db.executemany("INSERT INTO mark(kind,name,key,yomi,lat,lon) VALUES(?,?,?,?,?,?)", marks)
    db.executemany("INSERT INTO town VALUES(?,?,?,?,?,?,?)", town_rows)
    db.executemany("INSERT INTO block VALUES(?,?,?,?)", block_rows)
    db.executemany(
        "INSERT INTO place(name,key,yomi,addr,phone,genre,grp,lat,lon) VALUES(?,?,?,?,?,?,?,?,?)",
        [(n, k, yomi(n), a, p, g, gr, round(la * 1e5), round(lo * 1e5)) for _, n, k, a, p, g, gr, la, lo in kept],
    )
    built = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta = {"schema": str(SCHEMA), "code": code, "name": pref_name, "release": RELEASE, "built_at": built, "count": str(len(kept)),
            "signals": str(sum(1 for m in marks if m[0] == "signal")), "junctions": str(sum(1 for m in marks if m[0] in ("junction", "rest"))), "limits": str(sum(1 for m in marks if m[0].startswith("max_"))),
            "towns": str(len(town_rows)), "blocks": str(len(block_rows)), "address_version": isj_ver,
            "source": "Overture Maps Foundation (CDLA-Permissive-2.0 / Apache-2.0), OpenStreetMap contributors (ODbL, 公共施設と信号), 位置参照情報 国土交通省"}
    db.executemany("INSERT INTO meta VALUES(?,?)", meta.items())
    db.executescript("CREATE INDEX place_lat ON place(lat); CREATE INDEX place_grp ON place(grp, lat); CREATE INDEX place_phone ON place(phone); CREATE INDEX mark_lat ON mark(lat); CREATE INDEX town_city ON town(city);")
    db.commit()
    db.execute("VACUUM")
    db.close()
    raw = os.path.getsize(path)
    with open(path, "rb") as f, gzip.open(path + ".gz", "wb", compresslevel=9) as g:
        shutil.copyfileobj(f, g)
    sha = hashlib.sha256(open(path + ".gz", "rb").read()).hexdigest()
    info = {"code": code, "name": pref_name, "file": f"{code}.db.gz", "count": len(kept), "bytes": os.path.getsize(path + ".gz"),
            "raw_bytes": raw, "sha256": sha, "release": RELEASE, "built_at": built,
            "signals": sum(1 for m in marks if m[0] == "signal"), "named_signals": sum(1 for m in marks if m[0] == "signal" and m[1]),
            "junctions": sum(1 for m in marks if m[0] == "junction"), "rests": sum(1 for m in marks if m[0] == "rest"),
            "limits": sum(1 for m in marks if m[0].startswith("max_")),
            "towns": len(town_rows), "blocks": len(block_rows),
            "osm_public": len(osm_items), "with_addr": sum(1 for r in kept if r[3]), "with_phone": sum(1 for r in kept if r[4]), "source_rows": len(rows)}
    print(json.dumps(info, ensure_ascii=False))
    return info


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    con = connect()
    codes = [r[0] for r in con.execute("select distinct code from region order by 1").fetchall()] if argv == ["all"] else argv
    mpath = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {"schema": SCHEMA, "prefs": []}
    for code in codes:
        info = build(con, code)
        manifest["prefs"] = sorted([p for p in manifest["prefs"] if p["code"] != code] + [info], key=lambda p: p["code"])
    manifest.update({"schema": SCHEMA, "release": RELEASE, "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "source": "Overture Maps Foundation (CDLA-Permissive-2.0 / Apache-2.0), OpenStreetMap contributors (ODbL, 公共施設と信号), 位置参照情報 国土交通省"})
    json.dump(manifest, open(mpath, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
