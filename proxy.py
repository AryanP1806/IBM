#!/usr/bin/env python3
"""
Local proxy + static server for the FitAI watsonx workshop app.

Why this exists:
  Browsers can't call iam.cloud.ibm.com / *.ml.cloud.ibm.com directly (IBM
  sends no CORS headers), and the old public proxy (corsproxy.io) now blocks
  anonymous requests. This tiny server serves the HTML AND forwards the two
  IBM API calls, adding CORS headers. Your API key stays on your machine and
  never touches a third party.

Run:
    python proxy.py
Then open:
    http://localhost:8000/fitness-agent.html

Routes forwarded to IBM:
    POST /iam/...  ->  https://iam.cloud.ibm.com/...
    POST /wx/...   ->  https://us-south.ml.cloud.ibm.com/...
"""
import http.server
import socketserver
import urllib.request
import urllib.error

PORT = 8000

ROUTES = {
    '/iam/': 'https://iam.cloud.ibm.com/',
    '/wx/':  'https://us-south.ml.cloud.ibm.com/',
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Authorization, Content-Type')

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        target = None
        for prefix, base in ROUTES.items():
            if self.path.startswith(prefix):
                target = base + self.path[len(prefix):]
                break
        if target is None:
            self.send_response(404)
            self._cors()
            self.end_headers()
            self.wfile.write(b'{"error":"unknown proxy route"}')
            return

        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length) if length else b''

        req = urllib.request.Request(target, data=body, method='POST')
        # Forward only the headers IBM needs (Authorization carries the bearer token).
        for h in ('Content-Type', 'Authorization', 'Accept'):
            if self.headers.get(h):
                req.add_header(h, self.headers[h])

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
                status = resp.status
                ctype = resp.headers.get('Content-Type', 'application/json')
        except urllib.error.HTTPError as e:            # IBM returned 4xx/5xx
            data = e.read()
            status = e.code
            ctype = e.headers.get('Content-Type', 'application/json')
        except Exception as e:                          # network / DNS / timeout
            data = ('{"error":"proxy failed: %s"}' % e).encode()
            status = 502
            ctype = 'application/json'

        self.send_response(status)
        self._cors()
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        # Log API forwards, stay quiet about static file requests.
        if self.command == 'POST':
            super().log_message(fmt, *args)


if __name__ == '__main__':
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Handler) as httpd:
        print('FitAI proxy running.  Open:  http://localhost:%d/fitness-agent.html' % PORT)
        print('Press Ctrl+C to stop.')
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nStopped.')
