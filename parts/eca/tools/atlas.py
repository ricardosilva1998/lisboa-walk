# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Joins the picture sheets of several pieces into one, so that they are one draw: uv run -q --offline --with pillow python parts/eca/tools/atlas.py <part>, after paint.py and before build.py.
model.SHEET = {sheet: (width, height, {piece: (x, y, side)})}, pixels from the upper left corner -> tex/<sheet>_{c,n,r}.webp; build.py moves the UVs with place()."""
import pathlib, sys
def place(uv, sheet, piece):
    W, H, C = sheet; x, y, s = C[piece]; q = uv.copy(); q[:, 0] = (x + uv[:, 0] * s) / W; q[:, 1] = 1 - (y + (1 - uv[:, 1]) * s) / H; return q
if __name__ == '__main__':
    from PIL import Image
    sys.dont_write_bytecode = True; T = pathlib.Path(__file__).resolve().parents[2] / sys.argv[1]; sys.path.insert(0, str(T)); import model
    for name, (W, H, C) in model.SHEET.items():
        B = [(x, y, x + s, y + s) for x, y, s in C.values()]; assert all(b[2] <= W and b[3] <= H for b in B) and all(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1] for i, a in enumerate(B) for b in B[:i]), name      # inside, no overlap
        for k in 'cnr':
            I = Image.new('RGB', (W, H), (128, 128, 255) if k == 'n' else (128, 128, 128))
            for p, (x, y, s) in C.items(): I.paste(Image.open(T / f'tex/{p}_{k}.webp').convert('RGB').resize((s, s), Image.LANCZOS), (x, y))
            f = T / f'tex/{name}_{k}.webp'; I.save(f, quality=80, method=6); print(f.name, I.size, f.stat().st_size // 1000, 'kB')
