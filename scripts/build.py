"""data/spots.json から静的サイトを public/ に作る。

使い方:  python3 scripts/build.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public"
SITE_URL = "https://kiba-meguri.pages.dev"
SITE_NAME = "パワースポットめぐり"
TAGLINE = "全国の気場（イヤシロチ）をさがす"
MIENAI_URL = "https://mienai-health.pages.dev"
SALON_URL = "https://yoor.jp/door/QigongForest"
LINE_URL = "https://lin.ee/RR93wuL"
NOTE_URL = "https://note.com/qigongforest"
MICHI_CAMP_URL = "https://michi-camp.pages.dev"
INDEXNOW_KEY = "5cfa8a45ed8a4dcca698707ee8415c7b"
HULALI_BOX = f"""<section class="blk hulali"><h2>気場から帰ったあとに</h2>
<p>気場で受け取ったものは、家に帰って三日もすると薄れる。僕はそれを、日々の気功でつなぎ直してきた。旅は入口で、続けるのは毎日の稽古のほうだ。</p>
<p>HULALIのオンラインサロンでは、その稽古を一緒にやっている。ベーシックは月3,000円で、15分の同時遠隔気功がつく。じっくり話したい人には、個人のオンライン面談つきのKiパーソナル（月9,800円）がある。合うかどうかは、一度のぞいて自分で決めればいい。</p>
<p class="btns"><a class="hb main" href="{SALON_URL}" target="_blank" rel="noopener">オンラインサロンを見る</a><a class="hb" href="{LINE_URL}" target="_blank" rel="noopener">公式LINEで話を聞く</a><a class="hb" href="{NOTE_URL}" target="_blank" rel="noopener">Noteを読む</a></p>
<p class="note">仙道気功家・宗像朱利（HULALI）。パワースポットめぐりの気の見立てを担当している。</p></section>"""

REGIONS = ["北海道", "東北", "関東", "中部", "近畿", "中国", "四国", "九州・沖縄"]
REGION_COLOR = {
    "北海道": ("#3f5d6b", "#9fb8bf"), "東北": ("#2f4a3a", "#8fae8a"),
    "関東": ("#4a3f2f", "#c4a874"), "中部": ("#24403a", "#7fa898"),
    "近畿": ("#3b3150", "#a596c0"), "中国": ("#503a2e", "#c99a7a"),
    "四国": ("#2e4450", "#86a9bd"), "九州・沖縄": ("#5a2f2a", "#d39a7c"),
}
# 地方ごとの差し色（落ち着いた中で見分けがつく色）
# 種類のまとまり（絞り込み用）
KIND_GROUP = [("神社・寺", ["神社", "寺", "御嶽"]), ("滝", ["滝"]), ("山・岩", ["山", "巨石", "岩", "峠", "高原"]),
              ("湖・川・湧水", ["湖", "湧水", "渓谷", "川", "池"]), ("森・巨木", ["森", "巨木"]), ("海・岬・島", ["岬", "島", "海岸"]),
              ("洞窟", ["洞窟", "鍾乳洞"])]


KIND_COLOR = {"神社・寺": "#c0392b", "滝": "#1f78c8", "山・岩": "#8a6a2f", "湖・川・湧水": "#139a8c",
              "森・巨木": "#3f8f3a", "海・岬・島": "#2d6fb0", "洞窟": "#7a5aa6", "そのほか": "#666"}
KIND_ICON = {"神社・寺": "⛩", "滝": "💧", "山・岩": "⛰", "湖・川・湧水": "🌊", "森・巨木": "🌲", "海・岬・島": "🏝", "洞窟": "🕳"}


def kind_group(kind: str) -> str:
    for g, ks in KIND_GROUP:
        if kind in ks:
            return g
    return "そのほか"


REGION_ACCENT = {
    "北海道": "#3d7ea6", "東北": "#4f8a5b", "関東": "#c08a2e", "中部": "#2f8c84",
    "近畿": "#7a5aa6", "中国": "#c0603a", "四国": "#2f72a8", "九州・沖縄": "#c2454a",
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
header.site{position:sticky;top:0;z-index:1000;background:rgba(246,242,234,.94);backdrop-filter:blur(6px);
border-bottom:1px solid var(--line)}
header.site .in{max-width:1080px;margin:0 auto;padding:10px 16px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.logo{font-family:"Noto Serif JP",serif;font-weight:700;font-size:clamp(20px,5.4vw,26px);color:var(--ink);text-decoration:none;letter-spacing:.08em}
.logo small{display:block;font-size:11px;font-weight:400;color:var(--ink2);letter-spacing:.1em}
nav.main{display:flex;gap:4px;flex-wrap:wrap;margin-left:auto}
nav.main a{color:var(--ink);text-decoration:none;font-size:14px;padding:6px 10px;border-radius:999px}
nav.main a:hover,nav.main a.on{background:var(--paper2)}
main{max-width:1080px;margin:0 auto;padding:0 16px 64px}
.hero{padding:56px 0 32px;text-align:left}
.hero h1{font-family:"Noto Serif JP",serif;font-size:clamp(28px,6vw,46px);line-height:1.35;margin:0 0 16px;letter-spacing:.04em}
.hero.dark p{color:#f3ede2}
.hero p{color:var(--ink2);max-width:640px;margin:0}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.chip{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:5px 12px;
font-size:13px;cursor:pointer;font-family:inherit}
.chip.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.chip.rg{border-color:var(--c);color:var(--c);font-weight:700}
.chip.rg.on{background:var(--c);color:#fff;border-color:var(--c)}
.chip.or{border-color:#b9c3d6;color:var(--indigo)}.chip.or.on{background:var(--indigo);border-color:var(--indigo);color:#fff}
.chip.kg{border-color:#e3b9ae;color:var(--accent)}.chip.kg.on{background:var(--accent);border-color:var(--accent);color:#fff}
.chip.kk{border-color:#dcc89c;color:var(--gold)}.chip.kk.on{background:var(--gold);border-color:var(--gold);color:#fff}
.chip.pf{font-size:12px;padding:4px 10px}
.nearbox{max-width:1100px;margin:10px auto 0;padding:0 16px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}.nearbox button{padding:10px 16px;border-radius:999px;border:0;background:#1f78c8;color:#fff;font-size:15px;font-weight:700;font-family:inherit;cursor:pointer}.nearbox select{padding:8px 10px;border-radius:999px;border:1px solid var(--line);font-size:14px;font-family:inherit;background:#fff}#nearlist{max-width:1100px;margin:8px auto 0;padding:0 16px}#nearlist ol{margin:6px 0 0;padding-left:20px}#nearlist li{margin:6px 0}#nearlist .gm{display:inline-block;margin-left:8px;padding:2px 10px;border-radius:999px;background:#e8f1fb;color:#1f78c8;font-size:13px;text-decoration:none;white-space:nowrap}.kmb{display:inline-block;margin:6px 0 0;padding:2px 8px;border-radius:999px;background:#1f78c8;color:#fff;font-size:12px}
.qbox{max-width:1100px;margin:18px auto 0;padding:0 16px}.qbox input{width:100%;box-sizing:border-box;padding:12px 16px;font-size:16px;border:2px solid var(--line);border-radius:999px;font-family:inherit;background:#fff}.qbox input:focus{outline:none;border-color:#1f78c8}
.chip.kd{background:color-mix(in srgb,var(--c) 12%,#fff);border-color:color-mix(in srgb,var(--c) 45%,#fff);color:var(--c);font-weight:700}
.chip.kd.on{background:var(--c);border-color:var(--c);color:#fff}
.chip.or{background:#eef2f9}.chip.kg{background:#fbefeb}.chip.kk{background:#f8f1df}
.chip.rg{background:color-mix(in srgb,var(--c) 10%,#fff)}
.hero-slide{position:relative;margin:0 -16px;min-height:min(78vh,620px);display:flex;align-items:flex-end;color:#fff;overflow:hidden}
.hero-slide .bg{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;transition:opacity 1.6s ease;transform:scale(1.04)}
.hero-slide .bg.on{opacity:1;animation:zoom 9s ease-out forwards}
@keyframes zoom{from{transform:scale(1.08)}to{transform:scale(1)}}
.hero-slide::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 30%,rgba(10,20,30,.72) 100%)}
.hero-slide .in{position:relative;z-index:2;padding:0 16px 34px;max-width:1080px;margin:0 auto;width:100%}
.hero-slide .kick{display:inline-block;font-size:13px;letter-spacing:.18em;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.45);padding:4px 12px;border-radius:999px;backdrop-filter:blur(4px)}
.hero-slide .sname{font-family:"Noto Serif JP",serif;font-weight:700;font-size:clamp(28px,8.6vw,84px);line-height:1.15;letter-spacing:.02em;white-space:nowrap;margin:0 0 12px;text-shadow:0 3px 22px rgba(0,0,0,.5)}
.hero-slide h1{font-family:"Noto Serif JP",serif;font-size:clamp(32px,7.5vw,58px);line-height:1.3;margin:14px 0 10px;letter-spacing:.04em;text-shadow:0 2px 18px rgba(0,0,0,.35)}
.hero-slide p{margin:0;max-width:640px;font-size:clamp(15px,3.6vw,17px);text-shadow:0 1px 8px rgba(0,0,0,.4)}
.hero-slide .credit{position:absolute;right:10px;bottom:6px;z-index:3;font-size:10px;opacity:.75}
.hero-slide .credit a{color:#fff}
.hero-slide .nmtag{display:inline-block;margin-top:14px;font-size:13px;background:rgba(0,0,0,.35);padding:3px 10px;border-radius:999px}
.kinds-big{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:22px 0 6px}
.kinds-big button{border:0;border-radius:16px;padding:14px 10px;color:#fff;font-family:inherit;font-weight:700;font-size:15px;cursor:pointer;
background:linear-gradient(135deg,var(--c),color-mix(in srgb,var(--c) 70%,#000));box-shadow:0 6px 16px color-mix(in srgb,var(--c) 30%,transparent);text-align:left}
.kinds-big button .ic{display:block;font-size:24px;line-height:1.2}
.kinds-big button small{display:block;font-weight:400;font-size:12px;opacity:.85}
.kinds-big button.on{outline:3px solid #fff;outline-offset:-6px}
.about-box{display:grid;grid-template-columns:1fr;gap:14px;margin:22px 0;background:linear-gradient(135deg,#fff7e8,#eef7f4);border:1px solid var(--line);border-radius:20px;padding:20px}
.about-box h2{font-family:"Noto Serif JP",serif;font-size:clamp(20px,4.6vw,26px);margin:0;line-height:1.5}
.about-box p{margin:0;font-size:15px}
.about-box .pts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.about-box .pts div{background:#fff;border-radius:14px;padding:12px 14px;font-size:14px;border-left:5px solid var(--c)}
.about-box .pts b{display:block;color:var(--c);font-size:15px}
.chip.pf.on{background:var(--c,var(--ink));border-color:var(--c,var(--ink));color:#fff}
.filters{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px 10px;margin:22px 0 24px;
box-shadow:0 6px 24px rgba(60,40,10,.06)}
.filters .lab{font-size:12px;color:var(--ink2);margin-top:8px;font-weight:700;letter-spacing:.06em}
.filters .lab::before{content:"";display:inline-block;width:8px;height:8px;border-radius:2px;background:var(--gold);margin-right:6px;vertical-align:1px}
.count{font-size:13px;color:var(--ink2);margin:0 0 10px}
.count b{font-size:20px;color:var(--accent);font-family:"Noto Serif JP",serif}
.reset{background:none;border:0;color:var(--indigo);text-decoration:underline;font-size:13px;cursor:pointer;font-family:inherit;padding:0;margin-left:8px}
.uranai-feat{position:relative;overflow:hidden;margin:22px 0 8px;border-radius:20px;padding:24px 20px;color:#fff;
background:radial-gradient(90% 120% at 100% 0%,#7a5aa6 0%,transparent 55%),radial-gradient(80% 100% at 0% 100%,#c0603a 0%,transparent 60%),linear-gradient(135deg,#22304a,#3b2d4d)}
.uranai-feat h2{font-family:"Noto Serif JP",serif;font-size:clamp(22px,5vw,30px);margin:4px 0 10px;line-height:1.4}
.uranai-feat .kick{font-size:12px;letter-spacing:.2em;color:#f0d9a0}
.uranai-feat p{margin:0 0 12px;color:#efe8f5}
.uranai-feat .steps{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0 18px}
.uranai-feat .steps div{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:8px 10px;font-size:13px;line-height:1.5}
.uranai-feat .steps b{display:block;color:#f0d9a0;font-size:12px;letter-spacing:.1em}
.uranai-feat .why{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin:6px 0 4px}
.uranai-feat .why div{background:rgba(255,255,255,.08);border-radius:14px;padding:12px 14px;font-size:14px;line-height:1.75;color:#efe8f5}
.uranai-feat .why b{display:block;color:#f0d9a0;font-size:15px;margin-bottom:2px}
.hero-slide .ura{display:inline-flex;align-items:center;gap:8px;margin-top:16px;background:linear-gradient(135deg,#f0d9a0,#e7b765);color:#2a2238;font-weight:700;padding:12px 20px;border-radius:999px;text-decoration:none;box-shadow:0 6px 20px rgba(0,0,0,.3);font-size:15px}
.hero-slide .ura small{font-weight:400;font-size:12px}
nav.main a.lang{border:1px solid var(--line);font-weight:700;letter-spacing:.05em}
nav.main a.ura-nav{background:#3a2c55;color:#f0d9a0 !important;border-radius:999px;padding-left:12px;padding-right:12px}
.uranai-feat .go{display:inline-block;background:#f0d9a0;color:#2a2238;font-weight:700;padding:12px 22px;border-radius:999px;text-decoration:none}
.uranai-feat .ban9{position:absolute;right:-30px;top:-30px;width:170px;opacity:.13;font-size:40px;line-height:1.3;font-family:"Noto Serif JP",serif;text-align:center;pointer-events:none}
.explain{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:16px 0 22px}
.explain div{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--c);border-radius:14px;padding:14px 16px;font-size:14px}
.explain h3{font-family:"Noto Serif JP",serif;font-size:17px;margin:0 0 6px;color:var(--c)}
.explain p{margin:0}
a.chip{text-decoration:none;color:inherit}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-bottom:4px solid var(--c,var(--line));border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink);
display:flex;flex-direction:column;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(60,40,10,.12)}
.ph .rg{position:absolute;bottom:0;left:0;right:0;height:0}
.pf .dot{display:inline-block;padding:1px 8px;border-radius:999px;background:var(--c);margin-right:6px;font-size:11px}
.ph{position:relative;aspect-ratio:16/10;display:flex;align-items:flex-end;padding:14px;color:#fff}
.ph .nm{font-family:"Noto Serif JP",serif;font-size:22px;font-weight:700;text-shadow:0 1px 8px rgba(0,0,0,.35);line-height:1.4}
.ph .pf{position:absolute;top:12px;left:14px;font-size:12px;letter-spacing:.1em;opacity:.9}
.badge{position:absolute;top:10px;right:10px;font-size:11px;padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.88);color:var(--ink)}
.badge.v{background:var(--accent);color:#fff}
.card .bd{padding:14px 16px 16px;font-size:14px;color:var(--ink2);flex:1}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.tag{font-size:11px;border:1px solid #b9c3d6;background:#eef1f7;border-radius:4px;padding:1px 7px;color:var(--indigo)}
.tag.ki{border-color:#dcc89c;background:#f7efdc;color:#7d6227}
.tag.kg{border-color:#e3b9ae;background:#fbeee9;color:var(--accent)}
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
.hulali{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:14px;padding:18px}
.hulali .btns{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 6px}
.hb{display:inline-block;padding:10px 16px;border-radius:999px;border:1px solid var(--accent);color:var(--accent);text-decoration:none;font-weight:700;font-size:14px}
.hb.main{background:var(--accent);color:#fff}
section.blk h2{font-family:"Noto Serif JP",serif;font-size:20px;margin:0 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
section.blk h2::before{content:"";display:inline-block;width:6px;height:18px;border-radius:3px;background:var(--c,var(--accent));margin-right:8px;vertical-align:-2px}
.park{display:inline-block;font-size:12px;font-weight:700;padding:2px 10px;border-radius:999px;margin:0 6px 6px 0}
.park.ok{background:#e3f0e3;color:#2f6b3a}.park.ng{background:#f7e3df;color:#9a3a2a}.park.mid{background:#f5ecd6;color:#7d6227}.park.un{background:#eee;color:#777}
section.blk p{margin:0 0 12px}
.ki-box{background:linear-gradient(135deg,#efe6d3,#f8f3e8);border:1px solid #e0d2b4;border-radius:14px;padding:18px 18px 8px}
.ki-box h2{border:0!important;color:var(--gold)}
.reason{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--c,var(--accent));border-radius:14px;padding:18px 18px 8px}
.reason h2{border:0!important}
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
#map{position:relative;z-index:0;height:70vh;min-height:420px;border-radius:14px;border:1px solid var(--line)}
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

# 既定は検索に公開。--private で noindex（試作に戻すとき）
PRIVATE = "--private" in sys.argv
ROBOTS_META = '<meta name="robots" content="noindex">\n' if PRIVATE else ""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Noto+Serif+JP:wght@500;700&display=swap" rel="stylesheet">')


def page(title: str, body: str, *, path: str, desc: str, nav: str = "", extra_head: str = "", depth: int = 0) -> str:
    base = "../" * depth
    full_title = f"{title}｜{SITE_NAME}" if title != SITE_NAME else f"{SITE_NAME}｜{TAGLINE}"
    items = [("", "気場をさがす", "top"), ("map/", "地図", "map"), ("uranai/", "🧭吉方位占い", "uranai"), ("about/", "選び方", "about")]
    navh = "".join(f'<a href="{base}{u}" class="{"on" if k == nav else ""}{" ura-nav" if k == "uranai" else ""}">{t}</a>' for u, t, k in items)
    has_en = path in ("", "map/", "uranai/", "about/") or path.startswith("spots/")
    alt = ""
    if has_en:
        navh += f'<a href="{base}en/{path}" class="lang" lang="en" hreflang="en">EN</a>'
        alt = (f'<link rel="alternate" hreflang="ja" href="{SITE_URL}/{path}"><link rel="alternate" hreflang="en" href="{SITE_URL}/en/{path}">'
               f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{path}">')
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE_URL}/{urllib.parse.quote(path)}">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/feed.xml">{alt}
<meta name="p:domain_verify" content="e540158bfa4d96a94ab13ba6fc8baf00"/>
<meta property="og:title" content="{e(full_title)}"><meta property="og:description" content="{e(desc)}">
{"" if "og:image" in extra_head else f'<meta property="og:image" content="{SITE_URL}/ogp.jpg"><meta name="twitter:card" content="summary_large_image">'}<meta property="og:type" content="website"><meta property="og:url" content="{SITE_URL}/{urllib.parse.quote(path)}">
{ROBOTS_META}{FONTS}<style>{CSS}</style>{extra_head}</head><body>
<header class="site"><div class="in"><a class="logo" href="{base}">{SITE_NAME}<small>{TAGLINE}</small></a><nav class="main">{navh}</nav></div></header>
<main>{body}</main>
<footer>{SITE_NAME}　運営：パワースポットめぐり編集部（運営協力：HULALI）<br>
掲載情報は確認日時点のものです。参拝時間や御朱印の受付は変わることがあるので、出かける前に電話か公式で確かめてください。<br>
<a href="{base}sagasu/">県・ご利益・由来から探す</a>　<a href="{MIENAI_URL}">姉妹サイト ミエナイ健康アーカイブ</a>　<a href="{MICHI_CAMP_URL}/">姉妹サイト くるま旅 道の駅しるべ</a>　<a href="{SALON_URL}" target="_blank" rel="noopener">HULALI オンラインサロン</a>　<a href="{LINE_URL}" target="_blank" rel="noopener">公式LINE</a></footer>
</body></html>"""


