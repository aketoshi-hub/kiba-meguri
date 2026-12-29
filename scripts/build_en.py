"""英語版（/en/）を作る。build.py の main() から呼ばれる。
訳文は data/en/*.json（スポットごとの name/lead/story/ki/suits/howto/best/health）、
時間・料金・駐車場の短い訳は data/en/practical.json（{日本語: 英語}）。無い所は日本語のまま出す。"""
from __future__ import annotations

import glob
import json
import re
import urllib.parse

import build as B

e = B.e
ROOT = B.ROOT
SITE_URL = B.SITE_URL
EN_NAME = "Power Spot Meguri"
EN_TAG = "Japan's power spots, chosen through ki"

PREF_EN = {
    "北海道": "Hokkaido", "青森県": "Aomori", "岩手県": "Iwate", "宮城県": "Miyagi", "秋田県": "Akita", "山形県": "Yamagata", "福島県": "Fukushima",
    "茨城県": "Ibaraki", "栃木県": "Tochigi", "群馬県": "Gunma", "埼玉県": "Saitama", "千葉県": "Chiba", "東京都": "Tokyo", "神奈川県": "Kanagawa",
    "新潟県": "Niigata", "富山県": "Toyama", "石川県": "Ishikawa", "福井県": "Fukui", "山梨県": "Yamanashi", "長野県": "Nagano", "岐阜県": "Gifu",
    "静岡県": "Shizuoka", "愛知県": "Aichi", "三重県": "Mie", "滋賀県": "Shiga", "京都府": "Kyoto", "大阪府": "Osaka", "兵庫県": "Hyogo",
    "奈良県": "Nara", "和歌山県": "Wakayama", "鳥取県": "Tottori", "島根県": "Shimane", "岡山県": "Okayama", "広島県": "Hiroshima", "山口県": "Yamaguchi",
    "徳島県": "Tokushima", "香川県": "Kagawa", "愛媛県": "Ehime", "高知県": "Kochi", "福岡県": "Fukuoka", "佐賀県": "Saga", "長崎県": "Nagasaki",
    "熊本県": "Kumamoto", "大分県": "Oita", "宮崎県": "Miyazaki", "鹿児島県": "Kagoshima", "沖縄県": "Okinawa",
}
REGION_EN = {"北海道": "Hokkaido", "東北": "Tohoku", "関東": "Kanto", "中部": "Chubu", "近畿": "Kansai", "中国": "Chugoku", "四国": "Shikoku", "九州・沖縄": "Kyushu & Okinawa"}
KIND_EN = {"神社": "Shrine", "寺": "Temple", "御嶽": "Sacred grove (utaki)", "滝": "Waterfall", "渓谷": "Gorge", "池": "Pond", "洞窟": "Cave", "山": "Mountain",
           "湖": "Lake", "海岸": "Coast", "島": "Island", "岬": "Cape", "森": "Forest", "巨石": "Sacred rock", "峠": "Mountain pass", "湧水": "Spring",
           "川": "River", "巨木": "Giant tree", "岩": "Rock", "高原": "Highland", "鍾乳洞": "Limestone cave"}
GROUP_EN = {"神社・寺": "Shrines & temples", "滝": "Waterfalls", "山・岩": "Mountains & rocks", "湖・川・湧水": "Lakes, rivers & springs",
            "森・巨木": "Forests & giant trees", "海・岬・島": "Sea, capes & islands", "洞窟": "Caves", "そのほか": "Other"}
KI_EN = {"澄む": "Clearing", "満ちる": "Filling", "鎮まる": "Calming", "立ち上がる": "Rising", "流れる": "Flowing"}
LARGE_EN = {"可": ("ok", "Large vehicles OK"), "不可": ("ng", "No large vehicles"), "条件付き": ("mid", "Large vehicles: conditions apply")}

CSS_EN = """
body{font-family:"Inter","Noto Sans JP",system-ui,sans-serif}
.logo{letter-spacing:.02em}
.ja-box{background:var(--paper2);border-radius:12px;padding:10px 14px;font-size:14px}
.ja-box .ja{display:block;font-size:13px;color:var(--ink2);margin-top:2px}
"""


def load_en() -> dict:
    d: dict = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "en" / "e*.json"))):
        d.update(json.loads(open(f, encoding="utf-8").read()))
    return d


def load_practical() -> dict:
    f = ROOT / "data" / "en" / "practical.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


PR: dict = {}


def tr(ja: str | None) -> str:
    """時間・料金などの短い文を英訳。訳が無ければ日本語に印をつけて出す。"""
    if not ja:
        return "Not yet checked"
    if ja in PR:
        return e(PR[ja])
    return f'{e(ja)} <span class="note">(Japanese)</span>'


def page(title: str, body: str, *, path: str, desc: str, nav: str = "", extra_head: str = "", depth: int = 0, ja_path: str | None = None) -> str:
    jp = path if ja_path is None else ja_path
    base = "../" * depth
    root = "../" * (depth + 1)
    full = f"{title} | {EN_NAME}" if title != EN_NAME else f"{EN_NAME} | {EN_TAG}"
    items = [("", "Find spots", "top"), ("map/", "Map", "map"), ("uranai/", "🧭 Lucky direction", "uranai"), ("about/", "About", "about")]
    navh = "".join(f'<a href="{base}{u}" class="{"on" if k == nav else ""}{" ura-nav" if k == "uranai" else ""}">{t}</a>' for u, t, k in items)
    navh += f'<a href="{root}{jp}" class="lang" lang="ja" hreflang="ja">日本語</a>'
    url = f"{SITE_URL}/en/{urllib.parse.quote(path)}"
    og = "" if "og:image" in extra_head else f'<meta property="og:image" content="{SITE_URL}/ogp.jpg"><meta name="twitter:card" content="summary_large_image">'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ja" href="{SITE_URL}/{urllib.parse.quote(jp)}"><link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="x-default" href="{SITE_URL}/{urllib.parse.quote(jp)}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:locale" content="en_US">
{og}<meta property="og:type" content="website"><meta property="og:url" content="{url}">
{B.ROBOTS_META}{B.FONTS}<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet"><style>{B.CSS}{CSS_EN}</style>{extra_head}</head><body>
<header class="site"><div class="in"><a class="logo" href="{base}">{EN_NAME}<small>{EN_TAG}</small></a><nav class="main">{navh}</nav></div></header>
<main>{body}</main>
<footer>{EN_NAME} (パワースポットめぐり) — run by the Power Spot Meguri editorial team, with ki guidance from HULALI.<br>
Information is as of the date checked. Opening hours and access change, so please confirm on the official site before you go.<br>
<a href="{base}about/">How we choose</a>　<a href="{root}{jp}" lang="ja">日本語版</a></footer>
</body></html>"""


def name(s: dict, T: dict) -> str:
    return (T.get(s["id"]) or {}).get("name") or s["name"]


def card(s: dict, T: dict, base: str) -> str:
    t = T.get(s["id"]) or {}
    c = B.REGION_ACCENT.get(s["region"], "#888")
    g = B.kind_group(s.get("kind", ""))
    tags = "".join(f'<span class="tag ki">{KI_EN.get(x, x)}</span>' for x in s["ki_tags"])
    if s.get("large") == "可":
        tags += '<span class="tag" style="background:#e3f0e3;border-color:#b7d3b7;color:#2f6b3a">Large vehicles OK</span>'
    data = {"region": REGION_EN.get(s["region"]), "pref": PREF_EN.get(s["pref"], s["pref"]), "kind": GROUP_EN.get(g), "ki": [KI_EN.get(x, x) for x in s["ki_tags"]]}
    return f"""<a class="card" style="--c:{c}" href="{base}spots/{s['id']}/" data-f='{e(json.dumps(data))}' data-ll="{s['lat']},{s['lng']}" data-gm="{e(B.gmap_dir(s))}" data-q="{e(B.qnorm(" ".join([name(s, T), s['name'], s.get('yomi', ''), PREF_EN.get(s['pref'], ''), s['pref'], KIND_EN.get(s.get('kind', ''), '')])))}">
