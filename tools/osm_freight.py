#!/usr/bin/env python3
"""旅客線のデータを別に持っている国（日本・台湾）で、OpenStreetMap から貨物線の候補を取り出す。
候補＝貨物と登録・命名されている線と、すでにある路線から離れている線。結果は src/freight/<id>.json（ODbL）。
使い方: python3 tools/osm_freight.py jp a.osm.pbf b.osm.pbf ...   設定は src/osm-freight.json"""
import sys,os,json,re,glob,subprocess,shutil,math
import osmium
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));cid=sys.argv[1];cfg=json.load(open(R+'/src/osm-freight.json'))[cid]
KEY=re.compile('貨物|貨運|臨海|臨港|専用|專用|埠頭|ふ頭|支線|港線|工場|製鉄|鉱|礦|石炭|セメント|水泥|側線|側線|基地|米軍|陸軍|自衛隊|発電|電廠|石油|油槽')
LIFE={'disused':'abolished','abandoned':'abolished','razed':'abolished','demolished':'abolished'}
old=[]
for r in cfg['against']:
    for f in glob.glob(f'{R}/src/regions/{r}.*.json'):
        for L in json.load(open(f)):
            for p in L['paths']:
                if p['status'] not in('planned','unbuilt','construction') and len(p['coords'])>1 and not p.get('approx'): old.append(LineString(p['coords']))
T=STRtree(old)
def near(cs):
    """線のうち、すでにある路線の約60m以内にある割合"""
    g=LineString(cs);n=max(2,min(30,int(g.length/.0005)));k=0
    for i in range(n+1):
        p=g.interpolate(i/n,normalized=True);k+=any(old[j].distance(p)<.0006 for j in T.query(p.buffer(.0006)))
    return round(k/(n+1),2)
seen=set();W=[];S=[]
for f in sys.argv[2:]:
    if shutil.which('osmium'):   # 鉄道だけに絞って軽くする
        g=f+'.rail.pbf';subprocess.run(['osmium','tags-filter','-O','-o',g,f,'nw/railway','nw/disused:railway','nw/abandoned:railway','nw/razed:railway','r/route=railway,tracks'],check=True);f=g
    rel={}
    for o in osmium.FileProcessor(f,osmium.osm.RELATION):
        t=dict(o.tags)
        if t.get('route') in('railway','tracks') and (t.get('name:ja') or t.get('name')):
            for m in o.members:
                if m.type=='w': rel.setdefault(m.ref,[]).append(t.get('name:ja') or t['name'])
    for o in osmium.FileProcessor(f,osmium.osm.NODE|osmium.osm.WAY).with_locations():
        t=dict(o.tags)
        if o.is_node():
            r=t.get('railway');k=next((t[x+':railway'] for x in LIFE if t.get(x+':railway')),None)
            if (r in('station','halt','yard','freight_station') or k in('station','halt')) and t.get('name') and ('n',o.id) not in seen:
                seen.add(('n',o.id));S.append([round(o.location.lon,5),round(o.location.lat,5),t.get('name:ja') or t['name'],1 if k and not r else 0,r or k,t.get('name:ja-Hira') or t.get('name:ja_kana') or ''])
            continue
        r=t.get('railway');st='active'
        if r in LIFE: st=LIFE[r];r=t.get(r+':railway') or t.get(r) or 'rail'
        elif r is None:
            x=next((x for x in LIFE if t.get(x+':railway')),None)
            if x: st='abolished';r=t[x+':railway']
        if r in('yes',): r='rail'
        if r not in('rail','narrow_gauge') or o.id in seen or t.get('service') in('yard','siding','crossover'): continue
        seen.add(o.id);cs=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
        if len(cs)<2: continue
        nm=(t.get('name:ja') or t.get('name') or '') if not(st=='abolished' and t.get('highway')) else '';rn=rel.get(o.id,[]);op=t.get('operator:ja') or t.get('operator') or ''
        tag=t.get('usage') in('freight','industrial','military') or t.get('railway:traffic_mode')=='freight' or bool(KEY.search(' '.join([nm,op,*rn])))
        q=near(cs)
        if tag or q<.4: W.append(dict(n=nm,r=rn[:3],op=op,u=t.get('usage',''),m=t.get('railway:traffic_mode',''),sv=t.get('service',''),g=t.get('gauge',''),t=r,s=st,q=q,c=[[round(x,5),round(y,5)] for x,y in LineString(cs).simplify(.00003).coords]))
os.makedirs(R+'/src/freight',exist_ok=True);p=f'{R}/src/freight/{cid}.json';json.dump(dict(ways=W,stations=S),open(p,'w'),ensure_ascii=False,separators=(',',':'))
print(cid,len(W),'本',len(S),'駅',round(os.path.getsize(p)/1e6,1),'MB')
