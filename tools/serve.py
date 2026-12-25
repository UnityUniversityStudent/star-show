"""Serves a folder at /star-show/ the way a free static host does."""
import http.server,sys,functools,urllib.parse,os
root,port=sys.argv[1],int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webmanifest':'application/manifest+json','.woff2':'font/woff2','.bin':'application/octet-stream'}
    def translate_path(self,p):
        p=urllib.parse.urlparse(p).path
        if not p.startswith('/star-show/'): return '/nonexistent'
        return os.path.join(open(root).read().strip() if os.path.isfile(root) else root,p[len('/star-show/'):] or 'index.html')
    def end_headers(self): self.send_header('Cache-Control','max-age=600');super().end_headers()
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',port),H).serve_forever()
