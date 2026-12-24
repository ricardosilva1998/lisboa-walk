# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One Blender, one browser and one heavy Python job at a time for everybody working on the monument, then the project's queue: python3 parts/monument/one.py blender -b ... | --pics node ... | uv run ..."""
import fcntl, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]; kind = sys.argv[1].strip('-')
while kind in ('pics', 'web') and (ROOT / 'parts/monument/cache/.no_browser').exists(): time.sleep(5)      # main has closed the browser queue for us
with open(ROOT / f'parts/monument/cache/.one_{kind}.lock', 'w') as f:
    fcntl.flock(f, fcntl.LOCK_EX); sys.exit(subprocess.call([sys.executable, 'tools/slot.py', *sys.argv[1:]], cwd=ROOT))
