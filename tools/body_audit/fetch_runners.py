import json,sys,urllib.request,concurrent.futures as cf
d=[]
for pg in range(1,8):
    r=json.load(urllib.request.urlopen(f'https://api.figshare.com/v2/articles/4543435/files?page={pg}&page_size=100',timeout=30)); d+=r
    if len(r)<100: break
w=[f for f in d if 'processed' in f['name'].lower() or 'RBDSinfo' in f['name']]
print(len(d),len(w),[f['name'] for f in w][:4])
def g(f):
    open(sys.argv[1]+'/'+f['name'],'wb').write(urllib.request.urlopen(f['download_url'],timeout=60).read())
with cf.ThreadPoolExecutor(6) as p: list(p.map(g,w))
