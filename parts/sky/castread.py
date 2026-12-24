# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# uv run --with pillow --with numpy python parts/sky/castread.py <folder> [how many]   Finds moments in a recorded walk (walkrec.mjs --mode cast) where the picture jumps: each picture against the one before, in 32 x 18 blocks, after the usual change of the walk is taken off
import sys, json, glob, os; import numpy as np; from PIL import Image
d = sys.argv[1]; most = int(sys.argv[2]) if len(sys.argv) > 2 else 40
rec = json.load(open(d + '/rec.json')); t0 = rec['legs'][0][1]
files = sorted(glob.glob(d + '/*.jpg'), key=lambda f: float(os.path.basename(f)[:-4])); t = np.array([float(os.path.basename(f)[:-4]) for f in files])
S = np.stack([np.asarray(Image.open(f).convert('RGB').resize((128, 72), Image.BOX), np.float32) for f in files])
D = np.abs(S[1:] - S[:-1]).mean(3).reshape(-1, 18, 4, 32, 4).mean((2, 4))  # picture, row, column
big = (D > 28).mean((1, 2)); base = np.array([np.median(big[max(0, i - 8):i + 9]) for i in range(len(big))]); jump = big - base
print(len(files), 'pictures, gaps over 100 ms:', int((np.diff(t) > 100).sum()))
leg = lambda x: next((l[0] for l in rec['legs'] if l[1] >= x), '')
state = [(s[0], s[1]) for s in rec['rec']['state']]
done = []
for i in np.argsort(-jump):
    if len(done) >= most or jump[i] < .04: break
    if any(abs(t[i + 1] - q) < 400 for q in done): continue
    done.append(t[i + 1]); near = [s for s in state if abs(s[0] - t[i + 1]) < 500]
    print(f"{(t[i + 1] - t0) / 1000:7.1f} s  {leg(t[i + 1]):15} share {big[i]:.2f} usual {base[i]:.2f}  {os.path.basename(files[i])} > {os.path.basename(files[i + 1])}  gap {t[i + 1] - t[i]:.0f} ms", 'CHANGE' if near else '')
