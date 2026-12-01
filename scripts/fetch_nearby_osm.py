"""全国の道の駅と温泉（日帰り入浴できる浴場）の位置を OpenStreetMap（Overpass API）から集める。

Wikidata の問い合わせ窓口が混雑しているときの代わり。GitHub Actions で動かす。
出力：data/michinoeki.json / data/onsen.json（[{name, lat, lng}]）
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "kiba-meguri-nearby-bot/0.1 (roadside station and onsen lookup for a travel guide)"
ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]

QUERIES = {
    "michinoeki": """[out:json][timeout:300];area["ISO3166-1"="JP"][admin_level=2]->.jp;
(nwr["name"~"^道の駅"](area.jp););out center tags;""",
    "onsen": """[out:json][timeout:300];area["ISO3166-1"="JP"][admin_level=2]->.jp;
(nwr["amenity"="public_bath"]["bath:type"~"onsen"](area.jp);nwr["amenity"="public_bath"]["name"~"温泉"](area.jp););out center tags;""",
}


def run(q: str) -> dict:
    data = urllib.parse.urlencode({"data": q}).encode()
    for i in range(6):
        url = ENDPOINTS[i % len(ENDPOINTS)]
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=400) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            print("  retry", url, e, file=sys.stderr)
            time.sleep(60)
    raise RuntimeError("failed")


def main() -> None:
    for kind, q in QUERIES.items():
        d = run(q)
        out, seen = [], set()
        for el in d.get("elements", []):
            t = el.get("tags", {})
            name = t.get("name")
            lat = el.get("lat") or el.get("center", {}).get("lat")
            lng = el.get("lon") or el.get("center", {}).get("lon")
            if not name or lat is None:
                continue
            if kind == "michinoeki":
                # 施設内の店や駐車場など、道の駅の名前を含む別物を除く
                if t.get("amenity") in ("toilets", "parking", "restaurant", "cafe", "fast_food", "vending_machine") or t.get("shop"):
                    continue
            key = (name, round(lat, 2), round(lng, 2))
            if key in seen:
                continue
            seen.add(key)
            out.append({"name": name, "lat": round(lat, 5), "lng": round(lng, 5)})
        print(f"  {kind}: {len(out)}")
        if out:
            (ROOT / "data" / f"{kind}.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
        time.sleep(30)


if __name__ == "__main__":
    main()