def ph_style(s: dict) -> str:
    a, b = REGION_COLOR.get(s["region"], ("#333", "#999"))
    if s.get("photos"):
        p = s["photos"][0]
        return f"background:linear-gradient(180deg,rgba(0,0,0,.08) 30%,rgba(0,0,0,.6)),url('/{p['src']}') center/cover"
    return f"background:radial-gradient(120% 90% at 85% 10%,{b} 0%,transparent 55%),linear-gradient(160deg,{a},#1d1a16)"


def status_label(s: dict) -> tuple[str, str]:
    if s.get("visited"):
        return ("現地を訪ねた", "v")
    return ("調べて紹介", "")


def large_badge(s: dict) -> str:
    v = s.get("large") or ""
    cls = {"可": "ok", "不可": "ng", "条件付き": "mid"}.get(v, "un")
    lab = {"可": "大型車OK", "不可": "大型車は不可", "条件付き": "大型車は条件付き"}.get(v, "大型車は確認中")
    return f'<span class="park {cls}">{lab}</span>'


CITY_JSON = re.search(r'const CITY=(\{.*?\});', (ROOT / 'site' / 'kyusei.js').read_text(encoding='utf-8')).group(1)


def qnorm(x: str) -> str:
    import re, unicodedata
    x = unicodedata.normalize("NFKC", x or "").lower()
    x = re.sub(r"\s+", "", x)
    x = x.translate(str.maketrans("眞國彌櫻氣澤瀧嶽寶廣齋邊濱佛黑圓藏淺髙", "真国弥桜気沢滝岳宝広斎辺浜仏黒円蔵浅高"))
    return "".join(chr(ord(c) - 0x60) if "\u30a1" <= c <= "\u30f6" else c for c in x)


