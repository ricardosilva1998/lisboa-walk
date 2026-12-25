# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One calculation without a browser, only while no speed test (tools/slot.py --web) runs on this Mac: python3 parts/sky/usability/calm.py <command ...>
Shares slot.py's lock for a job's length, so a speed test waits at most for one job; gives way when a release test is in line. Needs 30 % of the memory free."""
import fcntl, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / 'tools'))
from away import memory
want = ROOT / '.slotwant.lock'
while True:
    f = open(ROOT / '.slotw.lock', 'w')
    if not (want.exists() and time.time() - want.stat().st_mtime < 30) and memory() >= 30:
        try: fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB); break
        except BlockingIOError: pass
    f.close(); time.sleep(3)
sys.exit(subprocess.run(sys.argv[1:], cwd=ROOT).returncode)
