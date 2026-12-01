"""data/spots.json から静的サイトを public/ に作る。

使い方:  python3 scripts/build.py
"""
from __future__ import annotations

import html
import json
import shutil
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public"
SITE_URL = "https://kiba-meguri.pages.dev"
SITE_NAME = "気場めぐり"
TAGLINE = "仙道気功家が選ぶ、全国の気場"
MIENAI_URL = "https://mienai-health.pages.dev"

REGIONS = ["北海道", "東北", "関東", "中部", "近畿", "中国", "四国", "九州・沖縄"]
REGION_COLOR = {
    "北海道": ("#3f5d6b", "#9fb8bf"), "東北": ("#2f4a3a", "#8fae8a"),
    "関東": ("#4a3f2f", "#c4a874"), "中部": ("#24403a", "#7fa898"),
    "近畿": ("#3b3150", "#a596c0"), "中国": ("#503a2e", "#c99a7a"),
    "四国": ("#2e4450", "#86a9bd"), "九州・沖縄": ("#5a2f2a", "#d39a7c"),
}

e = html.escape


def gmap_search(s: dict) -> str:
    q = f"{s['name']} {s['address']}"
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def gmap_dir(s: dict) -> str:
    q = f"{s['name']} {s['address']}"
    return "https://www.google.com/maps/dir/?api=1&destination=" + urllib.parse.quote(q)


def tel_href(t: str) -> str:
    return "tel:" + t.replace("-", "")


