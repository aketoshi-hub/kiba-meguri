"""data/add/*.py の新しいスポットを spots.json に加える（同じidは上書きしない）。"""
import json, runpy
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
REG = ["北海道", "東北", "関東", "中部", "近畿", "中国", "四国", "九州・沖縄"]
DEF = dict(kami=[], goshuin="確認中", hours="確認中", fee="確認中", tel="", tel_label="", official="", parking="確認中", car="",
           stay=[], food=[], local="", sources=[], checked="", visited=None, impression=None, photos=[], health_note=None)
sp = ROOT / "data" / "spots.json"
spots = json.loads(sp.read_text(encoding="utf-8"))
ids = {s["id"] for s in spots}
n = 0
for f in sorted((ROOT / "data" / "add").glob("*.py")):
    for s in runpy.run_path(str(f))["S"]:
        if s["id"] in ids:
            continue
        spots.append({**DEF, **s}); ids.add(s["id"]); n += 1
spots.sort(key=lambda s: (REG.index(s["region"]), -s["lat"]))
sp.write_text(json.dumps(spots, ensure_ascii=False, indent=1), encoding="utf-8")
print("added", n, "total", len(spots))
