# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""silh.py photo seedx y0 y1 [thr]: left/right edge of the object against blue sky per row, sub-pixel. Saves silh_<photo>.npy (v, uL, uR) and prints a thinned table."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, numpy as np
from PIL import Image
p, sx, y0, y1 = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); thr = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
a = np.asarray(Image.open(f'reference/refs/{p}.jpg').convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
# "skyness": 1 in sky, 0 on stone or bronze; soft so the edge can be placed inside a pixel
sat = (b - r) / np.maximum(b, 1)
sky_ref = np.median(sat[y0:y1, :][(b[y0:y1, :] > 90) & (sat[y0:y1, :] > 0.25)])
s = np.clip(sat / sky_ref, 0, 1) * (b > 60)
out = []; c = sx
for v in range(y0, y1):
    row = s[v]; obj = row < thr
    if not obj[int(round(c))]:
        idx = np.where(obj[max(0, int(c) - 6):int(c) + 7])[0]
        if len(idx) == 0: out.append((v, np.nan, np.nan)); continue
        c = max(0, int(c) - 6) + idx[len(idx) // 2]
    i = int(round(c)); L = i
    while L > 0 and obj[L - 1]: L -= 1
    R = i
    while R < len(row) - 1 and obj[R + 1]: R += 1
    # sub-pixel: linear crossing of thr between the last object pixel and the first sky pixel
    uL = L - (thr - row[L]) / max(row[L - 1] - row[L], 1e-3) if L > 0 else 0
    uR = R + (thr - row[R]) / max(row[R + 1] - row[R], 1e-3) if R < len(row) - 1 else len(row) - 1
    out.append((v, uL, uR)); c = (uL + uR) / 2
o = np.array(out); np.save(f'silh_{p}.npy', o)
step = max(1, (y1 - y0) // 110)
for v, l, rr in o[::step]: print(int(v), round(l, 1), round(rr, 1), 'w', round(rr - l, 1), 'c', round((l + rr) / 2, 1))
