"""data/food/*.json（るるぶの周辺グルメから拾った店）を spots.json の food に入れる。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "data" / "spots.json"
S = json.loads(p.read_text(encoding="utf-8"))
by = {s["id"]: s for s in S}
n = 0
for f in sorted((ROOT / "data" / "food").glob("*.json")):
    for sid, v in json.loads(f.read_text(encoding="utf-8")).items():
        s = by.get(sid)
        if not s or not v.get("food") or s["food"]:
            continue
        items = []
        for x in v["food"][:3]:
            note = "、".join(t for t in (x.get("genre"), x.get("area"), x.get("dist"), x.get("hours")) if t)
            items.append({"name": x["name"], "note": (note + "（るるぶの周辺グルメより）") if note else "るるぶの周辺グルメより", "url": x.get("url", "")})
        s["food"] = items
        n += 1
p.write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
print("food added", n)