CSS = """
:root{--paper:#f6f2ea;--paper2:#ece5d8;--ink:#23201b;--ink2:#5d564b;--line:#d8cfbf;
--accent:#a8432f;--indigo:#2c3e57;--gold:#9a7b3c;--card:#fffdf8}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Sans JP",system-ui,sans-serif;
line-height:1.85;font-size:16px}
a{color:var(--indigo)}
.serif{font-family:"Noto Serif JP",serif}
header.site{position:sticky;top:0;z-index:20;background:rgba(246,242,234,.94);backdrop-filter:blur(6px);
border-bottom:1px solid var(--line)}
header.site .in{max-width:1080px;margin:0 auto;padding:10px 16px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.logo{font-family:"Noto Serif JP",serif;font-weight:700;font-size:20px;color:var(--ink);text-decoration:none;letter-spacing:.08em}
.logo small{display:block;font-size:10px;font-weight:400;color:var(--ink2);letter-spacing:.1em}
nav.main{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}
nav.main a{color:var(--ink);text-decoration:none;font-size:14px;padding:6px 10px;border-radius:999px}
nav.main a:hover,nav.main a.on{background:var(--paper2)}
main{max-width:1080px;margin:0 auto;padding:0 16px 64px}
.hero{padding:56px 0 32px;text-align:left}
.hero h1{font-family:"Noto Serif JP",serif;font-size:clamp(28px,6vw,46px);line-height:1.35;margin:0 0 16px;letter-spacing:.04em}
.hero[style] p{color:#f3ede2}
.hero p{color:var(--ink2);max-width:640px;margin:0}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.chip{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:5px 12px;
font-size:13px;cursor:pointer;font-family:inherit}
.chip.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.filters{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:8px 0 24px}
.filters .lab{font-size:12px;color:var(--ink2);margin-top:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink);
display:flex;flex-direction:column;transition:transform .15s}
.card:hover{transform:translateY(-2px)}
.ph{position:relative;aspect-ratio:16/10;display:flex;align-items:flex-end;padding:14px;color:#fff}
.ph .nm{font-family:"Noto Serif JP",serif;font-size:22px;font-weight:700;text-shadow:0 1px 8px rgba(0,0,0,.35);line-height:1.4}
.ph .pf{position:absolute;top:12px;left:14px;font-size:12px;letter-spacing:.1em;opacity:.9}
.badge{position:absolute;top:10px;right:10px;font-size:11px;padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.88);color:var(--ink)}
.badge.v{background:var(--accent);color:#fff}
.card .bd{padding:14px 16px 16px;font-size:14px;color:var(--ink2);flex:1}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.tag{font-size:11px;border:1px solid var(--line);border-radius:4px;padding:1px 7px;color:var(--ink2)}
.tag.ki{border-color:var(--gold);color:var(--gold)}
.spot-hero{margin:0 -16px;padding:72px 16px 28px;color:#fff;position:relative}
.spot-hero .in{max-width:1080px;margin:0 auto}
.spot-hero h1{font-family:"Noto Serif JP",serif;font-size:clamp(28px,6vw,44px);margin:6px 0 4px;line-height:1.3}
.spot-hero .yomi{font-size:13px;opacity:.85}
.spot-hero .lead{font-family:"Noto Serif JP",serif;font-size:clamp(16px,3.6vw,19px);max-width:680px;margin-top:18px;line-height:1.9}
.status{display:inline-block;font-size:12px;padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.9);color:var(--ink)}
.status.v{background:var(--accent);color:#fff}
.actions{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:22px 0 8px}
.btn{display:flex;align-items:center;justify-content:center;gap:8px;padding:13px 12px;border-radius:12px;text-decoration:none;
font-weight:700;font-size:15px;border:1px solid var(--ink);color:var(--ink);background:var(--card)}
.btn.pri{background:var(--ink);color:var(--paper)}
.cols{display:grid;grid-template-columns:1fr;gap:28px;margin-top:28px}
@media(min-width:900px){.cols{grid-template-columns:1.6fr 1fr}}
section.blk{margin:0 0 30px}
section.blk h2{font-family:"Noto Serif JP",serif;font-size:20px;margin:0 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
section.blk p{margin:0 0 12px}
.ki-box{background:linear-gradient(135deg,#efe6d3,#f8f3e8);border:1px solid #e0d2b4;border-radius:14px;padding:18px 18px 8px}
.ki-box h2{border:0!important;color:var(--gold)}
.side{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;font-size:14px;align-self:start}
.side dl{margin:0}
.side dt{font-size:12px;color:var(--ink2);margin-top:12px}
.side dd{margin:2px 0 0}
.note{font-size:13px;color:var(--ink2)}
ul.plain{padding-left:18px;margin:0}
.sources{font-size:13px;color:var(--ink2)}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.gallery figure{margin:0}
.gallery img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;display:block}
.gallery figcaption{font-size:10px;color:var(--ink2);line-height:1.4;margin-top:3px;word-break:break-all}
.gmap{width:100%;aspect-ratio:4/3;border:0;border-radius:12px}
.credit{font-size:10px;opacity:.8;margin-top:10px}
.mienai{display:block;margin-top:30px;padding:16px;border-radius:14px;background:var(--indigo);color:#fff;text-decoration:none}
.mienai small{opacity:.8}
footer{border-top:1px solid var(--line);padding:24px 16px;text-align:center;font-size:12px;color:var(--ink2)}
#map{height:70vh;min-height:420px;border-radius:14px;border:1px solid var(--line)}
.form{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}
.form label{display:block;font-size:13px;color:var(--ink2);margin:12px 0 4px}
.form input,.form select{width:100%;padding:11px 12px;font-size:16px;border:1px solid var(--line);border-radius:10px;background:#fff;font-family:inherit}
.form button{margin-top:16px;width:100%}
.res{margin-top:22px}
.ban{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;max-width:300px;margin:12px 0}
.ban div{aspect-ratio:1;border:1px solid var(--line);border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;background:#fff}
.ban div b{font-size:15px}
.ban .good{background:#f3e6c8;border-color:var(--gold)}
.ban .bad{background:#eee;color:#999}
.ban .c{background:var(--paper2)}
.pill{display:inline-block;font-size:12px;padding:2px 8px;border-radius:999px;background:var(--paper2);margin:2px}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Noto+Serif+JP:wght@500;700&display=swap" rel="stylesheet">')


def page(title: str, body: str, *, path: str, desc: str, nav: str = "", extra_head: str = "", depth: int = 0) -> str:
    base = "../" * depth
    full_title = f"{title}｜{SITE_NAME}" if title != SITE_NAME else f"{SITE_NAME}｜{TAGLINE}"
    items = [("", "気場をさがす", "top"), ("map/", "地図", "map"), ("uranai/", "今行くならここ", "uranai"), ("about/", "選び方", "about")]
    navh = "".join(f'<a href="{base}{u}" class="{"on" if k == nav else ""}">{t}</a>' for u, t, k in items)
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE_URL}/{path}">
<meta property="og:title" content="{e(full_title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE_URL}/{path}">
<meta name="robots" content="noindex">
{FONTS}<style>{CSS}</style>{extra_head}</head><body>
<header class="site"><div class="in"><a class="logo" href="{base}">{SITE_NAME}<small>{TAGLINE}</small></a><nav class="main">{navh}</nav></div></header>
<main>{body}</main>
<footer>{SITE_NAME}　選定・監修 宗像朱利（仙道気功家・HULALI）<br>
掲載情報は確認日時点のものです。参拝時間や御朱印の受付は変わることがあるので、出かける前に電話か公式で確かめてください。<br>
<a href="{MIENAI_URL}">姉妹サイト ミエナイ健康アーカイブ</a></footer>
</body></html>"""


