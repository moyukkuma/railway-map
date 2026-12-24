#!/usr/bin/env python3
"""src/osm-countries.json にある国のうち、まだ取り込んでいないものをダウンロードして osm2src.py にかける。
環境変数 REFRESH に国idを入れると、その国は取り込み直す。"""
import json,os,subprocess,sys,tempfile
def get(u,p):
    if not u.startswith('https://download.geofabrik.de/'): sys.exit('ダウンロード元は download.geofabrik.de だけにしてください')
    print('ダウンロード:',u,flush=True)
    subprocess.run(['curl','-4','-fsSL','--retry','6','--retry-delay','15','--retry-all-errors','-A','railway-map import (github.com/moyukkuma/railway-map)','-o',p,u],check=True)
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=json.load(open(R+'/src/osm-countries.json'));re_=os.environ.get('REFRESH','').strip()
if re_ and re_ not in C and not (os.path.exists(R+'/src/osm-freight.json') and re_ in json.load(open(R+'/src/osm-freight.json'))): sys.exit('osm-countries.json に無い国です: '+re_)
CACHE=tempfile.mkdtemp()
for i,c in C.items():
    if os.path.exists(f'{R}/src/regions/{i}.osm.json') and i!=re_: continue
    f=os.path.join(CACHE,c['url'].rsplit('/',1)[1])   # 同じ切り出しを何度もダウンロードしない
    if not os.path.exists(f): get(c['url'],f)
    subprocess.run([sys.executable,R+'/tools/osm2src.py',f,'--id',i,'--name',c['name'],*(['--trunk-only'] if c.get('trunkOnly') else []),*(['--spurs'] if c.get('spurs') else []),*(['--area-stations'] if c.get('areaStations') else []),*(['--routes'] if c.get('routes') else []),*(['--split-operator'] if c.get('splitOperator') else []),*(['--area',c['area']] if c.get('area') else [])],check=True)

F=json.load(open(R+'/src/osm-freight.json')) if os.path.exists(R+'/src/osm-freight.json') else {}
for i,c in F.items():
    if os.path.exists(f'{R}/src/freight/{i}.json') and os.environ.get('REFRESH','').strip()!=i: continue
    with tempfile.TemporaryDirectory() as t:
        fs=[]
        for n,u in enumerate(c['urls']):
            p=f'{t}/{n}.osm.pbf';get(u,p)
            fs.append(p)
        subprocess.run([sys.executable,R+'/tools/osm_freight.py',i,*fs],check=True)