<div class="ph" style="{B.ph_style(s)}"><span class="pf"><span class="dot">{e(REGION_EN.get(s['region'], ''))}</span>{e(PREF_EN.get(s['pref'], s['pref']))} · {e(KIND_EN.get(s.get('kind', ''), s.get('kind', '')))}</span>
<span class="nm">{e(name(s, T))}</span></div>
<div class="bd">{e(t.get('lead') or '')}<div class="tags">{tags}</div></div></a>"""


URANAI_FEAT = """<section class="uranai-feat" id="uranai-feat"><div class="ban9">四九二<br>三五七<br>八一六</div>
<div class="kick">Our signature feature: Nine Star Ki lucky directions</div>
<h2>Can't decide where to go?<br>Let the direction decide.</h2>
<div class="why"><div><b>What is it?</b>Nine Star Ki (kyusei kigaku) is a Japanese calendar tradition. From the stars of your birth year and month, it reads which directions are lucky for you to travel this month. People in Japan have long chosen the day and direction before a journey or a move.</div>
<div><b>Why use it?</b>With so many spots across Japan, it is easy to freeze. Our ki advisor has always chosen power spots by when and which way to go as much as by where. Let the direction give you a push, spend less time deciding, and just go.</div></div>
<div class="steps"><div><b>1</b>Enter your birthday</div><div><b>2</b>Pick where you start (your location or any prefecture)</div><div><b>3</b>Get spots in your lucky direction, plus lucky days</div></div>
<a class="go" href="uranai/">Try it free →</a>
<p style="font-size:12px;margin:12px 0 0;opacity:.8">Your birthday is calculated on your device and never sent anywhere. It is a way to pick a destination, not a promise of results.</p></section>"""


def build_index(spots: list[dict], T: dict) -> str:
    regions = [r for r in B.REGIONS if any(s["region"] == r for s in spots)]
    present = {B.kind_group(s.get("kind", "")) for s in spots}
    rg = "".join(f'<button class="chip rg" style="--c:{B.REGION_ACCENT[r]}" data-k="region" data-v="{e(REGION_EN[r])}">{e(REGION_EN[r])}</button>' for r in regions)
    kd = "".join(f'<button class="chip kd" style="--c:{B.KIND_COLOR[g]}" data-k="kind" data-v="{e(GROUP_EN[g])}">{B.KIND_ICON.get(g, "")} {e(GROUP_EN[g])}</button>' for g, _ in B.KIND_GROUP if g in present)
    prefs = sorted({s["pref"] for s in spots}, key=lambda x: B.PREF_ORDER.index(x) if x in B.PREF_ORDER else 99)
    pref_n = {x: sum(1 for s in spots if s["pref"] == x) for x in prefs}
    pref_r = {s["pref"]: s["region"] for s in spots}
    pf = "".join(f'<button class="chip pf" style="--c:{B.REGION_ACCENT.get(pref_r[x], "#555")}" data-k="pref" data-v="{e(PREF_EN[x])}" data-r="{e(REGION_EN[pref_r[x]])}">{e(PREF_EN[x])}<small style="opacity:.6"> {pref_n[x]}</small></button>' for x in prefs)
    prefopts = '<option value="">All prefectures</option>' + "".join(f'<option value="{e(PREF_EN[x])}">{e(PREF_EN[x])} ({pref_n[x]})</option>' for x in prefs)
    ki = "".join(f'<button class="chip kk" data-k="ki" data-v="{v}">{v}</button>' for v in KI_EN.values())
    kn = {g: sum(1 for s in spots if B.kind_group(s.get("kind", "")) == g) for g, _ in B.KIND_GROUP}
    big = "".join(f'<button style="--c:{B.KIND_COLOR[g]}" data-kind="{e(GROUP_EN[g])}"><span class="ic">{B.KIND_ICON.get(g, "")}</span>{e(GROUP_EN[g])}<small>{kn[g]} spots</small></button>' for g, _ in B.KIND_GROUP if kn.get(g))
    slide_ids = ("kegon", "juniko-aoike", "takachiho-kyo", "itsukushima", "mishakaike", "oirase", "nachi")
    slides = [(s, s["photos"][0]) for sid in slide_ids for s in spots if s["id"] == sid and s.get("photos")]
    bgs = "".join(f'<div class="bg{" on" if i == 0 else ""}" style="background-image:url(\'/{p["src"]}\')" data-nm="{e(name(s, T))} ({e(PREF_EN[s["pref"]])})" data-cr="{e(p.get("author", ""))} / {e(p.get("license", ""))}" data-url="{e(p.get("page", ""))}" data-href="spots/{s["id"]}/"></div>' for i, (s, p) in enumerate(slides))
    f0 = slides[0] if slides else None
    cards = "".join(card(s, T, "") for s in spots)
    plinks = "　".join(f'<a href="prefecture/{slug(PREF_EN[x])}/">{e(PREF_EN[x])} ({pref_n[x]})</a>' for x in prefs)
    tlinks = "　".join(f'<a href="type/{slug(GROUP_EN[g])}/">{e(GROUP_EN[g])} ({kn[g]})</a>' for g, _ in B.KIND_GROUP if kn.get(g))
    body = f"""<div class="hero-slide" id="hs">{bgs}<div class="in">
