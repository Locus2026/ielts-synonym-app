# -*- coding: utf-8 -*-
"""多线程静态服务器：python scripts/serve.py <dir> <port> <bind>"""
import sys, os, http.server, socketserver, functools
d = sys.argv[1] if len(sys.argv) > 1 else "web"
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
bind = sys.argv[3] if len(sys.argv) > 3 else "127.0.0.1"

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

os.chdir(d)
S((bind, port), H).serve_forever()
