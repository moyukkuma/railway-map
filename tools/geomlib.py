"""線をつなぐ処理。build.py と track_info.py が同じ線を扱えるように、ここに置く"""
import collections,hashlib,json
from shapely.geometry import LineString,MultiLineString
from shapely.ops import linemerge
rd=lambda p:[round(p[0],5),round(p[1],5)]
def merged(paths):
    """同じ種類の細切れの線をつなぐ（破線の乱れと路線名の途切れを防ぐ）"""
    g=collections.OrderedDict()
    for p in paths:
        if len(p['coords'])>1: g.setdefault((p['status'],bool(p.get('approx'))),[]).append(LineString(p['coords']))
    for (s,a),ls in g.items():
        m=linemerge(MultiLineString(ls)) if len(ls)>1 else ls[0]
        for q in (m.geoms if m.geom_type=='MultiLineString' else [m]): yield s,a,[rd(c) for c in q.coords]
key=lambda cs:hashlib.sha1(json.dumps(cs).encode()).hexdigest()[:12]   # 線の形が変わったら別の番号になる