<span class="kick">Power spots of Japan · iyashiro-chi</span>
<h1>Find the place<br>that recharges you.</h1>
<p>Waterfalls, sacred mountains, giant rocks, lakes, forests and ancient shrines. {len(spots)} places across Japan where ki, the life energy of qigong, gathers. Search by type, by region, or by your lucky direction.</p>
<a class="ura" href="uranai/">🧭 Find your lucky-direction spot <small>free · birthday only</small></a><br>
<p style="margin:10px 0 0;font-size:14px"><a href="ki/" style="color:#fff">What is ki?</a>　<a href="trips/day-trips-from-tokyo/" style="color:#fff">Day trips from Tokyo</a>　<a href="trips/around-mount-fuji/" style="color:#fff">Around Mt. Fuji</a>　<a href="trips/kyoto-and-nara/" style="color:#fff">Kyoto &amp; Nara</a></p>
<a class="nmtag" id="hsnm" href="{"spots/" + f0[0]["id"] + "/" if f0 else "#"}" style="color:#fff;text-decoration:none">📍 {e(name(f0[0], T)) + " (" + e(PREF_EN[f0[0]["pref"]]) + ")" if f0 else ""}</a>
</div><div class="credit">Photo: <a id="hscr" href="{e(f0[1].get("page", "")) if f0 else "#"}" target="_blank" rel="noopener">{e(f0[1].get("author", "")) + " / " + e(f0[1].get("license", "")) if f0 else ""}</a> (Wikimedia Commons)</div></div>
{URANAI_FEAT}
<section class="about-box">
<h2>About this site</h2>
<p>A hand-picked guide to Japan's power spots, seen through ki. Iyashiro-chi is a word coined by the Showa-era researcher Kozo Narasaki for land where plants thrive and people feel at ease. We took places long called power spots, looked at them again in terms of how ki flows, and wrote for each one why it is a ki spot.</p>
<div class="pts">
<div style="--c:#1f78c8"><b>Carefully chosen</b>Waterfalls, mountains, sacred rocks, lakes, forests and shrines, each with a note on its ki.</div>
<div style="--c:#7a5aa6"><b>Right for you now</b>Nine Star Ki shows which spots lie in your lucky direction this month.</div>
<div style="--c:#3f8f3a"><b>Practical</b>Hours, fees, parking, Google Maps directions and photos for every spot.</div>
</div></section>
<div class="kinds-big" id="kb">{big}</div>
<div class="qbox"><input id="q" type="search" placeholder="Search by name (e.g. Lake Motosu, Kegon Falls)" autocomplete="off" enterkeyhint="search"></div>
<div class="nearbox"><button id="nearbtn" type="button">📍 Find spots near me</button><select id="nearpref"><option value="">or start from a prefecture</option>{"".join(f'<option value="{x}">{e(PREF_EN.get(x, x))}</option>' for x in B.PREF_ORDER)}</select><select id="nearr" style="display:none"><option value="30">Within 30 km</option><option value="50" selected>Within 50 km</option><option value="100">Within 100 km</option><option value="0">All of Japan</option></select><span class="note" id="nearmsg"></span></div><div id="nearlist"></div>
<div class="filters">
<div class="lab">Region</div><div class="chips">{rg}</div>
<div class="lab">Prefecture</div><div class="chips" id="prefs"><select id="prefsel" style="padding:7px 10px;border-radius:999px;border:1px solid var(--line);font-size:14px;font-family:inherit;background:#fff">{prefopts}</select>{pf}</div>
<div class="lab">Type</div><div class="chips">{kd}</div>
<div class="lab">Quality of ki</div><div class="chips">{ki}</div>
</div>
<p class="count"><b id="n">{len(spots)}</b> spots<button class="reset" id="reset" style="display:none">Clear all</button></p>
<div class="grid" id="grid">{cards}</div>
<p class="note" id="none" style="display:none">No spot matches this combination yet. Try removing one filter.</p>
<section class="blk" style="max-width:1100px;margin:24px auto;padding:0 16px"><h2>Power spots by prefecture</h2><p>{plinks}</p><h2>By type</h2><p>{tlinks}</p></section>
<script>
(function(){{const bs=[...document.querySelectorAll('#hs .bg')];if(bs.length<2)return;let i=0;
 setInterval(()=>{{bs[i].classList.remove('on');i=(i+1)%bs.length;const b=bs[i];b.classList.add('on');
  const nm=document.getElementById('hsnm');nm.textContent='📍 '+b.dataset.nm;nm.href=b.dataset.href;
  const cr=document.getElementById('hscr');cr.textContent=b.dataset.cr;cr.href=b.dataset.url}},6000)}})();
const sel={{}};const QO='眞國彌櫻氣澤瀧嶽寶廣齋邊濱佛黑圓藏淺髙',QN='真国弥桜気沢滝岳宝広斎辺浜仏黒円蔵浅高';const qn=x=>x.normalize('NFKC').toLowerCase().replace(/[眞國彌櫻氣澤瀧嶽寶廣齋邊濱佛黑圓藏淺髙]/g,c=>QN[QO.indexOf(c)]).replace(/\\s+/g,'').replace(/[\\u30a1-\\u30f6]/g,c=>String.fromCharCode(c.charCodeAt(0)-0x60));
document.getElementById('q').addEventListener('input',()=>apply());
function apply(){{ const q=qn(document.getElementById('q').value);
 document.querySelectorAll('#prefs .chip').forEach(p=>{{p.style.display=(sel.region&&p.dataset.r===sel.region)?'':'none'}});
 const ps=document.getElementById('prefsel');ps.style.display=sel.region?'none':'';ps.value=sel.region?'':(sel.pref||'');
 let n=0;document.querySelectorAll('#grid .card').forEach(c=>{{const f=JSON.parse(c.dataset.f);
  const ok=Object.entries(sel).every(([k,v])=>Array.isArray(f[k])?f[k].includes(v):f[k]===v)&&(!q||c.dataset.q.includes(q))&&nearOK(c);c.style.display=ok?'':'none';if(ok)n++}});
 document.getElementById('n').textContent=n;document.getElementById('none').style.display=n?'none':'';
 document.getElementById('reset').style.display=(Object.keys(sel).length||q)?'':'none'}}
