import json, urllib.request, urllib.parse, time, re, os
UA={'User-Agent':'Mozilla/5.0 (compatible; michi-camp-research/0.1)'}
os.makedirs('_probe/p2',exist_ok=True)
out={}
def get(url,timeout=90):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=timeout) as r: return r.status, r.read()
def save(name,u):
    try:
        s,b=get(u); open('_probe/p2/'+name,'wb').write(b); out[name]=[u,s,len(b)]
    except Exception as ex: out[name]=[u,repr(ex)]
    time.sleep(2)
save('pref13.html','https://www.michi-no-eki.jp/stations/search/13/all/all')
save('pref22.html','https://www.michi-no-eki.jp/stations/search/22/all/all')
save('terms.html','https://www.michi-no-eki.jp/about/terms')
save('mne_link.html','https://www.michi-no-eki.jp/link')
# find a station link
try:
    t=open('_probe/p2/pref13.html',encoding='utf-8').read()
    links=sorted(set(re.findall(r'href="(/stations/views/\d+)"',t)))
    out['station_links']=links[:20]
    if links: save('station1.html','https://www.michi-no-eki.jp'+links[0])
    t=open('_probe/p2/pref22.html',encoding='utf-8').read()
    links=sorted(set(re.findall(r'href="(/stations/views/\d+)"',t)))
    out['station_links22']=len(links)
    if links: save('station2.html','https://www.michi-no-eki.jp'+links[3])
except Exception as ex: out['link_err']=repr(ex)
save('rvpark_top.html','https://rv-park.jp/')
save('rvpark_list.html','https://rv-park.jp/search/')
try:
    t=open('_probe/p2/rvpark_top.html',encoding='utf-8',errors='ignore').read()
    out['rv_links']=sorted(set(re.findall(r'href="([^"]+)"',t)))[:150]
except Exception as ex: out['rv_err']=repr(ex)
save('P35.zip','https://nlftp.mlit.go.jp/ksj/gml/data/P35/P35-18/P35-18_GML.zip')
save('wd_q.json','https://www.wikidata.org/wiki/Special:EntityData/Q11376181.json')
q='[out:json][timeout:120];(nwr["amenity"~"restaurant|cafe|fast_food"](around:3000,35.6017,139.0640);nwr["amenity"="public_bath"](around:15000,35.6017,139.0640);nwr["natural"="hot_spring"](around:15000,35.6017,139.0640);nwr["leisure"~"dog_park|park"](around:5000,35.6017,139.0640);nwr["tourism"~"attraction|viewpoint|museum"](around:10000,35.6017,139.0640););out tags center;'
try:
    req=urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers=UA)
    b=urllib.request.urlopen(req,timeout=150).read(); open('_probe/p2/ovp_sample.json','wb').write(b); out['ovp']=len(b)
except Exception as ex: out['ovp_err']=repr(ex)
json.dump(out,open('_probe/p2/result.json','w'),ensure_ascii=False,indent=1)