def card(s: dict, base: str) -> str:
    lab, cls = status_label(s)
    c = REGION_ACCENT.get(s["region"], "#888")
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in s["origin_tags"])
    tags += "".join(f'<span class="tag kg">{e(t)}</span>' for t in s["kigan"][:2])
    tags += "".join(f'<span class="tag ki">{e(t)}</span>' for t in s["ki_tags"])
    if s.get("large") == "可":
        tags += '<span class="tag" style="background:#e3f0e3;border-color:#b7d3b7;color:#2f6b3a">大型車OK</span>'
    data = {
        "region": s["region"], "pref": s["pref"], "kind": kind_group(s.get("kind", "")), "origin": s["origin_tags"], "kigan": s["kigan"], "ki": s["ki_tags"],
        "large": "可" if s.get("large") == "可" else "",
    }
    return f"""<a class="card" style="--c:{c}" href="{base}spots/{s['id']}/" data-f='{e(json.dumps(data, ensure_ascii=False))}' data-ll="{s['lat']},{s['lng']}" data-gm="{e(gmap_dir(s))}" data-q="{e(qnorm(" ".join([s['name'], s.get('yomi', ''), s['pref'], s.get('city', ''), s.get('address', ''), s.get('kind', ''), s.get('lead', '')])))}">
<div class="ph" style="{ph_style(s)}"><span class="pf"><span class="dot">{e(s['region'])}</span>{e(s['pref'])}・{e(s.get('kind', ''))}</span><span class="badge {cls}">{lab}</span>
<span class="nm">{e(s['name'])}</span></div>
<div class="bd">{e(s['lead'])}<div class="tags">{tags}</div></div></a>"""


PREF_ORDER = ["北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県", "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県",
              "東京都", "神奈川県", "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県", "三重県",
              "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県",
              "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"]

URANAI_FEAT = """<section class="uranai-feat" id="uranai-feat"><div class="ban9">四九二<br>三五七<br>八一六</div>
<div class="kick">このサイトの看板　九星気学の吉方位占い</div>
<h2>行き先に迷ったら、<br>方角に決めてもらう。</h2>
<div class="why"><div><b>何の占い？</b>九星気学。生まれた年と月の星から、今月あなたが動くとよい方角（吉方位）を読む、日本の暦の知恵。昔の人は旅立ちや引っ越しの前に、方角と日取りを選んできた。</div>
<div><b>なぜ占う？</b>僕は気場を、どこへ行くかと同じくらい、いつ・どちらへ向かうかで選んできた。全国にこれだけあると、人は迷って動けなくなる。だから方角に背中を押してもらう。迷う時間を減らして、まず出かける。そのための占い。</div></div>
<div class="steps"><div><b>1</b>生年月日を入れる</div><div><b>2</b>出発地を選ぶ（現在地か47都道府県）</div><div><b>3</b>吉方位の気場と吉日が出る</div></div>
<a class="go" href="{base}uranai/">無料で占う　→</a>
<p style="font-size:12px;margin:12px 0 0;opacity:.8">生年月日は端末の中で計算し、どこにも送らない。占いは行き先を選ぶきっかけで、結果を約束するものではない。</p></section>"""