document.querySelectorAll('.filters .chip').forEach(b=>b.addEventListener('click',()=>{{const k=b.dataset.k,v=b.dataset.v;
 if(sel[k]===v){{delete sel[k];b.classList.remove('on')}}else{{document.querySelectorAll('.chip[data-k="'+k+'"]').forEach(x=>x.classList.remove('on'));sel[k]=v;b.classList.add('on')}}
 if(k==='region'&&sel.pref){{const pc=document.querySelector('.chip[data-k="pref"].on');if(pc&&sel.region&&pc.dataset.r!==sel.region){{pc.classList.remove('on');delete sel.pref}}}}
 if(k==='region'&&!sel.region&&sel.pref){{document.querySelectorAll('.chip[data-k="pref"].on').forEach(x=>x.classList.remove('on'));delete sel.pref}}
 if(k==='pref'&&sel.pref){{const r=b.dataset.r;if(sel.region!==r){{document.querySelectorAll('.chip[data-k="region"]').forEach(x=>x.classList.toggle('on',x.dataset.v===r));sel.region=r}}}}
 apply()}}));
document.getElementById('prefsel').onchange=ev=>{{const v=ev.target.value;document.querySelectorAll('.filters .chip.on').forEach(x=>x.classList.remove('on'));for(const k in sel)delete sel[k];
 if(v){{sel.pref=v;document.querySelectorAll('.chip[data-k="pref"]').forEach(x=>x.classList.toggle('on',x.dataset.v===v))}}apply();ev.target.value=v}};
document.querySelectorAll('#kb button').forEach(b=>b.addEventListener('click',()=>{{
 const c=document.querySelector('.chip[data-k="kind"][data-v="'+b.dataset.kind+'"]');if(c)c.click();
 document.querySelectorAll('#kb button').forEach(x=>x.classList.toggle('on',x===b&&c&&c.classList.contains('on')));
 document.querySelector('.count').scrollIntoView({{behavior:'smooth',block:'start'}})}}));
const NT={{topf:'Nearest power spots from there',kmf:(f,n)=>'About '+n+' km from '+f,top:'Nearest power spots',km:n=>'About '+n+' km away',gm:'Directions in Google Maps',none:'Nothing in this range. Try a wider one.',ok:'Sorted by distance',ng:'Could not get your location this time (it depends on Wi-Fi or signal). You can pick a prefecture instead.',deny:'Location access is blocked. Allow it from the icon at the left of the address bar (Site settings → Location), then try again. On a Mac, also turn on Location Services for your browser in System Settings → Privacy &amp; Security.',retry:'Still trying to find your location…',frompref:'Sorted by distance from the prefectural capital',wait:'Finding your location…'}};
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
const CITY_LL={B.CITY_JSON};
function nearErr(err,m){{m.innerHTML=(err&&err.code===1)?NT.deny:NT.ng}}
document.getElementById('nearbtn').onclick=()=>{{const m=document.getElementById('nearmsg');
 if(!navigator.geolocation){{m.innerHTML=NT.ng;return}}m.textContent=NT.wait;
 const ok=p=>{{document.getElementById('nearpref').value='';nearFrom='';nearPref='';document.getElementById('nearr').style.visibility='';nearSet(p.coords.latitude,p.coords.longitude)}};
 navigator.geolocation.getCurrentPosition(ok,e1=>{{
  if(e1&&e1.code===1){{nearErr(e1,m);return}}
  m.textContent=NT.retry;navigator.geolocation.getCurrentPosition(ok,e2=>nearErr(e2,m),{{enableHighAccuracy:true,timeout:45000,maximumAge:0}})}},
  {{enableHighAccuracy:false,timeout:30000,maximumAge:600000}})}};
document.getElementById('nearpref').onchange=ev=>{{const v=ev.target.value;if(!v||!CITY_LL[v])return;
 nearFrom=ev.target.selectedOptions[0].textContent;nearPref=ev.target.selectedOptions[0].textContent;nearSet(CITY_LL[v][0],CITY_LL[v][1]);document.getElementById('nearr').style.visibility='hidden';document.getElementById('nearmsg').textContent=NT.frompref}};
document.getElementById('nearr').onchange=()=>{{apply();nearList()}};
document.getElementById('reset').onclick=()=>{{document.getElementById('q').value='';for(const k in sel)delete sel[k];document.querySelectorAll('.filters .chip.on').forEach(x=>x.classList.remove('on'));apply()}};
apply();
</script>"""
    return page(EN_NAME, body, path="", nav="top", depth=0,
                desc=f"A curated guide to {len(spots)} power spots in Japan: waterfalls, sacred mountains, giant rocks, lakes, forests and shrines, each explained through ki. With photos, hours, parking, Google Maps and a free Nine Star Ki lucky-direction finder.")


def large_badge(s: dict) -> str:
    cls, lab = LARGE_EN.get(s.get("large") or "", ("un", "Large vehicles: not yet checked"))
    return f'<span class="park {cls}">{lab}</span>'


def build_spot(s: dict, spots: list[dict], T: dict) -> str:
    t = T.get(s["id"]) or {}
    nm = name(s, T)
    pref = PREF_EN.get(s["pref"], s["pref"])
    kind = KIND_EN.get(s.get("kind", ""), s.get("kind", ""))
    story = "".join(f"<p>{e(p)}</p>" for p in t.get("story") or [])
    ki = "".join(f"<p>{e(p)}</p>" for p in t.get("ki") or [])
    health = f'<p class="note">{e(t["health"])}</p>' if t.get("health") else ""
    ph = s.get("photos") or []
    gallery = ""
    if ph:
        figs = "".join(f'<figure><a href="{e(x["page"] or "")}" target="_blank" rel="noopener"><img src="/{e(x["src"])}" alt="{e(nm)}" loading="lazy"></a><figcaption>{e(x["author"])} / {e(x["license"])}</figcaption></figure>' for x in ph)
        gallery = f'<section class="blk"><h2>Photos</h2><div class="gallery">{figs}</div><p class="note">Freely licensed photos from Wikimedia Commons. Tap a photo for the photographer and license.</p></section>'
    others = [x for x in spots if x["id"] != s["id"]]
    near = B.nearest(s, others, 4, 120)
    near_html = ""
    if near:
        lis = "".join(f'<li><a href="../{x["id"]}/"><b>{e(name(x, T))}</b></a>　<span class="note">{e(PREF_EN.get(x["pref"], ""))} · {e(KIND_EN.get(x.get("kind", ""), ""))} · about {d:.0f} km away</span></li>' for d, x in near)
        near_html = f'<section class="blk"><h2>Nearby power spots</h2><ul class="plain">{lis}</ul></section>'
    official = f'<a class="btn" href="{e(s["official"])}" target="_blank" rel="noopener">Official site</a>' if s.get("official") else ""
    wiki = f'<li><a href="https://ja.wikipedia.org/wiki/{urllib.parse.quote(s["jawiki"])}" target="_blank" rel="noopener">Wikipedia (Japanese): {e(s["jawiki"])}</a></li>' if s.get("jawiki") else ""
    src = "".join(f'<li><a href="{e(x["url"])}" rel="noopener" target="_blank">{e(x["title"])}</a> (Japanese)</li>' for x in s["sources"])
    tel = f'<dt>Phone</dt><dd><a href="{B.tel_href(s["tel"])}">+81 {e(s["tel"].lstrip("0"))}</a></dd>' if s.get("tel") else ""
    ld = {"@context": "https://schema.org", "@type": ["TouristAttraction", "PlaceOfWorship"] if s.get("kind") in ("神社", "寺", "御嶽") else "TouristAttraction",
          "name": nm, "alternateName": s["name"], "description": t.get("lead", ""), "url": f"{SITE_URL}/en/spots/{s['id']}/",
          "address": {"@type": "PostalAddress", "addressCountry": "JP", "addressRegion": pref},
          "geo": {"@type": "GeoCoordinates", "latitude": s["lat"], "longitude": s["lng"]}}
    og = ""
    if ph:
        ld["image"] = [B.abs_img(x["src"]) for x in ph[:3]]
        og = f'<meta property="og:image" content="{B.abs_img(ph[0]["src"])}"><meta name="twitter:card" content="summary_large_image">'
    head = og + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    body = f"""<div class="spot-hero" style="{B.ph_style(s)}"><div class="in">
