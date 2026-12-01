"""data/ki_reason/*.json の「なぜ気場なのか」を spots.json に入れる。"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sp = ROOT / "data" / "spots.json"
spots = json.loads(sp.read_text(encoding="utf-8"))
m = {}
for f in sorted((ROOT / "data" / "ki_reason").glob("*.json")):
    m.update(json.loads(f.read_text(encoding="utf-8")))
for s in spots:
    if s["id"] in m:
        s["ki_reason"] = m[s["id"]]
sp.write_text(json.dumps(spots, ensure_ascii=False, indent=1), encoding="utf-8")
print("missing", [s["id"] for s in spots if not s.get("ki_reason")])
