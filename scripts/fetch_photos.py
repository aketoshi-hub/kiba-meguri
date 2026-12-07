"""各スポットの位置と現地写真を、Wikidata と Wikimedia Commons から集める。

GitHub Actions で動かす（クラウドの作業環境からは Wikimedia に届かないため）。

流れ:
 1. data/spots.json の名前で Wikidata を検索し、登録された座標が spots.json の目安の座標から
    20km 以内のものを同じ場所と見なす（別の同名神社を拾わないため）
 2. 正確な座標・公式サイト・日本語版Wikipedia を data/geo.json に記録
 3. 画像（P18）と Commons のカテゴリ（P373）から、ライセンスを確かめた写真を最大6枚
    images/<id>/ に保存し、撮影者とライセンスを data/photos.json に記録
使い方:
    python scripts/fetch_photos.py             # まだ写真のないスポットだけ
    python scripts/fetch_photos.py --ids a,b   # 指定したスポット（やり直し）
"""
from __future__ import annotations

import argparse
import io
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from license_rules import AUTO, classify_license, strip_html  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SPOTS = ROOT / "data" / "spots.json"
GEO = ROOT / "data" / "geo.json"
PHOTOS = ROOT / "data" / "photos.json"
IMG_DIR = ROOT / "images"
UA = "kiba-meguri-photo-bot/0.1 (license-checked photo lookup for a shrine guide)"
WD = "https://www.wikidata.org/w/api.php"
CM = "https://commons.wikimedia.org/w/api.php"
MAX_PHOTOS = 6
SKIP_WORDS = ["map", "地図", "logo", "ロゴ", "plan", "案内図", "sign", "stamp", "goshuin", "御朱印", "diagram", "seal", "hiroshige", "utagawa", "hokusai", "ukiyo", "浮世絵"]

_last = [0.0]


def get_json(url: str, params: dict) -> dict:
    q = urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(f"{url}?{q}", headers={"User-Agent": UA})
    for attempt in range(6):
        wait = 1.2 - (time.monotonic() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))
        except urllib.error.URLError:
            if attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))
    return {}


def km(a, b, c, d):
    r = math.pi / 180
    x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


def claim(ent: dict, prop: str):
    for c in ent.get("claims", {}).get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            return v
    return None


def find_entity(s: dict) -> dict | None:
    names = [s.get("wd_name") or s["name"]]
    for sep in ("・", " "):
        if sep in s["name"]:
            names.append(s["name"].split(sep)[0])
    seen = []
    for n in names:
        res = get_json(WD, {"action": "wbsearchentities", "search": n, "language": "ja", "uselang": "ja", "limit": 7, "type": "item"})
        ids = [x["id"] for x in res.get("search", []) if x["id"] not in seen]
        seen += ids
        if not ids:
            continue
        ents = get_json(WD, {"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|sitelinks|labels", "languages": "ja"}).get("entities", {})
        best = None
        for qid in ids:
            e = ents.get(qid, {})
            co = claim(e, "P625")
            if not co:
                continue
            label = e.get("labels", {}).get("ja", {}).get("value", "")
            if not label or (n not in label and label not in n):
                continue  # 名前が合わない（川の名前で別のダムを拾う等）
            d = km(s["lat"], s["lng"], co["latitude"], co["longitude"])
            if d <= 20 and (best is None or d < best[0]):
                best = (d, qid, e, co)
        if best:
            d, qid, e, co = best
            return {"qid": qid, "lat": round(co["latitude"], 6), "lng": round(co["longitude"], 6),
                    "official": claim(e, "P856"), "image": claim(e, "P18"), "category": claim(e, "P373"),
                    "jawiki": e.get("sitelinks", {}).get("jawiki", {}).get("title"), "distance_km": round(d, 1)}
    return None


def category_files(cat: str, limit: int = 40) -> list[str]:
    d = get_json(CM, {"action": "query", "list": "categorymembers", "cmtitle": f"Category:{cat}", "cmtype": "file", "cmlimit": limit})
    return [m["title"].removeprefix("File:") for m in d.get("query", {}).get("categorymembers", [])]


def search_files(q: str, limit: int = 30) -> list[str]:
    """Commons をキーワードで探す（Wikidata に画像がないとき用）。位置の照合は pick_photos で行う。"""
    d = get_json(CM, {"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": limit})
    return [m["title"].removeprefix("File:") for m in d.get("query", {}).get("search", [])]