<div class="yomi" style="margin-top:14px"><a href="../../prefecture/{slug(pref)}/" style="color:inherit">{e(pref)}</a> · <a href="../../type/{slug(GROUP_EN.get(B.kind_group(s.get('kind', '')), 'Other'))}/" style="color:inherit">{e(kind)}</a>　<span lang="ja">{e(s['name'])}</span></div>
<h1>{e(nm)}</h1>
<div class="lead">{e(t.get('lead') or '')}</div></div></div>
<div class="actions">
<a class="btn pri" href="{B.gmap_dir(s)}" target="_blank" rel="noopener">Directions (Google Maps)</a>
<a class="btn" href="{B.gmap_search(s)}" target="_blank" rel="noopener">View on Google Maps</a>
{official}</div>
<div class="cols" style="--c:{B.REGION_ACCENT.get(s['region'], '#a8432f')}"><div>
<section class="blk reason"><h2>Why this is a ki spot</h2>{ki}<p class="note">This is a reading through the lens of ki. How a place feels differs from person to person.</p></section>
<section class="blk ki-box"><h2>How to enjoy it</h2><p><b>Good for</b>　{e(t.get('suits') or '')}</p><p><b>How to spend your time</b>　{e(t.get('howto') or '')}</p>{health}</section>
{gallery}
<section class="blk"><h2>History and legend</h2>{story}</section>
<section class="blk"><h2>Map</h2><iframe class="gmap" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={s['lat']},{s['lng']}&z=15&output=embed&hl=en" title="Map of {e(nm)}"></iframe>
<p class="note"><a href="{B.gmap_search(s)}" target="_blank" rel="noopener">Open in the Google Maps app</a></p>
<div class="ja-box">Address in Japanese (show this to a taxi driver)<span class="ja" lang="ja">{e(s.get('address') or '')}　{e(s['name'])}</span></div></section>
<section class="blk"><h2>Getting there by car</h2><div>{large_badge(s)}</div><p><b>Parking</b>　{tr(s.get('parking_short') or s.get('parking'))}</p></section>
{near_html}
<section class="blk sources"><h2>Sources</h2><ul class="plain">{src}{wiki}</ul><p>Checked: {e(s.get('checked') or 'not yet')}. Hours and access can change, so please confirm on the official site before you go.</p></section>
</div>
<aside class="side"><dl>
<dt>Type</dt><dd>{e(kind)}</dd>
<dt>Hours</dt><dd>{tr(s.get('hours'))}</dd>
<dt>Admission</dt><dd>{tr(s.get('fee'))}</dd>
<dt>Parking</dt><dd>{large_badge(s)}<br>{tr(s.get('parking_short') or s.get('parking'))}</dd>
{tel}
<dt>Best time to visit</dt><dd>{e(t.get('best') or '')}</dd>
<dt>Prefecture</dt><dd>{e(pref)} ({e(REGION_EN.get(s['region'], ''))})</dd>
<dt>Quality of ki</dt><dd>{"".join(f'<span class="pill" style="background:#f3e6c8">{KI_EN.get(x, x)}</span>' for x in s["ki_tags"])}</dd>
</dl>
<a class="mienai" href="../../uranai/"><small>Free</small><br>Is this spot in your lucky direction? Check with Nine Star Ki</a>
</aside></div>"""
    return page(nm, body, path=f"spots/{s['id']}/", desc=f"{nm} ({pref}, Japan). {t.get('lead', '')}", depth=2, extra_head=head)


def build_uranai(spots: list[dict], T: dict) -> str:
    pts = [{"id": s["id"], "name": name(s, T), "pref": PREF_EN.get(s["pref"], s["pref"]), "lat": s["lat"], "lng": s["lng"],
            "ki": [KI_EN.get(x, x) for x in s["ki_tags"]]} for s in spots]
    js = (ROOT / "site" / "kyusei.js").read_text(encoding="utf-8")
    opts = "".join(f'<option value="{ja}">{en}</option>' for ja, en in PREF_EN.items())
    kis = "".join(f"<option>{v}</option>" for v in KI_EN.values())
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>Where to go now</h1>
<p>This uses Nine Star Ki (kyusei kigaku), a Japanese calendar tradition. From the stars of your birth year and month, it finds the directions that are lucky for you this month, then lists the power spots in those directions, nearest first. If you can't decide where to go, let the direction decide.</p></div>
<div class="form">
<label for="bd">Date of birth</label><input type="date" id="bd" value="1990-01-01">
<label for="from">Starting point</label>
<select id="from"><option value="geo">Use my current location</option><optgroup label="Prefecture (from its capital city)">{opts}</optgroup></select>
<label for="ki">What you are looking for (optional)</label>
<select id="ki"><option value="">Anything</option>{kis}</select>
<button class="btn pri" id="go" style="cursor:pointer">Find my spots</button>
<p class="note" style="margin-top:12px">Your birthday is calculated and saved on this device only, and is never sent anywhere.</p>
</div>
<div class="res" id="res"></div>
<div class="explain">
<div style="--c:#7a5aa6"><h3>What is Nine Star Ki?</h3><p>Nine stars, from 1 White Water to 9 Purple Fire, move around a direction chart each year and each month. Your birth-year star and birth-month star show which directions work well for you in a given month. It grew out of Japanese yin-yang calendar lore and was organized in its present form in the Taisho era.</p></div>
<div style="--c:#c0603a"><h3>Lucky directions</h3><p>Directions where a star compatible with yours is passing through. In old Japan, people chose their direction before a journey or a move, and even took detours to avoid bad ones. Directions to avoid, such as Five Yellow and Dark Sword, are shown too.</p></div>
<div style="--c:#2f8c84"><h3>What you get</h3><p>This month's direction chart for you, power spots in your lucky directions (those lucky for the whole year too come first), and auspicious days in the next 60 days. Choose a quality of ki to put matching spots first.</p></div>
</div>
<p class="note">People born near the start of a solar month may have a different star. Auspicious days are calculated estimates. This is a way to pick a destination, not a promise of results.</p>
<script>const SPOTS={json.dumps(pts, ensure_ascii=False)};</script>
<script>{js}</script>"""
    return page("Nine Star Ki calculator: your lucky direction this month", body, path="uranai/", nav="uranai", depth=1,
                desc="Enter your birthday and starting point to find Japanese power spots in your lucky direction this month, using Nine Star Ki (kyusei kigaku). Free, on your device.")