def build_index(spots: list[dict]) -> str:
    regions = [r for r in REGIONS if any(s["region"] == r for s in spots)]
    order = ["龍", "水", "山", "巨石", "御神木", "海", "神話", "古代祭祀"]
    origins = sorted({t for s in spots for t in s["origin_tags"]}, key=lambda t: order.index(t) if t in order else 99)
    kigans = sorted({t for s in spots for t in s["kigan"]})
    kis = ["澄む", "満ちる", "鎮まる", "立ち上がる", "流れる"]
    kis = [k for k in kis if any(k in s["ki_tags"] for s in spots)]
    prefs = sorted({s["pref"] for s in spots}, key=lambda x: PREF_ORDER.index(x) if x in PREF_ORDER else 99)
    pref_region = {s["pref"]: s["region"] for s in spots}
    pref_n = {x: sum(1 for s in spots if s["pref"] == x) for x in prefs}

    def row(label, key, vals, cls):
        c = "".join(f'<button class="chip {cls}" data-k="{key}" data-v="{e(v)}">{e(v)}</button>' for v in vals)
        return f'<div class="lab">{label}</div><div class="chips">{c}</div>'

    rg = "".join(f'<button class="chip rg" style="--c:{REGION_ACCENT[r]}" data-k="region" data-v="{e(r)}">{e(r)}</button>' for r in regions)
    pf = "".join(f'<button class="chip pf" style="--c:{REGION_ACCENT.get(pref_region[x], "#555")}" data-k="pref" data-v="{e(x)}" data-r="{e(pref_region[x])}">{e(x)}<small style="opacity:.6"> {pref_n[x]}</small></button>' for x in prefs)
    present = {kind_group(s.get("kind", "")) for s in spots}
    kinds_row = "".join(f'<button class="chip kd" style="--c:{KIND_COLOR[g]}" data-k="kind" data-v="{e(g)}">{KIND_ICON.get(g, "")} {e(g)}</button>' for g, _ in KIND_GROUP if g in present)
    prefopts = '<option value="">県から選ぶ（全国）</option>' + "".join(f'<option value="{e(x)}">{e(x)}（{pref_n[x]}）</option>' for x in prefs)
    cards = "".join(card(s, "") for s in spots)
    slide_ids = ("kegon", "juniko-aoike", "takachiho-kyo", "itsukushima", "mishakaike", "oirase", "nachi")
    slides = [(s, s["photos"][0]) for sid in slide_ids for s in spots if s["id"] == sid and s.get("photos")]
    bgs = "".join(f'<div class="bg{" on" if i == 0 else ""}" style="background-image:url(\'/{p["src"]}\')" data-nm="{e(s["name"])}（{e(s["pref"])}）" data-cr="{e(p.get("author", ""))} / {e(p.get("license", ""))}" data-url="{e(p.get("page", ""))}" data-href="spots/{s["id"]}/"></div>' for i, (s, p) in enumerate(slides))
    first = slides[0] if slides else None
    kn = {g: sum(1 for s in spots if kind_group(s.get("kind", "")) == g) for g, _ in KIND_GROUP}
    kinds_big = "".join(f'<button style="--c:{KIND_COLOR[g]}" data-kind="{e(g)}"><span class="ic">{KIND_ICON.get(g, "")}</span>{e(g)}<small>{kn[g]}か所</small></button>' for g, _ in KIND_GROUP if kn.get(g))
    body = f"""<div class="hero-slide" id="hs">{bgs}<div class="in">
<span class="kick">全国のパワースポット・イヤシロチ</span>
<h1>あなたのイヤシロチが<br>見つかる。</h1>
<p>滝、山、巨石、湖、森、古い社。気が満ちる場所を全国から{len(spots)}か所。種類で、地方で、生年月日の吉方位で探せる。</p>
<a class="ura" href="uranai/">🧭 吉方位の気場を占う <small>無料・生年月日だけ</small></a><br>
<a class="nmtag" id="hsnm" href="{"spots/" + first[0]["id"] + "/" if first else "#"}" style="color:#fff;text-decoration:none">📍 {e(first[0]["name"]) + "（" + e(first[0]["pref"]) + "）" if first else ""}</a>
</div><div class="credit">写真：<a id="hscr" href="{e(first[1].get("page", "")) if first else "#"}" target="_blank" rel="noopener">{e(first[1].get("author", "")) + " / " + e(first[1].get("license", "")) if first else ""}</a>（Wikimedia Commons）</div></div>
{URANAI_FEAT.replace("{base}", "")}
<section class="about-box">
<h2>このサイトについて</h2>
<p>厳選した気場（イヤシロチ）と、今のあなたにとって気が強く働く場所を探せるサイト。イヤシロチは、昭和の研究者・楢崎皐月が、草木がよく育ち、人が心地よく過ごせる土地を呼んだ言葉。パワースポットと呼ばれてきた場所を、気の流れという目でもう一度選び直し、なぜそこが気場なのかを一か所ずつ書いた。</p>
<div class="pts">
<div style="--c:#1f78c8"><b>気場を厳選</b>滝・山・巨石・湖・森・社を全国から。それぞれに気の目線の解説つき。</div>
<div style="--c:#7a5aa6"><b>今、あなたに強い場所</b>九星気学の吉方位で、今月向かうとよい方角の気場を近い順に。</div>
<div style="--c:#3f8f3a"><b>車で行ける情報</b>時間、駐車場と大型車の可否、近くの道の駅・温泉・店まで。</div>
</div></section>
<div class="kinds-big" id="kb">{kinds_big}</div>
<div class="qbox"><input id="q" type="search" placeholder="名前で探す（例：本栖湖、華厳の滝、ほんすこ）" autocomplete="off" enterkeyhint="search"></div>
<div class="nearbox"><button id="nearbtn" type="button">📍 現在地の近くを探す</button><select id="nearpref"><option value="">または県から（県庁から近い順）</option>{"".join(f'<option>{x}</option>' for x in PREF_ORDER)}</select><select id="nearr" style="display:none"><option value="30">30km以内</option><option value="50" selected>50km以内</option><option value="100">100km以内</option><option value="0">全国</option></select><span class="note" id="nearmsg"></span></div><div id="nearlist"></div>
<div class="filters">
<div class="lab">地方</div><div class="chips">{rg}</div>
<div class="lab">種類</div><div class="chips">{kinds_row}</div>
<div class="lab">都道府県</div><div class="chips" id="prefs"><select id="prefsel" style="padding:7px 10px;border-radius:999px;border:1px solid var(--line);font-size:14px;font-family:inherit;background:#fff">{prefopts}</select>{pf}</div>
{row("由来", "origin", origins, "or")}{row("祈願（伝わるご利益）", "kigan", kigans, "kg")}{row("気の質（見立て）", "ki", kis, "kk")}
<div class="lab">車</div><div class="chips"><button class="chip" data-k="large" data-v="可">大型車で停められる</button></div>
</div>
<p class="count"><b id="n">{len(spots)}</b> か所<button class="reset" id="reset" style="display:none">条件をすべて外す</button></p>
<div class="grid" id="grid">{cards}</div>
<p class="note" id="none" style="display:none">この組み合わせに合う場所はまだない。条件を一つ外してみてほしい。</p>
<section class="blk" style="margin-top:28px"><h2>県・ご利益・由来から探す</h2><div class="chips">{"".join(f'<a class="chip" href="{tax_href(k, v, "")}">{e(v)}</a>' for k, v in [("kigan", x) for x in kigans] + [("origin", x) for x in origins] + [("pref", x) for x in prefs])}</div><p style="margin-top:8px"><a href="sagasu/">すべての探し方を見る</a></p></section>
<script>
(function(){{const bs=[...document.querySelectorAll('#hs .bg')];if(bs.length<2)return;let i=0;
 setInterval(()=>{{bs[i].classList.remove('on');i=(i+1)%bs.length;const b=bs[i];b.classList.add('on');
  const nm=document.getElementById('hsnm');nm.textContent='📍 '+b.dataset.nm;nm.href=b.dataset.href;
  const cr=document.getElementById('hscr');cr.textContent=b.dataset.cr;cr.href=b.dataset.url}},6000)}})();
document.querySelectorAll('#kb button').forEach(b=>b.addEventListener('click',()=>{{
 const c=document.querySelector('.chip[data-k="kind"][data-v="'+b.dataset.kind+'"]');if(c)c.click();
 document.querySelectorAll('#kb button').forEach(x=>x.classList.toggle('on',x===b&&c&&c.classList.contains('on')));
 document.querySelector('.count').scrollIntoView({{behavior:'smooth',block:'start'}})}}));
const sel={{}};const QO='眞國彌櫻氣澤瀧嶽寶廣齋邊濱佛黑圓藏淺髙',QN='真国弥桜気沢滝岳宝広斎辺浜仏黒円蔵浅高';const qn=x=>x.normalize('NFKC').toLowerCase().replace(/[眞國彌櫻氣澤瀧嶽寶廣齋邊濱佛黑圓藏淺髙]/g,c=>QN[QO.indexOf(c)]).replace(/\\s+/g,'').replace(/[\\u30a1-\\u30f6]/g,c=>String.fromCharCode(c.charCodeAt(0)-0x60));
document.getElementById('q').addEventListener('input',()=>apply());
function apply(){{
 document.querySelectorAll('#prefs .chip').forEach(p=>{{p.style.display=(sel.region&&p.dataset.r===sel.region)?'':'none'}});
 const ps=document.getElementById('prefsel');ps.style.display=sel.region?'none':'';ps.value=sel.region?'':(sel.pref||'');
 const q=qn(document.getElementById('q').value);
 let n=0;document.querySelectorAll('#grid .card').forEach(c=>{{const f=JSON.parse(c.dataset.f);
  const ok=Object.entries(sel).every(([k,v])=>Array.isArray(f[k])?f[k].includes(v):f[k]===v)&&(!q||c.dataset.q.includes(q))&&nearOK(c);
  c.style.display=ok?'':'none';if(ok)n++}});
 document.getElementById('n').textContent=n;
 document.getElementById('none').style.display=n?'none':'';
 document.getElementById('reset').style.display=(Object.keys(sel).length||q)?'':'none';
}}
document.querySelectorAll('.filters .chip').forEach(b=>b.addEventListener('click',()=>{{
 const k=b.dataset.k,v=b.dataset.v;
 if(sel[k]===v){{delete sel[k];b.classList.remove('on')}}else{{document.querySelectorAll('.chip[data-k="'+k+'"]').forEach(x=>x.classList.remove('on'));sel[k]=v;b.classList.add('on')}}
 if(k==='region'&&sel.pref){{const pc=document.querySelector('.chip[data-k="pref"].on');if(pc&&sel.region&&pc.dataset.r!==sel.region){{pc.classList.remove('on');delete sel.pref}}}}
 if(k==='pref'&&sel.pref){{const r=b.dataset.r;if(sel.region!==r){{document.querySelectorAll('.chip[data-k="region"]').forEach(x=>x.classList.toggle('on',x.dataset.v===r));sel.region=r}}}}
 apply();
}}));
document.getElementById('prefsel').onchange=ev=>{{const v=ev.target.value;document.querySelectorAll('.filters .chip.on').forEach(x=>x.classList.remove('on'));for(const k in sel)delete sel[k];
 if(v){{sel.pref=v;document.querySelectorAll('.chip[data-k="pref"]').forEach(x=>x.classList.toggle('on',x.dataset.v===v))}}apply();ev.target.value=v}};
apply();
const NT={{topf:'選んだ県から近い気場',kmf:(f,n)=>f+'（県庁）から約'+n+'km',top:'現在地から近い気場',km:n=>'現在地から約'+n+'km',gm:'Googleマップで道順',none:'この範囲には見つからない。範囲を広げてみて。',ok:'近い順に並べた',ng:'今は現在地がうまく取れなかった。Macなら「システム設定」→「プライバシーとセキュリティ」→「位置情報サービス」でChromeがオンか、Wi-Fiがオンかを確かめてほしい。右の「県から」でも探せる。',deny:'位置情報の使用がブロックされている。アドレスバー左のアイコン→「サイトの設定」→「位置情報」を「許可」にして、もう一度押してほしい。Macは「システム設定」→「プライバシーとセキュリティ」→「位置情報サービス」でブラウザをオンに。',retry:'もう少し時間をかけて現在地を探している…',frompref:'県庁所在地から近い順に並べた',wait:'現在地を確認中…'}};
var here=null,nearFrom='',nearPref='';function nkm(n){{return nearFrom?NT.kmf(nearFrom,n):NT.km(n)}}
function nearOK(c){{if(here&&nearPref){{try{{return JSON.parse(c.dataset.f).pref===nearPref}}catch(e){{return true}}}}const r=+document.getElementById('nearr').value;return !here||!r||(+c.dataset.km<=r)}}
function nearList(){{if(!here)return;const cs=[...document.querySelectorAll('#grid .card')].filter(c=>c.style.display!=='none').slice(0,5);
 document.getElementById('nearlist').innerHTML=cs.length?'<b>'+(nearFrom?NT.topf:NT.top)+'</b><ol>'+cs.map(c=>'<li><a href="'+c.getAttribute('href')+'">'+c.querySelector('.nm').textContent+'</a> '+nkm(Math.round(+c.dataset.km))+'<a class="gm" href="'+c.dataset.gm+'" target="_blank" rel="noopener">'+NT.gm+'</a></li>').join('')+'</ol>':'<p>'+NT.none+'</p>'}}
function nearSet(la,ln){{here=[la,ln];const R=Math.PI/180,g=document.getElementById('grid');
 const cs=[...g.querySelectorAll('.card')];cs.forEach(c=>{{const [a,b]=c.dataset.ll.split(',').map(Number);
  const x=Math.sin((a-la)*R/2)**2+Math.cos(la*R)*Math.cos(a*R)*Math.sin((b-ln)*R/2)**2;c.dataset.km=(2*6371*Math.asin(Math.sqrt(x))).toFixed(1);
  let k=c.querySelector('.kmb');if(!k){{k=document.createElement('span');k.className='kmb';c.querySelector('.bd').prepend(k)}}k.textContent=nkm(Math.round(+c.dataset.km))}});
 cs.sort((p,q)=>p.dataset.km-q.dataset.km).forEach(c=>g.appendChild(c));
 document.getElementById('nearr').style.display='';document.getElementById('nearmsg').textContent=NT.ok;apply();nearList();
 document.getElementById('nearlist').scrollIntoView({{behavior:'smooth',block:'start'}})}}
const CITY_LL={CITY_JSON};
function nearErr(err,m){{m.innerHTML=(err&&err.code===1)?NT.deny:NT.ng}}
document.getElementById('nearbtn').onclick=()=>{{const m=document.getElementById('nearmsg');
 if(!navigator.geolocation){{m.innerHTML=NT.ng;return}}m.textContent=NT.wait;
 const ok=p=>{{document.getElementById('nearpref').value='';nearFrom='';nearPref='';document.getElementById('nearr').style.visibility='';nearSet(p.coords.latitude,p.coords.longitude)}};
 navigator.geolocation.getCurrentPosition(ok,e1=>{{
  if(e1&&e1.code===1){{nearErr(e1,m);return}}
  m.textContent=NT.retry;navigator.geolocation.getCurrentPosition(ok,e2=>nearErr(e2,m),{{enableHighAccuracy:true,timeout:45000,maximumAge:0}})}},
  {{enableHighAccuracy:false,timeout:30000,maximumAge:600000}})}};
document.getElementById('nearpref').onchange=ev=>{{const v=ev.target.value;if(!v||!CITY_LL[v])return;
 nearFrom=v;nearPref=v;nearSet(CITY_LL[v][0],CITY_LL[v][1]);document.getElementById('nearr').style.visibility='hidden';document.getElementById('nearmsg').textContent=NT.frompref}};
document.getElementById('nearr').onchange=()=>{{apply();nearList()}};
document.getElementById('reset').onclick=()=>{{document.getElementById('q').value='';for(const k in sel)delete sel[k];document.querySelectorAll('.filters .chip.on').forEach(x=>x.classList.remove('on'));apply()}};
</script>"""
    return page(SITE_NAME, body, path="", desc=f"全国のパワースポット・イヤシロチ（気場）をさがす。滝・山・巨石・湖・森・社など全国のパワースポットを、気の目線の解説、時間・駐車場（大型車の可否）・近くの道の駅、九星気学の吉方位占いつきで紹介。", nav="top")


