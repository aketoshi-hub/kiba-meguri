"""全国の道の駅と温泉地の位置を Wikidata から集め、data/michinoeki.json / data/onsen.json に保存する。

GitHub Actions で動かす（作業環境からは Wikidata に届かないため）。
分類（P31）は、よく知られた道の駅・温泉地の項目から多数決で決める。
"""
from __future__ import annotations

import collections
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "kiba-meguri-nearby-bot/0.1 (roadside station and onsen lookup for a travel guide)"
WD = "https://www.wikidata.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"

SAMPLES = {
    "michinoeki": ["道の駅摩周温泉", "道の駅むなかた", "道の駅 富士吉田", "道の駅 川場田園プラザ", "道の駅 萩しーまーと", "道の駅 十津川郷"],
    "onsen": ["登別温泉", "草津温泉", "別府温泉", "道後温泉", "有馬温泉", "下呂温泉", "乳頭温泉郷"],
}


def get(url: str, params: dict) -> dict:
    q = urllib.parse.urlencode(params)
    req = urllib.request.Request(f"{url}?{q}", headers={"User-Agent": UA, "Accept": "application/json"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            print("  retry", e, file=sys.stderr)
            time.sleep(5 * (i + 1))
    raise RuntimeError("failed")


def classes(names: list[str]) -> list[str]:
    cnt: collections.Counter = collections.Counter()
    for n in names:
        res = get(WD, {"action": "wbsearchentities", "search": n, "language": "ja", "limit": 3, "type": "item", "format": "json"})
        ids = [x["id"] for x in res.get("search", [])][:1]
        if not ids:
            continue
        ent = get(WD, {"action": "wbgetentities", "ids": ids[0], "props": "claims", "format": "json"})["entities"][ids[0]]
        for c in ent.get("claims", {}).get("P31", []):
            v = c["mainsnak"].get("datavalue", {}).get("value", {}).get("id")
            if v:
                cnt[v] += 1
        time.sleep(1)
    print("  classes", cnt.most_common(5))
    return [q for q, n in cnt.most_common(3) if n >= 2]


def collect(kind: str) -> list[dict]:
    cls = classes(SAMPLES[kind])
    if not cls:
        return []
    values = " ".join(f"wd:{c}" for c in cls)
    q = f"""SELECT ?item ?label ?coord WHERE {{
      VALUES ?cls {{ {values} }}
      ?item wdt:P31 ?cls; wdt:P625 ?coord; wdt:P17 wd:Q17.
      ?item rdfs:label ?label FILTER(lang(?label)="ja")
    }}"""
    d = get(SPARQL, {"query": q, "format": "json"})
    out, seen = [], set()
    for b in d["results"]["bindings"]:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        if qid in seen:
            continue
        seen.add(qid)
        pt = b["coord"]["value"]  # Point(lng lat)
        try:
            lng, lat = map(float, pt[pt.index("(") + 1:pt.index(")")].split())
        except ValueError:
            continue
        out.append({"qid": qid, "name": b["label"]["value"], "lat": round(lat, 5), "lng": round(lng, 5)})
    print(f"  {kind}: {len(out)}")
    return out


def main() -> None:
    for kind in ("michinoeki", "onsen"):
        rows = collect(kind)
        if rows:
            (ROOT / "data" / f"{kind}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