def build_map(spots: list[dict], T: dict) -> str:
    pts = [{"id": s["id"], "name": name(s, T), "pref": PREF_EN.get(s["pref"], ""), "lat": s["lat"], "lng": s["lng"],
            "img": (s.get("photos") or [{}])[0].get("src"), "g": B.gmap_search(s)} for s in spots]
    head = '<link rel="stylesheet" href="../../static/leaflet/leaflet.css"><script src="../../static/leaflet/leaflet.js"></script>'
    body = f"""<div class="hero" style="padding-bottom:16px"><h1>Map</h1><p>Tap a pin to open the spot. Use “Sort by distance” to find spots near you.</p></div>
<div id="map"></div>
<p><button class="btn" id="near" style="width:100%;margin-top:12px;cursor:pointer">Sort by distance from me</button></p>
<select id="mpref" style="width:100%;margin-top:8px;padding:10px;border-radius:10px;border:1px solid var(--line);font-size:15px"><option value="">No location? Pick a prefecture instead</option>{"".join(f'<option value="{x}">{e(PREF_EN.get(x, x))}</option>' for x in B.PREF_ORDER)}</select><p class="note" id="mmsg"></p><ol id="list" class="plain"></ol>
<p class="note">Map tiles: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a></p>
<script>
const P={json.dumps(pts, ensure_ascii=False)};
const m=L.map('map').setView([36.2,137.8],5);
L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'© OpenStreetMap contributors'}}).addTo(m);
P.forEach(p=>L.marker([p.lat,p.lng]).addTo(m).bindPopup((p.img?'<img src="/'+p.img+'" style="width:200px;height:120px;object-fit:cover;border-radius:6px"><br>':'')+'<b>'+p.name+'</b><br>'+p.pref+'<br><a href="../spots/'+p.id+'/">Details</a>　<a href="'+p.g+'" target="_blank">Google Maps</a>'));
function km(a,b,c,d){{const R=6371,r=Math.PI/180,x=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 2*R*Math.asin(Math.sqrt(x))}}
const CITY_LL={B.CITY_JSON};let meMk=null;
function sortFrom(la,ln){{const s=P.map(p=>({{...p,d:km(la,ln,p.lat,p.lng)}})).sort((a,b)=>a.d-b.d);
 document.getElementById('list').innerHTML=s.slice(0,40).map(p=>'<li><a href="../spots/'+p.id+'/">'+p.name+'</a> ('+p.pref+') about '+Math.round(p.d)+' km</li>').join('');
 m.setView([la,ln],8);if(meMk)m.removeLayer(meMk);meMk=L.circleMarker([la,ln],{{radius:8,color:'#a8432f'}}).addTo(m);
 document.getElementById('list').scrollIntoView({{behavior:'smooth',block:'start'}})}}
function mErr(err){{document.getElementById('mmsg').innerHTML=(err&&err.code===1)?'Location access is blocked. Allow it from the icon at the left of the address bar (Site settings → Location), then try again.':'Could not get your location this time. On a Mac, check that Location Services is on for your browser (System Settings → Privacy &amp; Security) and that Wi-Fi is on. You can also pick a prefecture below.'}}
document.getElementById('near').onclick=()=>{{const g=document.getElementById('mmsg');
 if(!navigator.geolocation){{mErr(null);return}}g.textContent='Finding your location…';
 const ok=pos=>{{g.textContent='';document.getElementById('mpref').value='';sortFrom(pos.coords.latitude,pos.coords.longitude)}};
 navigator.geolocation.getCurrentPosition(ok,e1=>{{if(e1&&e1.code===1){{mErr(e1);return}}
  g.textContent='Still trying to find your location…';navigator.geolocation.getCurrentPosition(ok,mErr,{{enableHighAccuracy:true,timeout:45000,maximumAge:0}})}},
  {{enableHighAccuracy:false,timeout:30000,maximumAge:600000}})}};
document.getElementById('mpref').onchange=ev=>{{const v=ev.target.value;if(!v||!CITY_LL[v])return;
 sortFrom(CITY_LL[v][0],CITY_LL[v][1]);document.getElementById('mmsg').textContent='Sorted by distance from the prefectural capital'}};
</script>"""
    return page("Map", body, path="map/", nav="map", depth=1, extra_head=head, desc="All power spots on a map of Japan.")


