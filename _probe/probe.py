import json, urllib.request, urllib.parse, time, re, os
UA={'User-Agent':'Mozilla/5.0 (compatible; michi-camp-research/0.1)'}
os.makedirs('_probe/p3',exist_ok=True)
out={}
def get(url,timeout=90):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=timeout) as r: return r.status, r.read()
def save(name,u):
    try:
        s,b=get(u); open('_probe/p3/'+name,'wb').write(b); out[name]=[u,s,len(b)]
    except Exception as ex: out[name]=[u,repr(ex)]
    time.sleep(2)
save('term.html','https://www.michi-no-eki.jp/about/term')
save('rv_terms.html','https://rv-park.jp/terms/')
save('jrva_rvpark.html','https://www.jrva.com/activity/rvpark/')
save('ls_map.html','https://www.locationsmart.org/map.html?id=collabo/kurumatabi/all')
save('rv_robots.txt','https://rv-park.jp/robots.txt')
save('rv_sitemap.xml','https://rv-park.jp/sitemap.xml')
save('mne_robots.txt','https://www.michi-no-eki.jp/robots.txt')
save('kt_park.html','https://www.kurumatabi.com/park/rvpark/1850.html')
save('kt_robots.txt','https://www.kurumatabi.com/robots.txt')
json.dump(out,open('_probe/p3/result.json','w'),ensure_ascii=False,indent=1)