def ph_style(s: dict) -> str:
    a, b = REGION_COLOR.get(s["region"], ("#333", "#999"))
    if s.get("photos"):
        p = s["photos"][0]
        return f"background:linear-gradient(180deg,rgba(0,0,0,.08) 30%,rgba(0,0,0,.6)),url('/{p['src']}') center/cover"
    return f"background:radial-gradient(120% 90% at 85% 10%,{b} 0%,transparent 55%),linear-gradient(160deg,{a},#1d1a16)"


def status_label(s: dict) -> tuple[str, str]:
    if s.get("visited"):
        return ("朱利が訪れた", "v")
    return ("調べて紹介", "")


def card(s: dict, base: str) -> str:
    lab, cls = status_label(s)
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in s["origin_tags"])
    tags += "".join(f'<span class="tag ki">{e(t)}</span>' for t in s["ki_tags"])
    data = {
        "region": s["region"], "origin": s["origin_tags"], "kigan": s["kigan"], "ki": s["ki_tags"],
    }
    return f"""<a class="card" href="{base}spots/{s['id']}/" data-f='{e(json.dumps(data, ensure_ascii=False))}'>
<div class="ph" style="{ph_style(s)}"><span class="pf">{e(s['pref'])}・{e(s['city'])}</span><span class="badge {cls}">{lab}</span>
<span class="nm">{e(s['name'])}</span></div>
<div class="bd">{e(s['lead'])}<div class="tags">{tags}</div></div></a>"""


def build_index(spots: list[dict]) -> str:
    regions = [r for r in REGIONS if any(s["region"] == r for s in spots)]
    origins = sorted({t for s in spots for t in s["origin_tags"]}, key=lambda t: ["龍", "水", "山", "巨石", "御神木", "海", "神話", "古代祭祀"].index(t) if t in ["龍", "水", "山", "巨石", "御神木", "海", "神話", "古代祭祀"] else 99)
    kigans = sorted({t for s in spots for t in s["kigan"]})
    kis = ["澄む", "満ちる", "鎮まる", "立ち上がる", "流れる"]
    kis = [k for k in kis if any(k in s["ki_tags"] for s in spots)]

    def row(label, key, vals):
        c = "".join(f'<button class="chip" data-k="{key}" data-v="{e(v)}">{e(v)}</button>' for v in vals)
        return f'<div class="lab">{label}</div><div class="chips">{c}</div>'

    cards = "".join(card(s, "") for s in spots)
    hero_ph = next((s["photos"][0]["src"] for sid in ("togakushi", "nachi", "kumano-hongu") for s in spots if s["id"] == sid and s.get("photos")), None)
    hero_bg = f"background:linear-gradient(180deg,rgba(20,16,10,.35),rgba(20,16,10,.78)),url('/{hero_ph}') center/cover;color:#fff;margin:0 -16px;padding:90px 16px 40px" if hero_ph else ""
    body = f"""<div class="hero" style="{hero_bg}"><h1>立って、確かめに行く場所。</h1>
<p>仙道気功家・宗像朱利の目で選んだ、全国の気場（イヤシロチ）。龍と水、山と岩。由来がはっきりしていて、静かに立てる場所だけを集めた。御朱印、参拝時間、電話、Googleマップ、車で行く人のための情報まで、出かけるのに必要なことを一枚に。いま全国{len(spots)}か所。</p></div>
<details class="filters"><summary style="cursor:pointer;font-weight:700">地方・由来・祈願・気の質で絞り込む</summary>{row("地方", "region", regions)}{row("由来", "origin", origins)}{row("祈願（伝わるご利益）", "kigan", kigans)}{row("気の質（朱利の見立て）", "ki", kis)}</details>
<div class="grid" id="grid">{cards}</div>
<p class="note" id="none" style="display:none">この組み合わせに合う場所はまだない。条件を一つ外してみてほしい。</p>
<script>
const sel={{}};
document.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{{
 const k=b.dataset.k,v=b.dataset.v;
 if(sel[k]===v){{delete sel[k];b.classList.remove('on')}}else{{document.querySelectorAll('.chip[data-k="'+k+'"]').forEach(x=>x.classList.remove('on'));sel[k]=v;b.classList.add('on')}}
 let n=0;document.querySelectorAll('#grid .card').forEach(c=>{{const f=JSON.parse(c.dataset.f);
  const ok=Object.entries(sel).every(([k,v])=>Array.isArray(f[k])?f[k].includes(v):f[k]===v);
  c.style.display=ok?'':'none';if(ok)n++}});
 document.getElementById('none').style.display=n?'none':'';
}}));
</script>"""
    return page(SITE_NAME, body, path="", desc=f"{TAGLINE}。龍・水・山・岩の由来がはっきりした全国の気場を、御朱印・参拝時間・アクセス・車中泊情報つきで紹介。", nav="top")