def build_about() -> str:
    body = """<div class="hero" style="padding-bottom:8px"><h1>About this site</h1></div>
<section class="blk"><h2>How we choose</h2><p>Not by popularity rankings or review counts, but by how ki flows. Four criteria:</p>
<ul class="plain"><li>Nature itself holds the power: waterfalls, mountains, rocks, lakes, springs, giant trees. Where there is a shrine, nature is its object of worship or the root of its faith.</li>
<li>Legends rooted in the land, such as dragons, water or the myth of the Heavenly Rock Cave, have been handed down for a long time.</li>
<li>There are times or corners where you can stand quietly without crowds.</li>
<li>You can get there, or park nearby and walk.</li></ul></section>
<section class="blk"><h2>What is ki?</h2><p>(<a href="../ki/">More on ki, with a one-minute practice</a>) Ki (気, qi in Chinese) is the life energy that qigong works with. Our ki readings come from Modern New Qigong, rooted in the Liang Yinquan method. We call places where ki feels clear, full, calm, rising or flowing “ki spots”.</p>
<p>Iyashiro-chi is a word used by the researcher Kozo Narasaki for land where people and crops thrive. What you feel at a place really does vary from person to person, and even for one person it changes with the day. Read our notes as a guide for choosing where to go.</p></section>
<section class="blk"><h2>Visiting shrines and temples</h2><ul class="plain">
<li>Bow once at the torii gate before entering, and walk along the side of the path; the center is said to be for the gods.</li>
<li>Rinse your hands and mouth at the water basin (temizuya) if there is one.</li>
<li>At a shrine: offer a coin, bow twice, clap twice, pray, then bow once more. At a temple, do not clap.</li>
<li>Do not photograph where it is forbidden. Do not touch sacred trees, rope-marked rocks or stone piles.</li>
<li>Goshuin (temple and shrine seals) are a record of worship, not a souvenir stamp.</li></ul></section>
<section class="blk"><h2>Getting around</h2><p>Many of these places are in the mountains and are easiest by car. An International Driving Permit lets you rent a car in Japan. For each spot we show parking, and whether large vehicles such as campervans fit. Hours and fees are translated from Japanese sources; please confirm on the official site before you go.</p></section>
<section class="blk"><h2>Who runs this site</h2><p>The Power Spot Meguri editorial team (パワースポットめぐり編集部). Ki readings are provided with the help of Juri Munakata (HULALI), a sendo qigong practitioner. The original site is in Japanese: <a href="../../">パワースポットめぐり</a>.</p></section>"""
    return page("About", body, path="about/", nav="about", depth=1, desc="How Power Spot Meguri chooses Japan's power spots, what ki is, and shrine etiquette for visitors.")


def build_feed(spots: list[dict], T: dict) -> str:
    """英語の写真つきフィード（Pinterest の英語ボード用）"""
    from email.utils import formatdate
    import datetime as dt
    items = []
    for s in [x for x in spots if x.get("photos")][:150]:
        t = T.get(s["id"]) or {}
        u = f"{SITE_URL}/en/spots/{s['id']}/"
        ph = s["photos"][0]
        src = B.abs_img(ph["src"])
        desc = f"{t.get('lead', '')} ({PREF_EN.get(s['pref'], '')}, Japan) Photo: {ph.get('author', '')} / {ph.get('license', '')} (Wikimedia Commons)"
        items.append(f"<item><title>{e(name(s, T))} | Power spot in {e(PREF_EN.get(s['pref'], ''))}, Japan</title><link>{u}</link><guid isPermaLink=\"true\">{u}</guid>"
                     f"<pubDate>{formatdate(dt.datetime(2026, 12, 10, tzinfo=dt.timezone.utc).timestamp())}</pubDate><description>{e(desc)}</description>"
                     f'<enclosure url="{e(src)}" type="image/jpeg" length="0"/><media:content url="{e(src)}" medium="image"/></item>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>'
            f"<title>{EN_NAME} | {EN_TAG}</title><link>{SITE_URL}/en/</link><description>{e(EN_TAG)}</description><language>en</language>"
            + "".join(items) + "</channel></rss>\n")