def _load_points(name: str) -> list[dict]:
    f = ROOT / "data" / f"{name}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def _clean(pts: list[dict], kind: str) -> list[dict]:
    import re
    out, seen = [], set()
    for p in pts:
        n = p["name"].replace("\u3000", " ").replace(";", " ").replace("「", "").replace("」", "")
        n = re.sub(r"^道の駅\s*[:：]?\s*", "道の駅 ", n).strip()
        if kind == "michinoeki" and (re.search(r"(入口|前|バス停|駐車場|トイレ|案内|交差点)$", n) or n == "道の駅"):
            continue
        if kind == "onsen" and (n.startswith("足湯") or n.endswith("足湯") or len(n) < 3):
            continue
        key = re.sub(r"\s", "", n)
        if key in seen:
            continue
        seen.add(key)
        out.append({**p, "name": n})
    return out


MICHI = _clean(_load_points("michinoeki"), "michinoeki")
ONSEN = _clean(_load_points("onsen"), "onsen")


MC = json.loads((ROOT / "data" / "michi_camp.json").read_text(encoding="utf-8")) if (ROOT / "data" / "michi_camp.json").exists() else []

# 切り口ページ：/pref/県名/ /kigan/祈願/ /origin/由来/ /kind/種類/
TAX = [("pref", "都道府県"), ("kind", "種類"), ("kigan", "伝わるご利益"), ("origin", "由来")]


def tax_vals(s: dict, key: str) -> list[str]:
    if key == "pref":
        return [s["pref"]]
    if key == "kind":
        return [kind_group(s.get("kind", ""))]
    if key == "kigan":
        return list(s["kigan"])
    return list(s["origin_tags"])


def tax_path(key: str, v: str) -> str:
    return f"{key}/{v}/"


def tax_href(key: str, v: str, base: str) -> str:
    return f"{base}{key}/{urllib.parse.quote(v)}/"


def tax_title(key: str, v: str) -> str:
    if key == "pref":
        return f"{v}のパワースポット・気場"
    if key == "kigan":
        return {"心を整えたい": "心を整えたいときに行くパワースポット", "決断の前に": "決断の前に行くパワースポット",
                "交通・旅の安全": "交通・旅の安全のパワースポット"}.get(v, f"{v}のパワースポット")
    return f"{v}のパワースポット"


def tax_link(key: str, v: str, base: str, style: str = "") -> str:
    return f'<a class="pill" href="{tax_href(key, v, base)}"{style}>{e(v)}</a>'


def km(a_lat, a_lng, b_lat, b_lng) -> float:
    import math
    r = 6371.0
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = p2 - p1, math.radians(b_lng - a_lng)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def nearest(s: dict, pts: list[dict], n: int, limit: float) -> list[tuple[float, dict]]:
    out = sorted(((km(s["lat"], s["lng"], p["lat"], p["lng"]), p) for p in pts), key=lambda x: x[0])
    return [(d, p) for d, p in out if d <= limit][:n]


def nearby_html(s: dict) -> str:
    rows = []
    for d, p in (nearest(s, MC, 2, 30) if MC else []):
        rows.append(f'<li><a href="{MICHI_CAMP_URL}/s/{p["sid"]}/" target="_blank" rel="noopener">{e(p["name"])}</a>　<span class="note">直線で約{d:.0f}km・温泉や犬連れ情報は道の駅しるべで</span></li>')
    for label, pts, n, lim in ((("道の駅", MICHI, 2, 30),) if not MC else ()) + (("温泉", ONSEN, 2, 25),):
        for d, p in nearest(s, pts, n, lim):
            q = urllib.parse.quote(p["name"])
            pill = "" if p["name"].startswith(label) else f'<span class="pill">{label}</span>'
            rows.append(f'<li>{pill}<a href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank" rel="noopener">{e(p["name"])}</a>　<span class="note">直線で約{d:.0f}km</span></li>')
    if not rows:
        return ""
    return '<p><b>近くの道の駅・温泉</b>　<span class="note">位置は © OpenStreetMap contributors。車中泊の可否や営業は各施設で確認を</span></p><ul class="plain">' + "".join(rows) + "</ul>"


