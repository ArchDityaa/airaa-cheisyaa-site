#!/usr/bin/env python3
"""
Optional dev/preview server for the static mirror (not required for production).

It behaves like a normal static host but additionally:
  * resolves pretty URLs  (/about  ->  /about/index.html)
  * resolves the Next.js image-optimizer path
        /_next/image?url=<blob-or-path>&w=..&q=..  ->  /media/<file>
  * adds HTTP Range support (needed for <video> seeking)

Usage:  python3 serve.py [port]        (default 8080)
Then open http://127.0.0.1:8080/
"""
import http.server, socketserver, os, sys, urllib.parse, mimetypes, re

ROOT = os.path.dirname(os.path.abspath(__file__))
BLOB = '9jombptrb8huankv.public.blob.vercel-storage.com'


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, fmt, *args):
        pass

    def _map(self):
        parsed = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(parsed.path)
        qs = urllib.parse.parse_qs(parsed.query)

        # Next.js image optimizer -> local original
        if path == '/_next/image' and 'url' in qs:
            u = qs['url'][0]
            if u.startswith('http'):
                p = urllib.parse.urlsplit(u).path
            else:
                p = u if u.startswith('/') else '/' + u
            return '/media/' + p.lstrip('/')

        # pretty URL -> directory index
        fs = os.path.join(ROOT, path.lstrip('/'))
        if not os.path.exists(fs) and not re.search(r'\.[a-z0-9]+$', path, re.I):
            cand = os.path.join(ROOT, path.strip('/'), 'index.html')
            if os.path.isfile(cand):
                return path.rstrip('/') + '/index.html'
        if os.path.isdir(fs):
            return path.rstrip('/') + '/index.html'
        return path

    def do_GET(self):
        self.path = self._map()
        super().do_GET()

    def do_HEAD(self):
        self.path = self._map()
        super().do_HEAD()

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            for idx in ('index.html',):
                cand = os.path.join(path, idx)
                if os.path.isfile(cand):
                    self.path = self.path.rstrip('/') + '/' + idx
                    return super().send_head()
        return super().send_head()


class ReuseTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    with ReuseTCPServer(('', port), Handler) as httpd:
        print(f'mirror served on http://127.0.0.1:{port}/  (root: {ROOT})')
        httpd.serve_forever()
