"""OpenStreetMap から公共施設（役所・公民館・学校・消防・警察・図書館・体育館・福祉施設など）を取り出す。

Overture Maps は店に強く公共施設が薄いので、新しさの点でも OpenStreetMap で補う。
Geofabrik の地方ごとの全データ（毎日更新）を取り、osmium-tool で必要な物だけに絞り、1行1件の JSON（osm_public.ndjson）にする。
build_places.py は、この JSON があれば読み、同じ施設の Overture の行より優先する。

使い方:  python3 osm_public.py            # 全地方を取って osm_public.ndjson を作る（osmium-tool が要る）
         python3 osm_public.py --parse a.geojsonseq b.geojsonseq   # 絞り込み済みの geojsonseq から作る（試験用）
出典: © OpenStreetMap contributors (ODbL)。画面に出典を出す。
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import genres  # noqa: E402

REGIONS = ["hokkaido", "tohoku", "kanto", "chubu", "kinki", "chugoku", "shikoku", "kyushu"]
BASE = "https://download.geofabrik.de/asia/japan/{}-latest.osm.pbf"
OUT = os.path.join(HERE, "osm_public.ndjson")
WORK = os.environ.get("OSM_WORK", os.path.join(HERE, "osm_work"))

# osmium tags-filter に渡す条件（名前のある物だけを後で使う）
FILTERS = [
    "nwr/amenity=townhall,community_centre,fire_station,police,library,courthouse,school,kindergarten,college,university,social_facility,hospital",
    "nwr/office=government",
    "nwr/leisure=sports_centre,stadium,swimming_pool",
]

_JA = re.compile(r"[ぁ-ゖァ-ヶ一-鿿]")
_SPORT_OK = ("体育館", "武道館", "運動", "競技場", "球場", "アリーナ", "体育センター", "スポーツセンター", "スポーツ広場", "プール")
_PRIVATE = genres._NOT_PRIVATE_GYM + ("クラブ", "スクール", "教室", "道場")


def name_of(tags: dict) -> str:
    n = (tags.get("name:ja") or tags.get("name") or "").strip()
    return n if _JA.search(n) else ""


def classify(tags: dict, name: str):
    """OpenStreetMap の印と名前から、画面に出す種類を決める。使わない物は None"""
    if tags.get("access") in ("private", "no", "customers") or tags.get("disused") == "yes":
        return None
    am, off, lei = tags.get("amenity", ""), tags.get("office", ""), tags.get("leisure", "")
    if am == "townhall" or (off == "government"):
        return genres.refine("役所", name)
    if am == "community_centre":
        return "公民館" if "公民館" in name else genres.refine("公共施設", name)
    if am == "fire_station":
        return "消防署"
    if am == "police":
        return "交番" if any(w in name for w in ("交番", "駐在所")) else "警察署"
    if am == "library":
        return "図書館"
    if am == "courthouse":
        return "裁判所"
    if am in ("school", "kindergarten", "college", "university"):
        if am == "kindergarten":
            return "幼稚園・保育園"
        base = "大学" if am in ("college", "university") else "学校"
        return genres.refine(base, name)
    if am == "social_facility":
        return "福祉施設"
    if am == "hospital":
        return "病院"
    if lei in ("sports_centre", "stadium", "swimming_pool"):
        if any(w in name for w in _PRIVATE) or not any(w in name for w in _SPORT_OK):
            return None
        return "体育館・運動施設"
    return None


def address_of(tags: dict) -> str:
    if tags.get("addr:full"):
        return tags["addr:full"].strip()
    parts = [tags.get(k, "") for k in ("addr:city", "addr:suburb", "addr:quarter", "addr:neighbourhood")]
    num = "-".join(x for x in (tags.get("addr:block_number", ""), tags.get("addr:housenumber", "")) if x)
    return "".join(p for p in parts if p) + num


def phone_of(tags: dict) -> str:
    return re.split(r"[;,]", tags.get("phone") or tags.get("contact:phone") or "")[0].strip()


def center(geom: dict):
    """点、または面の外側の頂点の平均（経度, 緯度）"""
    t, c = geom.get("type"), geom.get("coordinates")
    if t == "Point":
        return c[0], c[1]
    ring = c[0] if t == "Polygon" else c[0][0] if t == "MultiPolygon" else None
    if not ring:
        return None
    pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def parse(lines):
    for line in lines:
        line = line.strip().lstrip("\x1e")
        if not line:
            continue
        try:
            f = json.loads(line)
        except ValueError:
            continue
        tags = f.get("properties") or {}
        name = name_of(tags)
        if not name:
            continue
        lab = classify(tags, name)
        c = center(f.get("geometry") or {})
        if lab and c:
            yield {"name": name, "label": lab, "addr": address_of(tags), "phone": phone_of(tags), "lat": round(c[1], 6), "lon": round(c[0], 6)}


def extract(region: str) -> str:
    os.makedirs(WORK, exist_ok=True)
    pbf, small, seq = (os.path.join(WORK, f"{region}{x}") for x in (".osm.pbf", "-pub.osm.pbf", "-pub.geojsonseq"))
    urllib.request.urlretrieve(BASE.format(region), pbf)
    subprocess.run(["osmium", "tags-filter", pbf, *FILTERS, "-o", small, "--overwrite"], check=True)
    subprocess.run(["osmium", "export", small, "-f", "geojsonseq", "--geometry-types=point,polygon", "-o", seq, "--overwrite"], check=True)
    os.remove(pbf)
    return seq


def main(argv):
    seqs = argv[1:] if argv[:1] == ["--parse"] else [extract(r) for r in REGIONS]
    n = 0
    with open(OUT, "w", encoding="utf-8") as out:
        for s in seqs:
            with open(s, encoding="utf-8") as f:
                for row in parse(f):
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
                    n += 1
    print(f"公共施設 {n} 件 → {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