def build_spot(s: dict) -> str:
    lab, cls = status_label(s)
    story = "".join(f"<p>{e(p)}</p>" for p in s["story"])
    imp = ""
    if s.get("impression"):
        imp = f'<section class="blk"><h2>朱利がここで感じたこと（{e(s["visited"])}）</h2>' + "".join(f"<p>{e(p)}</p>" for p in s["impression"]) + "</section>"
    health = f'<p class="note">{e(s["health_note"])}</p>' if s.get("health_note") else ""
    stay = "".join(f"<li><b>{e(x['name'])}</b>　<span class='note'>{e(x['note'])}</span></li>" for x in s["stay"]) or "<li class='note'>確認中</li>"
    food = "".join(f"<li><b>{e(x['name'])}</b>　<span class='note'>{e(x['note'])}</span></li>" for x in s["food"]) or "<li class='note'>確認中</li>"
    src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener" target="_blank">{e(x["title"])}</a></li>' for x in s["sources"])
    kami = "、".join(s["kami"])
    tags = "".join(f'<span class="pill">{e(t)}</span>' for t in s["origin_tags"])
    kis = "".join(f'<span class="pill" style="background:#f3e6c8">{e(t)}</span>' for t in s["ki_tags"])
    kigan = "".join(f'<span class="pill">{e(t)}</span>' for t in s["kigan"])
    if s.get("tel"):
        telbtn = f'<a class="btn" href="{tel_href(s["tel"])}">電話する</a>'
        telnote = f'<p class="note">電話先：{e(s["tel_label"])}（{e(s["tel"])}）</p>'
    else:
        telbtn = ""
        telnote = '<p class="note">電話番号は確認中。公式サイトかGoogleマップの情報で確かめてほしい。</p>'
    if s.get("checked"):
        checked = f"<p>情報を確かめた日：{e(s['checked'])}。参拝時間や御朱印の受付は変わることがあるので、出かける前に電話か公式で確かめてほしい。</p>"
    else:
        checked = "<p>由来は一般に伝わる話をもとにまとめた。参拝時間・御朱印・駐車場などはまだ確かめていない（順に確認して更新する）。出かける前に公式で確かめてほしい。</p>"
    ph = s.get("photos") or []
    gallery = ""
    if ph:
        figs = "".join(f'<figure><a href="{e(x["page"] or "")}" target="_blank" rel="noopener"><img src="/{e(x["src"])}" alt="{e(s["name"])}" loading="lazy"></a><figcaption>{e(x["author"])}／{e(x["license"])}</figcaption></figure>' for x in ph)
        gallery = f'<section class="blk"><h2>現地の写真</h2><div class="gallery">{figs}</div><p class="note">写真はWikimedia Commonsの自由利用できるものから。各写真を押すと撮影者とライセンスの原本が開く。</p></section>'
    wiki = f'<li><a href="https://ja.wikipedia.org/wiki/{urllib.parse.quote(s["jawiki"])}" target="_blank" rel="noopener">Wikipedia {e(s["jawiki"])}</a></li>' if s.get("jawiki") else ""
    official = f'<a class="btn" href="{e(s["official"])}" target="_blank" rel="noopener">公式サイト</a>' if s.get("official") else ""
    body = f"""<div class="spot-hero" style="{ph_style(s)}"><div class="in">
<span class="status {cls}">{lab}</span>
<div class="yomi" style="margin-top:14px">{e(s['pref'])}・{e(s['city'])}　{e(s['yomi'])}</div>
<h1>{e(s['name'])}</h1>
<div class="lead">{e(s['lead'])}</div></div></div>
<div class="actions">
<a class="btn pri" href="{gmap_dir(s)}" target="_blank" rel="noopener">ここへ行く（ナビ）</a>
{telbtn}
<a class="btn" href="{gmap_search(s)}" target="_blank" rel="noopener">Googleマップで見る</a>
{official}</div>
{telnote}
<div class="cols"><div>
<section class="blk ki-box"><h2>気功家の目で見るところ</h2><p>{e(s['why'])}</p>
<p><b>向いている人</b>　{e(s['suits'])}</p><p><b>過ごし方</b>　{e(s['howto'])}</p>{health}</section>
{imp}
{gallery}
<section class="blk"><h2>由来と神々</h2>{story}<p class="note">祀られている神：{e(kami)}</p></section>
<section class="blk"><h2>地図（Googleマップ）</h2><iframe class="gmap" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={s['lat']},{s['lng']}&z=15&output=embed" title="{e(s['name'])}の地図"></iframe>
<p class="note"><a href="{gmap_search(s)}" target="_blank" rel="noopener">Googleマップのアプリで開く</a></p></section>
<section class="blk"><h2>車で行く人へ</h2>{f"<p>{e(s['car'])}</p>" if s['car'] else ""}<p><b>駐車場</b>　{e(s['parking'])}</p>
<p><b>近くで泊まる・停める</b></p><ul class="plain">{stay}</ul></section>
<section class="blk"><h2>近くで食べる・買う</h2><ul class="plain">{food}</ul>{f'<p style="margin-top:10px"><b>あわせて</b>　{e(s["local"])}</p>' if s['local'] else ""}</section>
<section class="blk sources"><h2>出典と確認日</h2><ul class="plain">{src}{wiki}</ul>{checked}</section>
</div>
<aside class="side"><dl>
<dt>御朱印</dt><dd>{e(s['goshuin'])}</dd>
<dt>参拝・授与の時間</dt><dd>{e(s['hours'])}</dd>
<dt>料金</dt><dd>{e(s['fee'])}</dd>
<dt>よい時期</dt><dd>{e(s['best'])}</dd>
<dt>住所</dt><dd>{e(s['address'])}</dd>
<dt>由来</dt><dd>{tags}</dd>
<dt>伝わるご利益</dt><dd>{kigan}</dd>
<dt>気の質（朱利の見立て）</dt><dd>{kis}</dd>
</dl>
<a class="mienai" href="{MIENAI_URL}"><small>姉妹サイト</small><br>ミエナイ健康アーカイブで、気と体の話を読む</a>
</aside></div>"""
    return page(s["name"], body, path=f"spots/{s['id']}/", desc=f"{s['name']}（{s['pref']}）。{s['lead']}", depth=2)


