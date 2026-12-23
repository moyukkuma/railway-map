#!/usr/bin/env python3
"""src/osm-countries.json にある国のうち、まだ取り込んでいないものをダウンロードして osm2src.py にかける。
環境変数 REFRESH に国idを入れると、その国は取り込み直す。"""
import json,os,subprocess,sys,tempfile,urllib.request
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=json.load(open(R+'/src/osm-countries.json'));re_=os.environ.get('REFRESH','').strip()
if re_ and re_ not in C and not (os.path.exists(R+'/src/osm-freight.json') and re_ in json.load(open(R+'/src/osm-freight.json'))): sys.exit('osm-countries.json に無い国です: '+re_)
for i,c in C.items():
    if os.path.exists(f'{R}/src/regions/{i}.osm.json') and i!=re_: continue
    if not c['url'].startswith('https://download.geofabrik.de/'): sys.exit('ダウンロード元は download.geofabrik.de だけにしてください')
    with tempfile.TemporaryDirectory() as t:
        print('ダウンロード:',c['url'],flush=True)
        q=urllib.request.Request(c['url'],headers={'User-Agent':'railway-map import (github.com/moyukkuma/railway-map)'})
        with urllib.request.urlopen(q,timeout=120) as r,open(t+'/a.osm.pbf','wb') as f:
            while b:=r.read(1<<20): f.write(b)
        subprocess.run([sys.executable,R+'/tools/osm2src.py',t+'/a.osm.pbf','--id',i,'--name',c['name'],*(['--trunk-only'] if c.get('trunkOnly') else [])],check=True)

F=json.load(open(R+'/src/osm-freight.json')) if os.path.exists(R+'/src/osm-freight.json') else {}
for i,c in F.items():
    if os.path.exists(f'{R}/src/freight/{i}.json') and os.environ.get('REFRESH','').strip()!=i: continue
    with tempfile.TemporaryDirectory() as t:
        fs=[]
        for n,u in enumerate(c['urls']):
            if not u.startswith('https://download.geofabrik.de/'): sys.exit('ダウンロード元は download.geofabrik.de だけにしてください')
            print('ダウンロード:',u,flush=True);p=f'{t}/{n}.osm.pbf'
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'railway-map import (github.com/moyukkuma/railway-map)'}),timeout=120) as r,open(p,'wb') as f:
                while b:=r.read(1<<20): f.write(b)
            fs.append(p)
        subprocess.run([sys.executable,R+'/tools/osm_freight.py',i,*fs],check=True)