def build_spot(s: dict, spots: list[dict]) -> str:
    lab, cls = status_label(s)
    story = "".join(f"<p>{e(p)}</p>" for p in s["story"])
    imp = ""
    if s.get("impression"):
        imp = f'<section class="blk"><h2>現地で感じたこと（{e(s["visited"])}）</h2>' + "".join(f"<p>{e(p)}</p>" for p in s["impression"]) + "</section>"
    health = f'<p class="note">{e(s["health_note"])}</p>' if s.get("health_note") else ""
    stay = "".join(f"<li><b>{e(x['name'])}</b>　<span class='note'>{e(x['note'])}</span></li>" for x in s["stay"]) or "<li class='note'>確認中</li>"
    food = "".join((f"<li><a href='{e(x['url'])}' target='_blank' rel='noopener'><b>{e(x['name'])}</b></a>" if x.get("url") else f"<li><b>{e(x['name'])}</b>") + f"　<span class='note'>{e(x['note'])}</span></li>" for x in s["food"]) or "<li class='note'>確認中</li>"
    src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener" target="_blank">{e(x["title"])}</a></li>' for x in s["sources"])
    kami = "、".join(s["kami"])
    tags = "".join(tax_link("origin", t, "../../") for t in s["origin_tags"])
    kis = "".join(f'<span class="pill" style="background:#f3e6c8">{e(t)}</span>' for t in s["ki_tags"])
    kigan = "".join(tax_link("kigan", t, "../../") for t in s["kigan"])
    others = [x for x in spots if x["id"] != s["id"]]
    near = nearest(s, others, 4, 120)
    near_html = ""
    if near:
        lis = "".join(f'<li><a href="../{x["id"]}/"><b>{e(x["name"])}</b></a>　<span class="note">{e(x["pref"])}・{e(x.get("kind", ""))}・直線で約{d:.0f}km</span></li>' for d, x in near)
        near_html = (f'<section class="blk"><h2>近くの気場</h2><ul class="plain">{lis}</ul>'
                     f'<p style="margin-top:8px"><a href="{tax_href("pref", s["pref"], "../../")}">{e(s["pref"])}の気場をすべて見る</a>　'
                     f'<a href="{tax_href("kind", kind_group(s.get("kind", "")), "../../")}">{e(kind_group(s.get("kind", "")))}の気場をもっと見る</a></p></section>')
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
    reason = ""
    if s.get("ki_reason"):
        reason = '<section class="blk reason"><h2>なぜ、ここが気場なのか</h2>' + "".join(f"<p>{e(x)}</p>" for x in s["ki_reason"]) + '<p class="note">気の目線での見立て。感じ方は人によって違う。</p></section>'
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
<div class="cols" style="--c:{REGION_ACCENT.get(s['region'], '#a8432f')}"><div>
{reason}
<section class="blk ki-box"><h2>気の見どころ</h2><p>{e(s['why'])}</p>
<p><b>向いている人</b>　{e(s['suits'])}</p><p><b>過ごし方</b>　{e(s['howto'])}</p>{health}</section>
{imp}
{gallery}
<section class="blk"><h2>{"由来と神々" if kami else "由来と言い伝え"}</h2>{story}{f'<p class="note">祀られている神：{e(kami)}</p>' if kami else ""}</section>
<section class="blk"><h2>地図（Googleマップ）</h2><iframe class="gmap" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={s['lat']},{s['lng']}&z=15&output=embed" title="{e(s['name'])}の地図"></iframe>
<p class="note"><a href="{gmap_search(s)}" target="_blank" rel="noopener">Googleマップのアプリで開く</a></p></section>
<section class="blk"><h2>車で行く人へ</h2><div>{large_badge(s)}</div>{f"<p>{e(s['car'])}</p>" if s['car'] else ""}<p><b>駐車場</b>　{e(s['parking'])}</p>
{f'<p class="note"><a href="{e(s["parking_map"])}" target="_blank" rel="noopener">駐車場の場所をGoogleマップで開く</a></p>' if s.get("parking_map") else ""}
{f'<p class="note">{e(s["large_note"])}</p>' if s.get("large_note") else ""}
{f'<p><b>近くで泊まる・停める</b></p><ul class="plain">{stay}</ul>' if s["stay"] or not nearby_html(s) else ""}{nearby_html(s)}</section>
<section class="blk"><h2>近くで食べる・買う</h2><ul class="plain">{food}</ul>{f'<p style="margin-top:10px"><b>あわせて</b>　{e(s["local"])}</p>' if s['local'] else ""}</section>
{near_html}
{HULALI_BOX}
<section class="blk sources"><h2>出典と確認日</h2><ul class="plain">{src}{wiki}</ul>{checked}</section>
</div>
<aside class="side"><dl>
{f"<dt>御朱印</dt><dd>{e(s['goshuin'])}</dd>" if s.get("kind") in ("神社", "寺") or (s.get("goshuin") or "確認中") != "確認中" else ""}<dt>種類</dt><dd><a href="{tax_href("kind", kind_group(s.get("kind", "")), "../../")}">{e(s.get("kind", ""))}</a></dd>
<dt>参拝・授与の時間</dt><dd>{e(s['hours'])}</dd>
<dt>料金</dt><dd>{e(s['fee'])}</dd>
<dt>駐車場</dt><dd>{large_badge(s)}<br>{e(s.get('parking_short') or s['parking'])}</dd>
<dt>よい時期</dt><dd>{e(s['best'])}</dd>
<dt>住所</dt><dd><a href="{tax_href("pref", s["pref"], "../../")}">{e(s["pref"])}</a> {e(s['address'])}</dd>
<dt>由来</dt><dd>{tags}</dd>
<dt>伝わるご利益</dt><dd>{kigan}</dd>
<dt>気の質（見立て）</dt><dd>{kis}</dd>
</dl>
<a class="mienai" href="{MIENAI_URL}"><small>姉妹サイト</small><br>ミエナイ健康アーカイブで、気と体の話を読む</a>
</aside></div>"""
    return page(s["name"], body, path=f"spots/{s['id']}/", desc=f"{s['name']}（{s['pref']}）。{s['lead']}", depth=2, extra_head=spot_ld(s))


def abs_img(src: str) -> str:
    return f"{SITE_URL}/{urllib.parse.quote(src)}"


def spot_ld(s: dict) -> str:
    """検索結果に場所として出るための構造化データ（JSON-LD）と、SNSで共有されたときの画像"""
    url = f"{SITE_URL}/spots/{s['id']}/"
    place = {"@context": "https://schema.org", "@type": ["TouristAttraction", "PlaceOfWorship"] if s.get("kind") in ("神社", "寺", "御嶽") else "TouristAttraction",
             "name": s["name"], "description": s["lead"], "url": url,
             "address": {"@type": "PostalAddress", "addressCountry": "JP", "addressRegion": s["pref"], "addressLocality": s.get("city", ""), "streetAddress": s.get("address", "")},
             "geo": {"@type": "GeoCoordinates", "latitude": s["lat"], "longitude": s["lng"]}}
    if s.get("official"):
        place["sameAs"] = s["official"]
    og = ""
    if s.get("photos"):
        place["image"] = [abs_img(x["src"]) for x in s["photos"][:3]]
        og = f'<meta property="og:image" content="{abs_img(s["photos"][0]["src"])}"><meta name="twitter:card" content="summary_large_image">'
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": f"{SITE_URL}/"},
        {"@type": "ListItem", "position": 2, "name": s["pref"], "item": f"{SITE_URL}/{urllib.parse.quote(tax_path('pref', s['pref']))}"},
        {"@type": "ListItem", "position": 3, "name": s["name"], "item": url}]}
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (place, crumb))
    return og + ld


def tax_groups(spots: list[dict]) -> dict[str, list[tuple[str, list[dict]]]]:
    out = {}
    for key, _ in TAX:
        vals: dict[str, list[dict]] = {}
        for s in spots:
            for v in tax_vals(s, key):
                if v:
                    vals.setdefault(v, []).append(s)
        if key == "pref":
            order = sorted(vals, key=lambda x: PREF_ORDER.index(x) if x in PREF_ORDER else 99)
        elif key == "kind":
            order = [g for g, _ in KIND_GROUP if g in vals]
        else:
            order = sorted(vals, key=lambda x: -len(vals[x]))
        out[key] = [(v, vals[v]) for v in order]
    return out


def build_tax(key: str, v: str, ss: list[dict], groups: dict) -> str:
    base = "../../"
    label = dict(TAX)[key]
    title = tax_title(key, v)
    ss = sorted(ss, key=lambda s: (PREF_ORDER.index(s["pref"]) if s["pref"] in PREF_ORDER else 99, s["name"]))
    intro = {
        "pref": f"{v}で、気の流れという目で選んだ場所を{len(ss)}か所。滝・山・巨石・森・社まで、なぜそこが気場なのかを一か所ずつ書いた。時間、駐車場と大型車の可否、近くの道の駅や温泉もそれぞれのページに。",
        "kind": f"{v}の気場を全国から{len(ss)}か所。同じ{v}でも、気が澄む場所もあれば、満ちる場所、鎮まる場所もある。北から順に並べた。",
        "kigan": f"昔から「{v}」のご利益が伝わる場所を{len(ss)}か所。ご利益は社寺や土地に伝わる話として載せている。効き目を約束するものではないので、行き先を選ぶ手がかりにしてほしい。",
        "origin": f"「{v}」にまつわる由来や伝承を持つ場所を{len(ss)}か所。土地に根ざした話が、なぜそこが気場と呼ばれてきたかを教えてくれる。",
    }[key]
    extra = ""
    if key == "pref" and v in PREF_ORDER:
        extra = f'<p class="note"><a href="{MICHI_CAMP_URL}/area/{PREF_ORDER.index(v) + 1:02d}/" target="_blank" rel="noopener">{e(v)}の道の駅・RVパークを探す（姉妹サイト くるま旅 道の駅しるべ）</a></p>'
    sib = "".join(f'<a class="chip{" on" if x == v else ""}" href="{tax_href(key, x, base)}">{e(x)}<small style="opacity:.6"> {len(xs)}</small></a>' for x, xs in groups[key])
    cards = "".join(card(s, base) for s in ss)
    body = f"""<div class="hero" style="padding-bottom:8px"><div class="note" style="margin-bottom:6px"><a href="{base}">トップ</a> › <a href="{base}sagasu/">探す</a> › {e(label)}</div><h1>{e(title)}</h1><p>{e(intro)}</p>{extra}</div>