def build_map(spots: list[dict]) -> str:
    pts = [{"id": s["id"], "name": s["name"], "pref": s["pref"], "lat": s["lat"], "lng": s["lng"],
            "img": (s.get("photos") or [{}])[0].get("src"), "g": gmap_search(s), "nav": gmap_dir(s)} for s in spots]
    head = ('<link rel="stylesheet" href="../static/leaflet/leaflet.css">'
            '<script src="../static/leaflet/leaflet.js"></script>')
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>地図でさがす</h1><p>ピンを押すと、その場所のページへ進める。「現在地から近い順」で、今いる場所の近くも探せる。</p></div>
<div id="map"></div>
<p><button class="btn" id="near" style="width:100%;margin-top:12px;cursor:pointer">現在地から近い順に並べる</button></p>
<ol id="list" class="plain"></ol>
<div class="side" style="margin:14px 0"><b>Googleマップに全部入れる</b><br>
<a href="/kiba-meguri.kml" download>気場めぐりの全スポット（KMLファイル）</a>をダウンロードして、<a href="https://www.google.com/maps/d/" target="_blank" rel="noopener">Googleマイマップ</a>で「新しい地図を作成」→「インポート」で読み込むと、Googleマップのアプリの「保存済み」→「マップ」からいつでも見られる。</div>
<p class="note">地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">地理院タイル</a>（国土地理院）</p>
<script>
const P={json.dumps(pts, ensure_ascii=False)};
const m=L.map('map').setView([36.2,137.8],5);
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル</a>'}}).addTo(m);
P.forEach(p=>L.marker([p.lat,p.lng]).addTo(m).bindPopup((p.img?'<img src="/'+p.img+'" style="width:200px;height:120px;object-fit:cover;border-radius:6px"><br>':'')+'<b>'+p.name+'</b><br>'+p.pref+'<br><a href="../spots/'+p.id+'/">くわしく見る</a>　<a href="'+p.g+'" target="_blank">Googleマップ</a>　<a href="'+p.nav+'" target="_blank">ナビ</a>'));
function km(a,b,c,d){{const R=6371,r=Math.PI/180,x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 2*R*Math.asin(Math.sqrt(x))}}
document.getElementById('near').onclick=()=>{{
 if(!navigator.geolocation){{alert('この端末では現在地が使えない');return}}
 navigator.geolocation.getCurrentPosition(pos=>{{const la=pos.coords.latitude,ln=pos.coords.longitude;
  const s=P.map(p=>({{...p,d:km(la,ln,p.lat,p.lng)}})).sort((a,b)=>a.d-b.d);
  document.getElementById('list').innerHTML=s.map(p=>'<li><a href="../spots/'+p.id+'/">'+p.name+'</a>（'+p.pref+'）約'+Math.round(p.d)+'km</li>').join('');
  m.setView([la,ln],7);L.circleMarker([la,ln],{{radius:7,color:'#a8432f'}}).addTo(m);
 }},()=>{{document.getElementById('list').innerHTML='<li>現在地を取得できなかった。端末の位置情報の許可を確かめてほしい。</li>'}});
}};
</script>"""
    return page("地図でさがす", body, path="map/", desc="全国の気場を地図でさがす。", nav="map", extra_head=head, depth=1)


def build_uranai(spots: list[dict]) -> str:
    pts = [{"id": s["id"], "name": s["name"], "pref": s["pref"], "lat": s["lat"], "lng": s["lng"], "ki": s["ki_tags"], "kigan": s["kigan"]} for s in spots]
    js = (ROOT / "site" / "kyusei.js").read_text(encoding="utf-8")
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>今行くなら、ここ。</h1>
<p>九星気学の吉方位で、今月のあなたに合う方角を出し、その方角にある気場を選ぶ。九星は陰陽道とともに日本で長く使われてきた暦と方位の考え方で、九星気学はそれを大正期にまとめたもの。行き先を決めるきっかけとして使ってほしい。</p></div>
<div class="form">
<label for="bd">生年月日</label><input type="date" id="bd" value="1970-01-01">
<label for="from">出発地</label>
<select id="from"><option value="geo">現在地を使う</option><option value="tokyo">東京</option><option value="nagoya">名古屋</option><option value="osaka">大阪</option><option value="fukuoka">福岡</option><option value="sendai">仙台</option><option value="sapporo">札幌</option></select>
<label for="ki">求めているもの（任意）</label>
<select id="ki"><option value="">とくになし</option><option>澄む</option><option>満ちる</option><option>鎮まる</option><option>立ち上がる</option><option>流れる</option></select>
<button class="btn pri" id="go" style="cursor:pointer">占う</button>
<p class="note" style="margin-top:12px">生年月日はこの端末の中だけで計算し、どこにも送らない。</p>
</div>
<div class="res" id="res"></div>
<p class="note">節入り（月の変わり目）の日に生まれた人は、星が前後で変わることがある。暦の吉日（天赦日・一粒万倍日）は計算で出した目安。占いは行き先を選ぶきっかけで、結果を約束するものではない。</p>
<script>const SPOTS={json.dumps(pts, ensure_ascii=False)};</script>
<script>{js}</script>"""
    return page("今行くならここ（九星気学の吉方位）", body, path="uranai/", desc="生年月日と出発地から、九星気学の今月の吉方位にある気場を選ぶ。", nav="uranai", depth=1)


