# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Several pictures on one sheet: python grid.py out.jpg columns a.jpg b.jpg ... (looking only)"""
import sys
from PIL import Image
o, n, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(p).convert('RGB') for p in f]; w = 2000//n; I = [i.resize((w, round(i.height*w/i.width))) for i in I]; h = [max(i.height for i in I[k:k+n]) for k in range(0, len(I), n)]; S = Image.new('RGB', (w*n, sum(h)))
for k, i in enumerate(I): S.paste(i, (k % n*w, sum(h[:k//n])))
S.save(o, quality=88)
