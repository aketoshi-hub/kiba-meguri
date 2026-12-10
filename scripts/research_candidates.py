"""候補地の下調べ（GitHub Actions で動かす）。
data/candidates/<name>.txt（1行「名前|都道府県」）を読み、日本語版Wikipedia から
記事名・座標・Wikidata ID・本文（冒頭6000字）・画像の有無を data/candidates/out/<name>.json に書く。
本文は紹介文を書くための材料で、そのまま載せない。"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
API = "https://ja.wikipedia.org/w/api.php"
UA = {"User-Agent": "kiba-meguri-research/1.0 (static site build)"}

def get(params):
    params = {**params, "format": "json", "formatversion": "2"}
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers=UA)
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as ex:
            print("retry", ex, file=sys.stderr); time.sleep(3 * (i + 1))
    return {}

def page(title):
    d = get({"action": "query", "titles": title, "redirects": 1, "prop": "coordinates|pageprops|extracts|pageimages|categories",
             "explaintext": 1, "exlimit": 1, "cllimit": 50, "piprop": "name"})
    ps = (d.get("query") or {}).get("pages") or []
    return ps[0] if ps and not ps[0].get("missing") else None

def research(name, pref):
    p = page(name)
    if not p:
        q = f"{name.split(' (')[0]} {pref}".strip()
        s = get({"action": "query", "list": "search", "srsearch": q, "srlimit": 3})
        for h in (s.get("query") or {}).get("search", []):
            p = page(h["title"])
            if p:
                break
    if not p:
        return {"name": name, "pref": pref, "found": False}
    co = (p.get("coordinates") or [{}])[0]
    text = p.get("extract") or ""
    return {"name": name, "pref": pref, "found": True, "title": p["title"], "qid": (p.get("pageprops") or {}).get("wikibase_item"),
            "lat": co.get("lat"), "lng": co.get("lon"), "image": p.get("pageimage"),
            "categories": [c["title"].replace("Category:", "") for c in p.get("categories", [])],
            "pref_in_text": bool(pref) and pref in text, "text": text[:6000]}

def main():
    out = ROOT / "data" / "candidates" / "out"; out.mkdir(parents=True, exist_ok=True)
    for f in sorted((ROOT / "data" / "candidates").glob("*.txt")):
        dst = out / (f.stem + ".json")
        if dst.exists():
            continue
        rows = []
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            name, _, pref = line.partition("|")
            rows.append(research(name.strip(), pref.strip())); time.sleep(1)
        dst.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f.stem, len(rows), "found", sum(r["found"] for r in rows))

if __name__ == "__main__":
    main()
