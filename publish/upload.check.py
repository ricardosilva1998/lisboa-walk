# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test of upload.py: pack, unpack as the build does, compare with the package. A local server plays the live site.
    python3 publish/upload.check.py                  a small made-up case, a second
    python3 publish/upload.check.py <package> <live>  the real folders (.public), a few minutes, nothing leaves the Mac"""
import functools, http.server, os, pathlib, shutil, subprocess, sys, tempfile, threading
import upload

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

class Server(http.server.ThreadingHTTPServer): request_queue_size = 128

def serve(folder):
    s = Server(('127.0.0.1', 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{s.server_port}'

def round_trip(package, live, tmp, server):
    send, fetch, size = upload.pack(package, live, tmp / 'upload', serve(server))
    upload.assemble(tmp / 'upload', tmp / 'srv')
    assert upload.hashes(tmp / 'srv') == upload.hashes(package / 'site')
    return send, fetch

def made_up(tmp):
    def folder(root, files):
        for name, text in files.items(): f = root / 'site' / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        (root / 'Dockerfile').write_text('FROM caddy:2-alpine\nCOPY Caddyfile /etc/caddy/Caddyfile\nCOPY site /srv\nRUN true\n'); (root / 'Caddyfile').write_text(':80\n')
        return root
    same = {'a/same.glb': 'same', 'menu/index.html': 'page', 'a/lost.json': 'lost'}
    live = folder(tmp / 'live', {**same, 'a/changed.js': 'old', 'a/gone.js': 'gone'})
    package = folder(tmp / 'package', {**same, 'a/changed.js': 'new', 'b/new file.bin': 'new'})      # same size, other content; a space in a name
    server = tmp / 'server'; shutil.copytree(live / 'site', server); (server / 'a/lost.json').unlink()      # recorded as live, not on the server
    send, fetch = round_trip(package, live, tmp, server)
    assert fetch == ['a/same.glb'] and send == ['a/changed.js', 'a/lost.json', 'b/new file.bin', 'menu/index.html'], (send, fetch)
    # the way back: the live site changes after packing, so the build (the copied script, as in the container) has to stop
    (server / 'a/same.glb').write_text('else')
    run = subprocess.run([sys.executable, tmp / 'upload/upload.py', '--assemble', tmp / 'upload', tmp / 'srv2'], capture_output=True, text=True)
    assert run.returncode and 'a/same.glb' in run.stderr, run

def two_steps(tmp):
    def folder(root, files):
        for name, data in files.items(): f = root / 'site' / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)
        (root / 'Dockerfile').write_text('FROM caddy:2-alpine\nCOPY site /srv\n'); (root / 'Caddyfile').write_text(':80\n')
        return root
    old = {'menu/index.html': b'old page', 'a/changed.js': b'old', 'a/gone.js': b'gone'}
    new = {f'b/{n}.bin': os.urandom(40_000) for n in range(3)}      # does not get smaller: 120 kB, and 100 kB "fit"
    live = folder(tmp / 'live', old); package = folder(tmp / 'package', {'menu/index.html': b'new page', 'a/changed.js': b'new', **new})
    server = tmp / 'server'; shutil.copytree(live / 'site', server); url = serve(server)
    upload.pack(package, live, tmp / 'upload', url, fits=100_000); upload.assemble(tmp / 'upload', tmp / 'step')
    step = upload.hashes(tmp / 'step')
    assert all(step[p] == h for p, h in upload.hashes(live / 'site').items()), 'step 1 changed the live game'
    assert 0 < len(set(step) - set(old)) < 3, step
    shutil.rmtree(server); shutil.copytree(tmp / 'step', server)      # "deploy" step 1
    send, fetch, size = upload.pack(package, live, tmp / 'upload', url, fits=100_000); assert size < 100_000 and len(fetch) >= 1, (size, fetch)
    upload.assemble(tmp / 'upload', tmp / 'srv')
    assert upload.hashes(tmp / 'srv') == upload.hashes(package / 'site')

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        if len(sys.argv) == 3:
            package, live = map(pathlib.Path, sys.argv[1:]); round_trip(package, live, tmp, live / 'site')
        else: made_up(tmp / 'one'); two_steps(tmp / 'two')
    print('upload.check: ok')
