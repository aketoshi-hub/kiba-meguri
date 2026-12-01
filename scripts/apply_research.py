"""data/research/*.json の調べた結果を spots.json に反映する。"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sp = ROOT / "data" / "spots.json"
spots = json.loads(sp.read_text(encoding="utf-8"))
by = {s["id"]: s for s in spots}
TITLES = {"rurubu.jp": "るるぶ&more.", "www.visit-hokkaido.jp": "HOKKAIDO LOVE!（北海道観光公式）", "www.walkerplus.com": "ウォーカープラス",
          "tabi-mag.jp": "たびマガ", "www.jalan.net": "じゃらんnet", "hotokami.jp": "ホトカミ"}
for f in sorted((ROOT / "data" / "research").glob("*.json")):
    date = json.loads(f.read_text(encoding="utf-8"))
    for sid, r in date.items():
        s = by[sid]
        for k in ("hours", "fee", "tel", "tel_label", "parking", "goshuin", "large", "large_note", "parking_short"):
            if r.get(k):
                s[k] = r[k]
        urls = {x["url"] for x in s["sources"]}
        for u in r.get("sources", []):
            if u not in urls:
                s["sources"].append({"title": r.get("source_titles", {}).get(u) or TITLES.get(u.split("/")[2], u.split("/")[2]), "url": u})
        if r.get("hours") and r.get("parking") and not s.get("checked"):
            s["checked"] = r.get("checked", "2026-12-01")
sp.write_text(json.dumps(spots, ensure_ascii=False, indent=1), encoding="utf-8")
print("applied")
