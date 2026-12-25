# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The project's page server, for `npm start` and every browser test: python3 tools/serve.py <port> [folder [project]]
project: a test site is served from <folder>, and only what the tests themselves need and a site does not have (TESTS) from the project. Anything else that is missing stays missing, as online.
Like `python3 -m http.server`, but 128 requests may wait instead of 5: on a busy Mac the usual one drops files (ERR_CONNECTION_RESET)."""
import functools, http.server, os, sys
TESTS = 'tools/', 'node_modules/', 'far/cache/ways.json', 'city/index.html'
class Page(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = super().translate_path(path); part = os.path.relpath(p, self.directory)
        return os.path.join(sys.argv[3], part) if len(sys.argv) > 3 and part.startswith(TESTS) and not os.path.exists(p) else p
http.server.ThreadingHTTPServer.request_queue_size = 128
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), functools.partial(Page, directory=sys.argv[2] if len(sys.argv) > 2 else '.')).serve_forever()
