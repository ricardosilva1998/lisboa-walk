# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""First line of every numpy / trimesh / photo script: the script ends itself when it takes over 2 GB outside the queue, before it brings this Mac down.
    import sys; sys.path.insert(0, 'tools'); import guard
Through `python3 tools/slot.py uv run ... script.py` it may take 8 GB. Counts compressed memory too, which `ps` does not show. Test: python3 tools/guard.py"""
import ctypes, os, sys, threading, time
LIMIT = 8 if 'SLOT_CALC' in os.environ else 2   # GB

def taken():   # what Activity Monitor calls "Memory"
    b = ctypes.create_string_buffer(512)
    return int.from_bytes(b[72:80], 'little') / 1e9 if ctypes.CDLL('/usr/lib/libproc.dylib').proc_pid_rusage(os.getpid(), 2, b) == 0 else 0

def watch():
    while (g := taken()) < LIMIT: time.sleep(.25)
    print(f'guard: {g:.1f} GB, limit {LIMIT}. ' + ('Work in smaller pieces.' if LIMIT > 2 else 'Smaller pieces (float32, tiles, only the surfaces in view), or start it with: python3 tools/slot.py uv run ...'), file=sys.stderr, flush=True)
    os._exit(97)
if 'bpy' not in sys.modules and 'blender' not in os.path.basename(sys.executable).lower(): threading.Thread(target=watch, daemon=True).start()   # never inside Blender: a build may import a preview script, and builds have their own queue

if __name__ == '__main__':
    import subprocess
    grow = "import sys; sys.path.insert(0, 'tools'); import guard, time\nb = []\nfor i in range(30): b.append(bytearray(b'x' * 10**8)); time.sleep(.03)\ntime.sleep(.6); print('reached 3 GB')"
    env = {k: v for k, v in os.environ.items() if k != 'SLOT_CALC'}
    a = subprocess.run([sys.executable, '-c', grow], env=env, capture_output=True, text=True); b = subprocess.run([sys.executable, '-c', grow], env=env | {'SLOT_CALC': '1'}, capture_output=True, text=True)
    assert a.returncode == 97 and 'guard' in a.stderr, a; assert b.returncode == 0 and 'reached' in b.stdout, b; print('ok:', a.stderr.strip()[:40])