<div class="grid">{cards}</div>
<section class="blk" style="margin-top:28px"><h2>ほかの{e(label)}で探す</h2><div class="chips">{sib}</div></section>"""
    desc = f"{title}を{len(ss)}か所。" + "、".join(s["name"] for s in ss[:6]) + "など。気の目線の解説、駐車場、近くの道の駅つき。"
    return page(title, body, path=tax_path(key, v), desc=desc, depth=2)


def build_sagasu(groups: dict) -> str:
    base = "../"
    secs = "".join(f'<section class="blk"><h2>{e(label)}から探す</h2><div class="chips">'
                   + "".join(f'<a class="chip" href="{tax_href(key, v, base)}">{e(v)}<small style="opacity:.6"> {len(xs)}</small></a>' for v, xs in groups[key])
                   + "</div></section>" for key, label in TAX)
    body = f'<div class="hero" style="padding-bottom:8px"><h1>県・ご利益・由来から探す</h1><p>行きたい県、伝わるご利益、土地の由来から気場を探せる。</p></div>{secs}'
    return page("県・ご利益・由来から探す", body, path="sagasu/", desc="全国のパワースポット・気場を、都道府県、種類、伝わるご利益、由来から探す。", depth=1)


def build_map(spots: list[dict]) -> str:
    pts = [{"id": s["id"], "name": s["name"], "pref": s["pref"], "lat": s["lat"], "lng": s["lng"],
            "img": (s.get("photos") or [{}])[0].get("src"), "g": gmap_search(s), "nav": gmap_dir(s)} for s in spots]
    head = ('<link rel="stylesheet" href="../static/leaflet/leaflet.css">'
            '<script src="../static/leaflet/leaflet.js"></script>')
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>地図でさがす</h1><p>ピンを押すと、その場所のページへ進める。「現在地から近い順」で、今いる場所の近くも探せる。</p></div>
<div id="map"></div>
<p><button class="btn" id="near" style="width:100%;margin-top:12px;cursor:pointer">現在地から近い順に並べる</button></p>
<select id="mpref" style="width:100%;margin-top:8px;padding:10px;border-radius:10px;border:1px solid var(--line);font-size:15px"><option value="">現在地が取れないときは、県を選ぶ（県庁から近い順）</option>{"".join(f"<option>{x}</option>" for x in PREF_ORDER)}</select><p class="note" id="mmsg"></p><ol id="list" class="plain"></ol>
<div class="side" style="margin:14px 0"><b>Googleマップに全部入れる</b><br>
<a href="/kiba-meguri.kml" download>パワースポットめぐりの全スポット（KMLファイル）</a>をダウンロードして、<a href="https://www.google.com/maps/d/" target="_blank" rel="noopener">Googleマイマップ</a>で「新しい地図を作成」→「インポート」で読み込むと、Googleマップのアプリの「保存済み」→「マップ」からいつでも見られる。</div>
<p class="note">地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">地理院タイル</a>（国土地理院）</p>
<script>
const P={json.dumps(pts, ensure_ascii=False)};
const m=L.map('map').setView([36.2,137.8],5);
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル</a>'}}).addTo(m);
P.forEach(p=>L.marker([p.lat,p.lng]).addTo(m).bindPopup((p.img?'<img src="/'+p.img+'" style="width:200px;height:120px;object-fit:cover;border-radius:6px"><br>':'')+'<b>'+p.name+'</b><br>'+p.pref+'<br><a href="../spots/'+p.id+'/">くわしく見る</a>　<a href="'+p.g+'" target="_blank">Googleマップ</a>　<a href="'+p.nav+'" target="_blank">ナビ</a>'));
function km(a,b,c,d){{const R=6371,r=Math.PI/180,x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 2*R*Math.asin(Math.sqrt(x))}}
const CITY_LL={CITY_JSON};let meMk=null;
function sortFrom(la,ln){{const s=P.map(p=>({{...p,d:km(la,ln,p.lat,p.lng)}})).sort((a,b)=>a.d-b.d);
 document.getElementById('list').innerHTML=s.slice(0,40).map(p=>'<li><a href="../spots/'+p.id+'/">'+p.name+'</a>（'+p.pref+'）約'+Math.round(p.d)+'km</li>').join('');
 m.setView([la,ln],8);if(meMk)m.removeLayer(meMk);meMk=L.circleMarker([la,ln],{{radius:8,color:'#a8432f'}}).addTo(m);
 document.getElementById('list').scrollIntoView({{behavior:'smooth',block:'start'}})}}
function mErr(err){{document.getElementById('mmsg').innerHTML=(err&&err.code===1)?'位置情報の使用がブロックされている。アドレスバー左のアイコン→「サイトの設定」→「位置情報」を「許可」にして、もう一度押してほしい。':'今は現在地がうまく取れなかった。Macなら「システム設定」→「プライバシーとセキュリティ」→「位置情報サービス」でChromeがオンか、Wi-Fiがオンかを確かめてほしい。下の「県を選ぶ」でも探せる。'}}
document.getElementById('near').onclick=()=>{{const g=document.getElementById('mmsg');
 if(!navigator.geolocation){{mErr(null);return}}g.textContent='現在地を確認中…';
 const ok=pos=>{{g.textContent='';document.getElementById('mpref').value='';sortFrom(pos.coords.latitude,pos.coords.longitude)}};
 navigator.geolocation.getCurrentPosition(ok,e1=>{{if(e1&&e1.code===1){{mErr(e1);return}}
  g.textContent='もう少し時間をかけて現在地を探している…';navigator.geolocation.getCurrentPosition(ok,mErr,{{enableHighAccuracy:true,timeout:45000,maximumAge:0}})}},
  {{enableHighAccuracy:false,timeout:30000,maximumAge:600000}})}};
document.getElementById('mpref').onchange=ev=>{{const v=ev.target.value;if(!v||!CITY_LL[v])return;
 sortFrom(CITY_LL[v][0],CITY_LL[v][1]);document.getElementById('mmsg').textContent='県庁所在地から近い順に並べた'}};
</script>"""
    return page("地図でさがす", body, path="map/", desc="全国の気場を地図でさがす。", nav="map", extra_head=head, depth=1)


def build_uranai(spots: list[dict]) -> str:
    pts = [{"id": s["id"], "name": s["name"], "pref": s["pref"], "lat": s["lat"], "lng": s["lng"], "ki": s["ki_tags"], "kigan": s["kigan"]} for s in spots]
    js = (ROOT / "site" / "kyusei.js").read_text(encoding="utf-8")
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>今行くなら、ここ。</h1>
<p>使うのは九星気学。生まれた年と月の星から、今月あなたが動くとよい方角（吉方位）を出し、その方角にある気場を近い順に選ぶ。行き先に迷って動けないくらいなら、方角に決めてもらえばいい。僕はそうやって出かけてきた。</p></div>

<div class="form">
<label for="bd">生年月日</label><input type="date" id="bd" value="1970-01-01">
<label for="from">出発地</label>
<select id="from"><option value="geo">現在地を使う</option><optgroup label="都道府県（県庁所在地から）"><option>北海道</option><option>青森県</option><option>岩手県</option><option>宮城県</option><option>秋田県</option><option>山形県</option><option>福島県</option><option>茨城県</option><option>栃木県</option><option>群馬県</option><option>埼玉県</option><option>千葉県</option><option>東京都</option><option>神奈川県</option><option>新潟県</option><option>富山県</option><option>石川県</option><option>福井県</option><option>山梨県</option><option>長野県</option><option>岐阜県</option><option>静岡県</option><option>愛知県</option><option>三重県</option><option>滋賀県</option><option>京都府</option><option>大阪府</option><option>兵庫県</option><option>奈良県</option><option>和歌山県</option><option>鳥取県</option><option>島根県</option><option>岡山県</option><option>広島県</option><option>山口県</option><option>徳島県</option><option>香川県</option><option>愛媛県</option><option>高知県</option><option>福岡県</option><option>佐賀県</option><option>長崎県</option><option>熊本県</option><option>大分県</option><option>宮崎県</option><option>鹿児島県</option><option>沖縄県</option></optgroup></select>
<label for="ki">求めているもの（任意）</label>
<select id="ki"><option value="">とくになし</option><option>澄む</option><option>満ちる</option><option>鎮まる</option><option>立ち上がる</option><option>流れる</option></select>
<button class="btn pri" id="go" style="cursor:pointer">占う</button>
<p class="note" style="margin-top:12px">生年月日はこの端末の中だけで計算・保存し、どこにも送らない。</p>
</div>
<div class="res" id="res"></div>
<div class="explain">
<div style="--c:#7a5aa6"><h3>九星気学とは</h3><p>一白から九紫まで九つの星が、年ごと月ごとに方位盤の上を巡っていく。生まれた年の星（本命星）と月の星（月命星）を軸に、その月の方角のよしあしを読む。陰陽道とともに日本で長く使われてきた暦と方位の考え方を、大正期に園田真次郎がまとめたもの。</p></div>
<div style="--c:#c0603a"><h3>吉方位とは</h3><p>あなたの星と相性のよい星が回ってきている方角。昔の人は旅立ちや引っ越しの前に方角を選び、悪い方角を避けて「方違え」をした。五黄殺・暗剣殺など、避けるべき方角も同時に出る。</p></div>
<div style="--c:#2f8c84"><h3>このページでわかること</h3><p>今月の方位盤（あなたにとっての吉と凶）、吉方位にある気場のおすすめ（年の吉方位とも重なる場所を上に）、これから60日の天赦日・一粒万倍日。求めているもの（澄む・鎮まる…）を選ぶと、その気の質の場所を優先する。</p></div>
</div>
<p class="note">節入り（月の変わり目）の日に生まれた人は、星が前後で変わることがある。暦の吉日（天赦日・一粒万倍日）は計算で出した目安。占いは行き先を選ぶきっかけで、結果を約束するものではない。</p>
<script>const SPOTS={json.dumps(pts, ensure_ascii=False)};</script>
<script>{js}</script>"""
    return page("今行くならここ（九星気学の吉方位）", body, path="uranai/", desc="生年月日と出発地から、九星気学の今月の吉方位にある気場を選ぶ。", nav="uranai", depth=1)


def build_about() -> str:
    body = """<div class="hero" style="padding-bottom:8px"><h1>選び方</h1></div>
