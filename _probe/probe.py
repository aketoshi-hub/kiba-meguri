import json, urllib.request, urllib.parse, time, sys
UA={'User-Agent':'michi-camp-probe/0.1 (research)'}
out={}
def get(url,data=None,timeout=180):
    req=urllib.request.Request(url,data=data,headers=UA)
    with urllib.request.urlopen(req,timeout=timeout) as r: return r.status, r.read()
def ovp(q):
    s,b=get('https://overpass-api.de/api/interpreter',urllib.parse.urlencode({'data':q}).encode())
    return json.loads(b)
try:
    j=ovp('[out:json][timeout:170];area["ISO3166-1"="JP"]->.a;(nwr["name"~"^道の駅"](area.a););out tags center;')
    els=j['elements']; out['osm_michi']=len(els)
    keys={}
    for e in els:
        for k in e.get('tags',{}): keys[k]=keys.get(k,0)+1
    out['osm_michi_keys']=sorted(keys.items(),key=lambda x:-x[1])[:60]
    json.dump(els,open('_probe/osm_michi.json','w'),ensure_ascii=False)
except Exception as ex: out['osm_michi_err']=repr(ex)
time.sleep(5)
try:
    j=ovp('[out:json][timeout:170];area["ISO3166-1"="JP"]->.a;(nwr["tourism"="caravan_site"](area.a);nwr["name"~"RVパーク"](area.a););out tags center;')
    out['osm_rv']=len(j['elements']); json.dump(j['elements'],open('_probe/osm_rv.json','w'),ensure_ascii=False)
except Exception as ex: out['osm_rv_err']=repr(ex)
try:
    q='SELECT ?s ?sLabel ?coord ?img WHERE { ?s wdt:P31 wd:Q1058622 . OPTIONAL{?s wdt:P625 ?coord} OPTIONAL{?s wdt:P18 ?img} SERVICE wikibase:label { bd:serviceParam wikibase:language "ja". } }'
    s,b=get('https://query.wikidata.org/sparql?format=json&query='+urllib.parse.quote(q))
    rows=json.loads(b)['results']['bindings']; out['wd_michi']=len(rows); out['wd_img']=sum(1 for r in rows if 'img' in r)
    json.dump(rows,open('_probe/wd_michi.json','w'),ensure_ascii=False)
except Exception as ex: out['wd_err']=repr(ex)
for u in ['https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P35.html','https://www.michi-no-eki.jp/stations/search','https://www.rvpark.jp/','https://www.kurumatabi.com/','https://ja.wikipedia.org/wiki/%E9%81%93%E3%81%AE%E9%A7%85%E4%B8%80%E8%A6%A7']:
    try:
        s,b=get(u,timeout=60); out[u]=[s,len(b)]
        open('_probe/'+urllib.parse.quote(u,safe='')[:80]+'.html','wb').write(b)
    except Exception as ex: out[u]=repr(ex)
json.dump(out,open('_probe/result.json','w'),ensure_ascii=False,indent=1)