def build_about() -> str:
    body = """<div class="hero" style="padding-bottom:8px"><h1>選び方</h1></div>
<section class="blk"><p>人気ランキングでも口コミの数でもなく、気功家の目で選ぶ。基準は四つ。</p>
<ul class="plain"><li>山・岩・滝・湧水・巨木など、自然そのものがご神体か、信仰の起点になっている</li>
<li>龍・水・天岩戸など、土地に根ざした伝承が古くから続いている</li>
<li>人が少なく、静かに立てる時間帯や場所がある</li>
<li>車で行ける。または近くに停めて歩ける</li></ul></section>
<section class="blk"><h2>二つの印</h2><p>最初はすべて「調べて紹介」。宗像朱利が実際に訪れた場所は「朱利が訪れた」に変わり、その場で感じたことと写真が加わる。このサイトは、朱利自身の旅の行き先リストでもある。</p></section>
<section class="blk"><h2>イヤシロチと気場</h2><p>イヤシロチは、楢崎皐月が使った言葉で、人や作物がよく育つ土地を指す。このサイトでは、梁蔭全メソッドを根に持つ現代新気功の見方で、気が澄む・満ちる・鎮まる・立ち上がる・流れる場所を「気場」と呼んでいる。</p>
<p>場所で何を感じるかは、人によって本当に違う。同じ人でも、その日の体と心で受け取り方が変わる。ここに書いた見立ては、行き先を選ぶ手がかりとして読んでほしい。</p></section>
<section class="blk"><h2>参拝について</h2><p>参拝の作法は、それぞれの寺社の決まりに従ってほしい。撮影禁止の場所では撮らない。積み石や御神木には触れない。</p></section>
<section class="blk"><h2>選定・監修</h2><p>宗像朱利。梁蔭全メソッド認定の仙道気功家。HULALI主宰。著書『あなたが「気」で変われば、世界は癒やされる。現代新氣功』。</p>
<p><a href="https://lin.ee/RR93wuL">公式LINE</a>　<a href="https://note.com/qigongforest">Note</a>　<a href="https://mienai-health.pages.dev">ミエナイ健康アーカイブ</a></p></section>"""
    return page("選び方", body, path="about/", desc="気場めぐりの選び方と、選定・監修の宗像朱利について。", nav="about", depth=1)