def file_info(name: str) -> dict | None:
    d = get_json(CM, {"action": "query", "titles": f"File:{name}", "prop": "imageinfo",
                      "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1400})
    for p in d.get("query", {}).get("pages", {}).values():
        ii = p.get("imageinfo")
        if ii:
            return ii[0]
    return None


def save_jpeg(url: str, path: Path) -> None:
    from PIL import Image  # Actions で pillow を入れる
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=80, optimize=True, progressive=True)


def pick_photos(sid: str, ent: dict, spot: dict | None = None) -> list[dict]:
    names: list[str] = []
    if ent.get("image"):
        names.append(ent["image"])
    if ent.get("category"):
        names += [n for n in category_files(ent["category"]) if n not in names]
    near_only = False
    q = ""
    if not names and spot:
        # Wikidata に画像がない：名前で Commons を探し、撮影位置が近いものだけ使う
        q = spot.get("wd_name") or spot["name"].split("（")[0].split("・")[-1]
        names = search_files(q)
        near_only = True
    out = []
    for n in names:
        if len(out) >= MAX_PHOTOS:
            break
        low = n.lower()
        if not low.endswith((".jpg", ".jpeg")) or any(w in low for w in SKIP_WORDS):
            continue
        info = file_info(n)
        if not info or info.get("width", 0) < 900 or info.get("width", 0) < info.get("height", 0) * 0.6:
            continue
        meta = info.get("extmetadata", {})
        if near_only:
            try:
                la = float(strip_html(meta.get("GPSLatitude", {}).get("value")))
                lo = float(strip_html(meta.get("GPSLongitude", {}).get("value")))
            except (TypeError, ValueError):
                la = lo = None
            if la is None:
                # 撮影位置がない写真は、ファイル名にスポット名がそのまま入っているものだけ
                if not q or q not in n:
                    continue
            elif km(spot["lat"], spot["lng"], la, lo) > 8:
                continue
        lic = classify_license(strip_html(meta.get("LicenseShortName", {}).get("value")))
        if lic["decision"] != AUTO or strip_html(meta.get("Restrictions", {}).get("value")):
            continue
        # 現地の写真だけを使う（浮世絵・古写真・絵はがきを除く）
        dt = strip_html(meta.get("DateTimeOriginal", {}).get("value"))
        yr = next((int(dt[i:i + 4]) for i in range(len(dt) - 3) if dt[i:i + 4].isdigit()), None) if dt else None
        if (yr is not None and yr < 1990) or (yr is None and lic["family"] == "pd"):
            continue
        rel = f"images/{sid}/{len(out) + 1}.jpg"
        try:
            save_jpeg(info.get("thumburl") or info["url"], ROOT / rel)
        except Exception as e:  # noqa: BLE001
            print(f"  保存失敗 {n}: {e}", file=sys.stderr)
            continue
        out.append({"src": rel, "file": n,
                    "author": strip_html(meta.get("Artist", {}).get("value"))[:80] or "不明",
                    "license": strip_html(meta.get("LicenseShortName", {}).get("value")),
                    "licenseUrl": strip_html(meta.get("LicenseUrl", {}).get("value")),
                    "page": info.get("descriptionurl")})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="")
    a = ap.parse_args()
    only = {x.strip() for x in a.ids.split(",") if x.strip()}
    spots = json.loads(SPOTS.read_text(encoding="utf-8"))
    geo = json.loads(GEO.read_text(encoding="utf-8")) if GEO.exists() else {}
    photos = json.loads(PHOTOS.read_text(encoding="utf-8")) if PHOTOS.exists() else {}

    def save():
        GEO.write_text(json.dumps(geo, ensure_ascii=False, indent=1), encoding="utf-8")
        PHOTOS.write_text(json.dumps(photos, ensure_ascii=False, indent=1), encoding="utf-8")

    for s in spots:
        sid = s["id"]
        if only and sid not in only:
            continue
        if not only and sid in geo:
            continue
        print(f"- {s['name']}")
        try:
            ent = find_entity(s)
        except Exception as e:  # noqa: BLE001
            print(f"  検索失敗: {e}", file=sys.stderr)
            continue
        if not ent:
            geo[sid] = {"qid": None}
            print("  Wikidata で見つからず")
            try:
                photos[sid] = pick_photos(sid, {}, s) or photos.get(sid, [])
                print(f"  Commons検索で写真{len(photos[sid])}枚")
            except Exception as e:  # noqa: BLE001
                print(f"  Commons検索失敗: {e}", file=sys.stderr)
            save()
            continue
        try:
            ph = pick_photos(sid, ent, {**s, "lat": ent["lat"], "lng": ent["lng"]})
            if not ph:
                # Wikidata の画像・カテゴリから取れなかったときは Commons 検索も試す
                ph = pick_photos(sid, {}, {**s, "lat": ent["lat"], "lng": ent["lng"]})
        except Exception as e:  # noqa: BLE001
            print(f"  写真の取得失敗: {e}", file=sys.stderr)
            ph = []
        geo[sid] = {k: v for k, v in ent.items() if k not in ("image", "category")}
        photos[sid] = ph
        print(f"  {ent['qid']}（{ent['distance_km']}km） 写真{len(ph)}枚")
        save()
    save()


if __name__ == "__main__":
    main()