<section class="blk"><p>人気ランキングでも口コミの数でもなく、気の流れという目で選ぶ。基準は四つ。</p>
<ul class="plain"><li>滝・山・岩・湖・湧水・巨木など、自然そのものに力がある。社がある場所なら、自然がご神体か信仰の起点になっている</li>
<li>龍・水・天岩戸など、土地に根ざした伝承が古くから続いている</li>
<li>人が少なく、静かに立てる時間帯や場所がある</li>
<li>車で行ける。または近くに停めて歩ける</li></ul></section>
<section class="blk"><h2>二つの印</h2><p>最初はすべて「調べて紹介」。運営の者が実際に訪ねた場所は「現地を訪ねた」に変わり、その場で感じたことと写真が加わる。キャンピングカーで順に回っていくので、印は少しずつ増えていく。</p></section>
<section class="blk"><h2>イヤシロチと気場</h2><p>イヤシロチは、楢崎皐月が使った言葉で、人や作物がよく育つ土地を指す。このサイトでは、梁蔭全メソッドを根に持つ現代新気功の見方で、気が澄む・満ちる・鎮まる・立ち上がる・流れる場所を「気場」と呼んでいる。</p>
<p>場所で何を感じるかは、人によって本当に違う。同じ人でも、その日の体と心で受け取り方が変わる。ここに書いた見立ては、行き先を選ぶ手がかりとして読んでほしい。</p></section>
<section class="blk"><h2>駐車場と大型車</h2><p>キャンピングカーやマイクロバスで行く人のために、駐車場に大型車が停められるかを印で示している。「大型車OK」は公式や自治体の案内で大型・バスの区画が確かめられた場所。「条件付き」は台数が少ない、時期で規制がかかる、手前の駐車場から歩くなどの場合。印のない場所は確認中。</p></section>
<section class="blk"><h2>参拝について</h2><p>参拝の作法は、それぞれの寺社の決まりに従ってほしい。撮影禁止の場所では撮らない。積み石や御神木には触れない。</p></section>
<section class="blk"><h2>運営について</h2><p>パワースポットめぐり編集部が運営している。気の見立てには、仙道気功家・宗像朱利（HULALI）が協力している。</p>
<p><a href="https://yoor.jp/door/QigongForest">HULALI オンラインサロン</a>　<a href="https://lin.ee/RR93wuL">HULALI 公式LINE</a>　<a href="https://note.com/qigongforest">Note</a>　<a href="https://mienai-health.pages.dev">姉妹サイト ミエナイ健康アーカイブ</a></p></section>"""
    return page("選び方", body, path="about/", desc="パワースポットめぐりの選び方、駐車場の印、運営について。", nav="about", depth=1)


def build_feed(spots: list[dict], pins: bool) -> str:
    """feed.xml は読者・ニュースアプリ用。pins.xml は写真つきの場所だけを並べた Pinterest の自動ピン用"""
    from email.utils import formatdate
    import datetime as dt
    def rfc(d: str) -> str:
        try:
            return formatdate(dt.datetime.strptime(d, "%Y-%m-%d").replace(hour=9, tzinfo=dt.timezone(dt.timedelta(hours=9))).timestamp())
        except ValueError:
            return formatdate(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp())
    xs = [s for s in spots if s.get("photos")] if pins else list(spots)
    xs.sort(key=lambda s: (s.get("checked") or "", s["id"]), reverse=True)
    items = []
    for s in xs[:100]:
        u = f"{SITE_URL}/spots/{s['id']}/"
        desc = f"{s['lead']}（{s['pref']}・{s.get('kind', '')}）"
        img = ""
        if s.get("photos"):
            ph = s["photos"][0]
            src = abs_img(ph["src"])
            desc += f"　写真：{ph.get('author', '')}／{ph.get('license', '')}（Wikimedia Commons）"
            img = f'<enclosure url="{e(src)}" type="image/jpeg" length="0"/><media:content url="{e(src)}" medium="image"/>'
        items.append(f"<item><title>{e(s['name'])}｜{e(s['pref'])}のパワースポット</title><link>{u}</link><guid isPermaLink=\"true\">{u}</guid>"
                     f"<pubDate>{rfc(s.get('checked') or '')}</pubDate><description>{e(desc)}</description>{img}</item>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>'
            f"<title>{SITE_NAME}｜{TAGLINE}</title><link>{SITE_URL}/</link><description>{e(TAGLINE)}。気の目線で選んだ全国の気場。</description>"
            "<language>ja</language>" + "".join(items) + "</channel></rss>\n")


def make_ogp(path: Path) -> None:
    """トップ用のOGP画像（1200x630）。華厳の滝の写真に名前を重ねる。"""
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
    except ImportError:
        return
    src = ROOT / "images" / "kegon" / "1.jpg"
    fonts = ["/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]
    font = next((f for f in fonts if Path(f).exists()), None)
    if not src.exists() or not font:
        return
    im = Image.open(src).convert("RGB")
    w, h = im.size; r = max(1200 / w, 630 / h)
    im = im.resize((round(w * r), round(h * r)))
    l, t = (im.width - 1200) // 2, (im.height - 630) // 2
    im = im.crop((l, t, l + 1200, t + 630))
    sh = Image.new("RGBA", (1200, 630), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for y in range(630):
        d.line([(0, y), (1200, y)], fill=(10, 20, 30, int(40 + 150 * y / 630)))
    im = Image.alpha_composite(im.convert("RGBA"), sh)
    d = ImageDraw.Draw(im)
    d.text((70, 330), SITE_NAME, font=ImageFont.truetype(font, 92), fill="white", stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((74, 455), TAGLINE, font=ImageFont.truetype(font, 46), fill=(240, 217, 160), stroke_width=1, stroke_fill=(0, 0, 0))
    d.text((74, 530), "滝・山・巨石・湖・森・社　九星気学の吉方位占いつき", font=ImageFont.truetype(font, 30), fill="white")
    im.convert("RGB").save(path, "JPEG", quality=85)


def load_spots() -> list[dict]:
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
    return spots


def main() -> None:
    spots = load_spots()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    def w(rel: str, text: str) -> None:
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    w("index.html", build_index(spots))
    for s in spots:
        w(f"spots/{s['id']}/index.html", build_spot(s, spots))
    groups = tax_groups(spots)
    tax_urls = []
    for key, _ in TAX:
        for v, ss in groups[key]:
            w(f"{tax_path(key, v)}index.html", build_tax(key, v, ss, groups))
            tax_urls.append(urllib.parse.quote(tax_path(key, v)))
    w("sagasu/index.html", build_sagasu(groups))
    w("map/index.html", build_map(spots))
    w("uranai/index.html", build_uranai(spots))
    w("about/index.html", build_about())
    shutil.copytree(ROOT / "site" / "static", OUT / "static")
    urls = ["", "map/", "uranai/", "about/", "sagasu/"] + tax_urls + [f"spots/{s['id']}/" for s in spots]
    w("feed.xml", build_feed(spots, pins=False))
    w("pins.xml", build_feed(spots, pins=True))
    w(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_en
    urls += build_en.build(spots, w)
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
      + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>" for u in urls) + "</urlset>")
    pm = "".join(f"<Placemark><name>{e(s['name'])}</name><description>{e(s['pref'])}　{e(s['lead'])} {SITE_URL}/spots/{s['id']}/</description><Point><coordinates>{s['lng']},{s['lat']},0</coordinates></Point></Placemark>" for s in spots)
    w("kiba-meguri.kml", f'<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>{SITE_NAME}</name>{pm}</Document></kml>')
    if (ROOT / "images").exists():
        shutil.copytree(ROOT / "images", OUT / "images")
    make_ogp(OUT / "ogp.jpg")
    if PRIVATE:
        w("robots.txt", "User-agent: *\nDisallow: /\n")
    else:
        w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    # Google Search Console の所有権確認ファイル（消さない）
    w("googlec5c2bdf51dc3c9a6.html", "google-site-verification: googlec5c2bdf51dc3c9a6.html")
    print(f"built {len(spots)} spots -> {OUT}")


if __name__ == "__main__":
    main()
