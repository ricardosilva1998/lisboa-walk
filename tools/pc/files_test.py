# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 tools/pc/files_test.py: both ways, no way out of the folders, nothing written over, strangers refused"""
import http.client, http.server, pathlib, tempfile, threading
from files import handler
root = pathlib.Path(tempfile.mkdtemp()); (root / 'secret.txt').write_text('no')
def serve(allowed):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler(root, allowed)); s.RequestHandlerClass.log_message = lambda *a: None
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port
def ask(port, how, path, body=None):
    c = http.client.HTTPConnection('127.0.0.1', port); c.request(how, path, body); r = c.getresponse(); return r.status, r.read()
p, no = serve({'127.0.0.1'}), serve({'10.0.0.1'}); (root / 'out/a.blend').write_bytes(b'x' * 3_000_000)
assert ask(p, 'GET', '/a.blend') == (200, b'x' * 3_000_000) and b'3000000 a.blend' in ask(p, 'GET', '/')[1]
for bad in ('/../secret.txt', '/%2e%2e/secret.txt', '/..', '/in/x', '/.hidden'): assert ask(p, 'GET', bad)[0] in (400, 404), bad
assert ask(p, 'PUT', '/r.png', b'one')[0] == 201 and (root / 'in/r.png').read_bytes() == b'one' and ask(p, 'PUT', '/r.png', b'two')[0] == 409
assert ask(p, 'PUT', '/../secret.txt', b'z')[0] == 400 and (root / 'secret.txt').read_text() == 'no'
assert {ask(no, h, x, b)[0] for h, x, b in (('GET', '/', None), ('GET', '/a.blend', None), ('PUT', '/q', b'1'))} == {403}
print('all right')
