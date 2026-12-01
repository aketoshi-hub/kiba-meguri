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
    "michinoeki": ["道の駅摩周温泉", "道の駅むなかた", "道の駅富士吉田", "道の駅川場田園プラザ", "道の駅萩しーまーと", "道の駅十津川郷", "道の駅もてぎ", "道の駅うつのみや ろまんちっく村"],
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
            time.sleep(70 * (i + 1))
    raise RuntimeError("failed")


def classes(names: list[str]) -> list[str]:
    """よく知られた項目のラベル（完全一致）から、その分類（P31）を多数決で決める。"""
    vals = " ".join(f'"{n}"@ja' for n in names)
    q = f"SELECT ?c (COUNT(?x) AS ?n) WHERE {{ VALUES ?l {{ {vals} }} ?x rdfs:label ?l; wdt:P31 ?c. }} GROUP BY ?c ORDER BY DESC(?n)"
    d = get(SPARQL, {"query": q, "format": "json"})
    rows = [(b["c"]["value"].rsplit("/", 1)[-1], int(b["n"]["value"])) for b in d["results"]["bindings"]]
    print("  classes", rows[:5])
    return [c for c, n in rows[:3] if n >= 2]


# 前回の実行で多数決により決まった分類（問い合わせ回数を減らすため固定）
FIXED = {"michinoeki": ["Q1187691"], "onsen": ["Q655311", "Q11408869", "Q11428612"]}


def collect(kind: str) -> list[dict]:
    cls = FIXED.get(kind) or classes(SAMPLES[kind])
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
        if (ROOT / "data" / f"{kind}.json").exists() and "--force" not in sys.argv:
            continue
        time.sleep(65)
        try:
            rows = collect(kind)
        except RuntimeError:
            print(f"  {kind}: 取得できず、次回に回す", file=sys.stderr)
            continue
        if rows:
            (ROOT / "data" / f"{kind}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
