import json,time,urllib.request,urllib.parse,os,subprocess
UA='railway-map import (github.com/moyukkuma/railway-map)'
SRV=['https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter']
def ask(q,n=4):
    for i in range(n):
        for s in SRV:
            try:
                b=urllib.request.urlopen(urllib.request.Request(s,urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':UA}),timeout=280).read()
                if b'runtime error' in b[-3000:]: raise Exception('runtime error')
                return b
            except Exception as e: print('  再試行',s[8:30],str(e)[:90],flush=True)
        time.sleep(15*(i+1))
# まだ地図にない国・属領
C='AD AG AI AN AS AW AX BI BL BM BN BQ BS BV CC CF CK CV CW CX DM EH FJ FK FM FO GD GG GI GM GP GQ GS GU GW HM HT IO JE KI KM KY LC LI MC MF MH MP MQ MS MT MV NC NF NR NU PF PG PM PN PW RW SB SC SH SM ST SX SZ TC TD TF TK TL TO TV UM VA VC VG VI VU WF WS YE YT AQ'.split()
K='railway|abandoned:railway|disused:railway|razed:railway|demolished:railway|historic:railway|proposed:railway|construction:railway|planned:railway'.split('|')
R={}
for c in C:
    sel=''.join(f'nwr["{k}"](area.a);' for k in K)+'nwr["historic"~"^(railway|railway_station)$"](area.a);nwr["public_transport"~"^(station|stop_position)$"]["train"="yes"](area.a);rel(area.a)["route"~"^(railway|tracks|train|tram|light_rail|subway|monorail|funicular)$"];'
    b=ask(f'[out:xml][timeout:250];area["ISO3166-1"="{c}"]->.a;({sel});(._;>;);out meta;')
    if b is None: R[c]='失敗';print(c,'失敗',flush=True);continue
    n=b.count(b'<way ');R[c]=n;print(c,'way',n,len(b),flush=True)
    if n:
        a=ask(f'[out:xml][timeout:250];rel["ISO3166-1"="{c}"]["boundary"="administrative"];(._;>;);out meta;') or b'<osm version="0.6"/>'
        open('a.osm','wb').write(b);open('b.osm','wb').write(a)
        subprocess.run('osmium sort -O a.osm -o a.pbf -f pbf; osmium sort -O b.osm -o b.pbf -f pbf; osmium merge -O a.pbf b.pbf -o extract/isl-%s.osm.pbf'%c,shell=True)
        p=ask(f'[out:xml][timeout:200];area["ISO3166-1"="{c}"]->.a;node["place"~"^(city|town|village|municipality|suburb)$"](area.a);out;')
        if p: open('p.osm','wb').write(p);subprocess.run('osmium sort -O p.osm -o extract/isl-%s-place.osm.pbf'%c,shell=True)
    time.sleep(4)
json.dump(R,open('extract/isl.json','w'));print(R)
