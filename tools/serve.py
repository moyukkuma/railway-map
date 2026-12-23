#!/usr/bin/env python3
"""手元で docs/ を確認するための簡易サーバー。PMTiles に必要な Range リクエストに対応。
使い方: python3 tools/serve.py [ポート]  →  http://localhost:8000/"""
import http.server,os,re,sys
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.mjs':'text/javascript','.pmtiles':'application/octet-stream'}
    def send_head(self):
        m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range') or '');p=self.translate_path(self.path)
        if not m or not os.path.isfile(p): return super().send_head()
        n=os.path.getsize(p);a=int(m[1]);b=min(int(m[2] or n-1),n-1)
        if a>=n: self.send_error(416);return None
        f=open(p,'rb');f.seek(a);self._left=b-a+1
        self.send_response(206);self.send_header('Content-Type',self.guess_type(p));self.send_header('Content-Range',f'bytes {a}-{b}/{n}');self.send_header('Content-Length',str(b-a+1));self.send_header('Accept-Ranges','bytes');self.end_headers();return f
    def copyfile(self,src,dst):
        n=self.__dict__.pop('_left',None)
        dst.write(src.read(n)) if n else super().copyfile(src,dst)
    def log_message(self,*a): pass
port=int(sys.argv[1]) if len(sys.argv)>1 else 8000
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs'))
print(f'http://localhost:{port}/');http.server.ThreadingHTTPServer(('',port),H).serve_forever()