def slug(x: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-")


def build_list(title: str, intro: str, ss: list[dict], T: dict, path: str, ja_path: str, desc: str, links: str) -> str:
    cards = "".join(card(s, T, "../../") for s in ss)
    body = f"""<section class="blk" style="max-width:1100px;margin:24px auto;padding:0 16px">
<p class="note"><a href="../../">All power spots</a></p>
<h1>{e(title)}</h1><p>{e(intro)}</p></section>
<div class="grid">{cards}</div>
<section class="blk" style="max-width:1100px;margin:24px auto;padding:0 16px">{links}</section>"""
    return page(title, body, path=path, ja_path=ja_path, desc=desc, depth=2)


def build_lists(spots: list[dict], T: dict, w) -> list[str]:
    urls = []
    prefs = sorted({s["pref"] for s in spots}, key=lambda x: B.PREF_ORDER.index(x) if x in B.PREF_ORDER else 99)
    groups = [g for g, _ in B.KIND_GROUP if any(B.kind_group(s.get("kind", "")) == g for s in spots)]
    plinks = "<h2>Power spots by prefecture</h2><p>" + "　".join(f'<a href="../../prefecture/{slug(PREF_EN[x])}/">{e(PREF_EN[x])}</a>' for x in prefs) + "</p>"
    tlinks = "<h2>By type</h2><p>" + "　".join(f'<a href="../../type/{slug(GROUP_EN[g])}/">{e(GROUP_EN[g])}</a>' for g in groups) + "</p>"
    for x in prefs:
        ss = [s for s in spots if s["pref"] == x]
        en = PREF_EN[x]
        kinds = sorted({GROUP_EN[B.kind_group(s.get("kind", ""))].lower() for s in ss})
        path = f"prefecture/{slug(en)}/"
        w(f"en/{path}index.html", build_list(
            f"Power spots in {en}, Japan ({len(ss)})",
            f"{len(ss)} hand-picked power spots in {en} ({REGION_EN.get(ss[0]['region'], '')}): {', '.join(kinds)}. Each one comes with a note on why ki gathers there, plus hours, parking and Google Maps directions.",
            ss, T, path, f"pref/{x}/",
            f"Power spots in {en}, Japan: {', '.join(name(s, T) for s in ss[:6])}. Why each place is a ki spot, with hours, parking and directions.",
            tlinks + plinks))
        urls.append(f"en/{path}")
    for g in groups:
        ss = [s for s in spots if B.kind_group(s.get("kind", "")) == g]
        en = GROUP_EN[g]
        path = f"type/{slug(en)}/"
        w(f"en/{path}index.html", build_list(
            f"{en} of Japan: {len(ss)} power spots",
            f"{len(ss)} {en.lower()} across Japan where ki gathers, from Hokkaido to Okinawa. Each one comes with a note on its ki, plus hours, parking and directions.",
            ss, T, path, f"kind/{g}/",
            f"{len(ss)} power spots in Japan: {en.lower()}. {', '.join(name(s, T) for s in ss[:5])} and more, each explained through ki.",
            plinks + tlinks))
        urls.append(f"en/{path}")
    return urls


TRIPS = [
    ("day-trips-from-tokyo", "Power spots for a day trip from Tokyo", "Tokyo Station", 35.6812, 139.7671, 150,
     "Power spots within about 150 km of Tokyo Station, nearest first: shrines in deep cedar forests, waterfalls, sacred mountains and lakes. Many can be reached by train and bus in a day; some in the mountains are easier by car, so check “How to visit” on each page."),
    ("around-mount-fuji", "Power spots around Mt. Fuji", "the summit of Mt. Fuji", 35.3606, 138.7274, 40,
     "Lakes, springs, lava caves, waterfalls and the shrines that have worshipped Mt. Fuji for centuries, all within about 40 km of the summit. Several are part of the Fujisan World Heritage site."),
    ("kyoto-and-nara", "Power spots near Kyoto and Nara", "Kyoto Station", 34.9858, 135.7588, 70,
     "Ancient shrines, sacred mountains and waterfalls within about 70 km of Kyoto Station, including the Nara basin and Lake Biwa. A good add-on to a Kyoto stay, away from the busiest temples."),
]


def build_trips(spots: list[dict], T: dict, w) -> list[str]:
    urls = []
    links = "<h2>More ways to explore</h2><p>" + "　".join(f'<a href="../../trips/{sl}/">{e(t)}</a>' for sl, t, *_ in TRIPS) + '　<a href="../../ki/">What is ki?</a></p>'
    for sl, title, frm, la, ln, r, intro in TRIPS:
        ss = sorted(((B.km(la, ln, x["lat"], x["lng"]) if hasattr(B, "km") else _km(la, ln, x["lat"], x["lng"]), x) for x in spots), key=lambda t: t[0])
        ss = [x for d, x in ss if d <= r]
        dist = {x["id"]: _km(la, ln, x["lat"], x["lng"]) for x in ss}
        cards = "".join(card(x, T, "../../").replace('<div class="tags">', f'<div class="note" style="margin:6px 0 0">About {round(dist[x["id"]])} km from {e(frm)} (straight line)</div><div class="tags">', 1) for x in ss)
        body = f"""<section class="blk" style="max-width:1100px;margin:24px auto;padding:0 16px">
<p class="note"><a href="../../">All power spots</a></p>
<h1>{e(title)} ({len(ss)})</h1><p>{e(intro)}</p></section>
<div class="grid">{cards}</div>
<section class="blk" style="max-width:1100px;margin:24px auto;padding:0 16px">{links}</section>"""
        path = f"trips/{sl}/"
        w(f"en/{path}index.html", page(f"{title} ({len(ss)})", body, path=path, ja_path="", depth=2,
                                    desc=f"{intro} {', '.join(name(x, T) for x in ss[:5])} and more."))
        urls.append(f"en/{path}")
    return urls


def _km(a, b, c, d):
    import math
    r = math.radians
    x = math.sin(r(c - a) / 2) ** 2 + math.cos(r(a)) * math.cos(r(c)) * math.sin(r(d - b) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))


def build_ki() -> str:
    body = """<div class="hero" style="padding-bottom:8px"><h1>What is ki?</h1><p>The energy you may know from anime is an old idea, and people in Japan still train with it today.</p></div>
<section class="blk"><h2>Ki in everyday Japanese</h2><p>Ki (気, qi in Chinese) is one of the most common words in Japanese. Genki means healthy, literally “original ki”. Ki ga au, “our ki match”, means two people get along. Long before it became a power-up in anime and games, ki was a way of talking about life, mood and the air of a place.</p>
<p>Qigong is the practice of working with ki through breath, posture and attention. It comes from China and has been practiced in Japan for generations. In anime, ki is fired as a beam. In real qigong, nothing flies across the room: you learn to notice it, settle it and let it move.</p></section>
<section class="blk"><h2>Why places matter</h2><p>In Japan, waterfalls, giant rocks, old forests and mountain lakes have been treated as sacred for a very long time, often with a shrine built beside them. On this site we look at each place through ki: where water falls and keeps moving, where hard rock rises out of the ground, where a forest closes around you and sound drops away. For every spot we write “why ki gathers here” in plain words.</p>
<p>What you feel at a place differs from person to person, and changes with the day and your own state. Treat our notes as a way of choosing where to go, not as a promise.</p></section>
<section class="blk"><h2>Try it: one minute, two hands</h2><ol>
<li>Stand or sit with your back straight. Let your shoulders drop.</li>
<li>Rub your palms together for ten seconds.</li>
<li>Hold them facing each other, a few centimeters apart. Breathe slowly through your nose.</li>
<li>Move them slowly apart and back together, as if holding a soft ball.</li>
<li>Notice whatever is there: warmth, tingling, a slight push, or nothing yet. All of these are fine.</li>
</ol><p>Do it once at home, then again beside a waterfall or under a giant cedar, and compare.</p></section>
<section class="blk"><h2>Where to go next</h2><p><a href="../">Browse all power spots</a>　<a href="../trips/day-trips-from-tokyo/">Day trips from Tokyo</a>　<a href="../trips/around-mount-fuji/">Around Mt. Fuji</a>　<a href="../trips/kyoto-and-nara/">Kyoto and Nara</a>　<a href="../uranai/">Find your lucky direction</a></p>
<p class="note">Our ki readings come from Modern New Qigong, rooted in the Liang Yinquan method, with the help of Juri Munakata (HULALI). <a href="../about/">About this site</a></p></section>"""
    return page("What is ki? The real energy behind the anime idea", body, path="ki/", ja_path="about/", depth=1,
                desc="Ki (qi) is the life energy qigong works with, and the idea behind the ki you may know from anime. What it means in everyday Japanese, why some places feel special, and a one-minute practice you can try.")


def build(spots: list[dict], w) -> list[str]:
    global PR
    T = load_en()
    PR = load_practical()
    w("en/index.html", build_index(spots, T))
    for s in spots:
        w(f"en/spots/{s['id']}/index.html", build_spot(s, spots, T))
    w("en/uranai/index.html", build_uranai(spots, T))
    w("en/map/index.html", build_map(spots, T))
    w("en/about/index.html", build_about())
    w("en/pins.xml", build_feed(spots, T))
    lists = build_lists(spots, T, w) + build_trips(spots, T, w)
    w("en/ki/index.html", build_ki())
    lists.append("en/ki/")
    return lists + ["en/", "en/map/", "en/uranai/", "en/about/"] + [f"en/spots/{s['id']}/" for s in spots]