def main() -> None:
    spots = json.loads((ROOT / "data" / "spots.json").read_text(encoding="utf-8"))
    geo = json.loads((ROOT / "data" / "geo.json").read_text(encoding="utf-8")) if (ROOT / "data" / "geo.json").exists() else {}
    photos = json.loads((ROOT / "data" / "photos.json").read_text(encoding="utf-8")) if (ROOT / "data" / "photos.json").exists() else {}
    for s in spots:
        g = geo.get(s["id"]) or {}
        if g.get("lat"):
            s["lat"], s["lng"] = g["lat"], g["lng"]
        if g.get("official") and not s.get("official"):
            s["official"] = g["official"]
        s["jawiki"] = g.get("jawiki")
        s["photos"] = s.get("photos") or photos.get(s["id"]) or []
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    def w(rel: str, text: str) -> None:
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    w("index.html", build_index(spots))
    for s in spots:
        w(f"spots/{s['id']}/index.html", build_spot(s))
    w("map/index.html", build_map(spots))
    w("uranai/index.html", build_uranai(spots))
    w("about/index.html", build_about())
    shutil.copytree(ROOT / "site" / "static", OUT / "static")
    urls = ["", "map/", "uranai/", "about/"] + [f"spots/{s['id']}/" for s in spots]
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
      + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>" for u in urls) + "</urlset>")
    # 試作中は検索に載せない（公開時に Allow へ切り替える）
    pm = "".join(f"<Placemark><name>{e(s['name'])}</name><description>{e(s['pref'])}　{e(s['lead'])} {SITE_URL}/spots/{s['id']}/</description><Point><coordinates>{s['lng']},{s['lat']},0</coordinates></Point></Placemark>" for s in spots)
    w("kiba-meguri.kml", f'<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>{SITE_NAME}</name>{pm}</Document></kml>')
    if (ROOT / "images").exists():
        shutil.copytree(ROOT / "images", OUT / "images")
    w("robots.txt", "User-agent: *\nDisallow: /\n")
    print(f"built {len(spots)} spots -> {OUT}")


if __name__ == "__main__":
    main()
