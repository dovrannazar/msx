#!/usr/bin/env python3
"""Serves the Family Workout TV app to Media Station X. Read only: it saves nothing and only ever sends the files in ./app."""
import json, os, re, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.ttf': 'font/ttf', '.png': 'image/png', '.txt': 'text/plain; charset=utf-8'}
# Everything is read once at the start, so a request can never reach any other file.
FILES = {}
for name in sorted(os.listdir(os.path.join(HERE, 'app'))):
    with open(os.path.join(HERE, 'app', name), 'rb') as f:
        FILES['/msx/app/' + name] = (TYPES.get(os.path.splitext(name)[1], 'application/octet-stream'), f.read())

START = {'name': 'Family Workout', 'version': '1.0.0', 'parameter': 'content:{PREFIX}{SERVER}/msx/content.json'}
def content(site):
    return {'type': 'pages', 'headline': 'Family Workout', 'pages': [{'items': [{
        'type': 'default', 'layout': '0,0,6,4', 'color': 'msx-glass', 'image': site + '/msx/app/icon.png', 'imageFiller': 'width-center',
        'title': 'Open Family Workout', 'action': 'link:' + site + '/msx/app/index.html'}]}]}

class Handler(BaseHTTPRequestHandler):
    server_version, sys_version, timeout = 'family-workout', '', 20

    def reply(self, code, kind='text/plain', body=b'', extra=()):
        self.send_response(code)
        for k, v in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', 'no-cache'), ('Access-Control-Allow-Origin', '*'),
                     ('Access-Control-Allow-Methods', 'GET, OPTIONS'), ('Access-Control-Allow-Headers', 'Origin, Content-Type, Accept'), *extra):
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path in ('/', '/msx', '/msx/', '/msx/app', '/msx/app/'):
            return self.reply(302, extra=(('Location', '/msx/app/index.html'),))
        if path == '/msx/start.json':
            return self.reply(200, 'application/json', json.dumps(START).encode())
        if path == '/msx/content.json':
            # The address the TV used, so the same files work at home and on the internet.
            host = self.headers.get('Host', '')
            if not re.fullmatch(r'[A-Za-z0-9.\-]+(:\d{1,5})?|\[[0-9a-fA-F:]+\](:\d{1,5})?', host):
                return self.reply(400)
            scheme = 'https' if self.headers.get('X-Forwarded-Proto') == 'https' else 'http'
            return self.reply(200, 'application/json', json.dumps(content(scheme + '://' + host)).encode())
        if path in FILES:
            return self.reply(200, *FILES[path])
        self.reply(404)

    do_HEAD = do_GET
    def do_OPTIONS(self):
        self.reply(204)
    def log_message(self, *a):
        pass

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
    ThreadingHTTPServer(('', port), Handler).serve_forever()
