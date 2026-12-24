"""Shows the site on this Mac at http://localhost:8765/Portfolio/ (Ctrl+C stops it)."""
import http.server, os
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Site(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = unquote(urlsplit(path).path)
        if not path.startswith('/Portfolio/'):
            return os.path.join(ROOT, 'not-a-page')
        full = os.path.normpath(os.path.join(ROOT, path[len('/Portfolio/'):]))
        if full != ROOT and not full.startswith(ROOT + os.sep) or '/.git' in full:
            return os.path.join(ROOT, 'not-a-page')
        return full + ('/' if path.endswith('/') else '')

    def send_error(self, code, *a, **k):
        if code != 404:
            return super().send_error(code, *a, **k)
        body = open(os.path.join(ROOT, '404.html'), 'rb').read()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

if __name__ == '__main__':
    http.server.ThreadingHTTPServer(('127.0.0.1', 8765), Site).serve_forever()
