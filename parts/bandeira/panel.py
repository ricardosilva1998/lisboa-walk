# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The sunk field with the letters, and the stone pictures: zsh parts/arch_men/tools/py.sh parts/bandeira/panel.py. The stone is our own painted lioz of the King José at half size, no photo."""
import pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; KING = HERE.parent / 'king_jose'; sys.path[:0] = [str(HERE), str(KING)]; sys.dont_write_bytecode = True
import paint as P, stone
P.TEX = HERE / 'tex'; P.TEX.mkdir(exist_ok=True); w, a, b, _ = stone.PANEL; H, W = 1024, 768
TEXT = [('\u2009'.join(t), *q) for t, *q in (('AO', .15, 0, 3.67, .062), ('GENERAL MARQUEZ', .84, 0, 3.485, .068), ('DE SÁ DA BANDEIRA', .88, 0, 3.30, .068))]; PALE = np.array((1.08, 1.12, 1.22))      # this lioz is whiter than the king's (photo 45)
if __name__ == '__main__':
    for k in 'cnr': im = Image.open(KING / f'tex/stone_{k}.webp').convert('RGB'); im = im if k != 'c' else Image.fromarray(np.clip(np.asarray(im) * PALE, 0, 250).astype('u1')); im.resize((1024 >> (k == 'r'),) * 2, Image.BOX).save(HERE / f'tex/stone_{k}.webp', quality=74 if k != 'c' else 84, method=6)
    U, V = np.meshgrid((np.arange(W) + .5) / W * 2 * w - w, a + (np.arange(H) + .5) / H * (b - a)); L = P.letters(U.ravel(), V.ravel(), TEXT).reshape(H, W); part = lambda k: np.asarray(Image.open(KING / f'tex/stone_{k}.webp').convert('RGB').crop((300, 500, 300 + 905, 500 + 1229)).resize((W, H), Image.LANCZOS), 'f4')[::-1] / 255
    edge = np.minimum(np.minimum(U + w, w - U), np.minimum(V - a, b - V)); c = np.clip(part('c') * PALE, 0, .98) * (1 - .22 * np.exp(-edge / .03))[..., None]; c = c * (1 - L[..., None]) + np.array((.10, .10, .09)) * L[..., None]
    P.save('panel_c', c, 86); dx = (np.roll(L, -1, 1) - np.roll(L, 1, 1)) * .5; dy = (np.roll(L, -1, 0) - np.roll(L, 1, 0)) * .5; n = part('n'); n[..., 0] += .35 * dx; n[..., 1] += .35 * dy; P.save('panel_n', n, 74); P.save('panel_r', np.stack([0 * L + 1, .85 - .3 * L, 0 * L], 2), 74, True); print('panel', [round((HERE / f'tex/{q}.webp').stat().st_size / 1e3) for q in ('panel_c', 'panel_n', 'stone_c', 'stone_n')], 'kB')
