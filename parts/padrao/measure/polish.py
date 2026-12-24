# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Writes docs/polish/padrao.md: the plan, the figures still to do, and every "Still wrong" list of the HANDOVER files in full. python3 parts/padrao/measure/polish.py DONE,NAMES"""
import pathlib, re, sys
P = pathlib.Path(__file__).resolve().parents[1]; done = sys.argv[1].split(','); out = []
WHERE = dict(afonso_v='west', fernando='west', zarco='west', alenquer='west', gil_eanes='west', nunes='west', jacome='west', escobar='west', covilha='west', camoes='west', nuno_goncalves='west', henrique_coimbra='west', goncalo='west', mendes_pinto='west', filipa='west', pedro='west', henrique='prow')
LEFT = dict(estevao='east, second row', dias='east, second row', mendes_pinto='west, second row', filipa='west, second row', pedro='west, second row', cao='east, second row, with the pillar', abreu='east, second row', albuquerque='east, second row', xavier='east, second row', cristovao='east, second row', coelho='east, last man, with the flag')
FILE = lambda n: 'fig_east_front.py' if n == 'coelho' else 'fig_east_back.py' if 'east' in LEFT[n] else 'fig_west_back.py'
old = [n for n in LEFT if n not in done]
out.append(f"""# Polish list: Padrão dos Descobrimentos (`parts/padrao/`)
23 December 2026. No review yet: Belém waits (owner, 23 December, `docs/good-enough.md`). This list is what the sculptors themselves found wrong beside the photos, in full, and the way to the end.

- **Version:** the online one is `part.glb` and `figures.glb` of 06:36: monument, square, map floor and walking are finished; its figures are partly the older ones. {33 - len(old)} of 33 figures are now sculpted anew (`cache/fig_*.npz`, text in `fig_*.py`). **Not built since**, nobody has seen the newest ones in the browser.
- **Pictures:** `parts/padrao/shots/` (monument). Sheets of the figures beside the photos: `cache/work/final/<name>.png` (not in git; `sh cache/work/r.sh try <name> ...` makes them again in a minute).
- **Photos:** authors and links in the photo list of `parts/padrao/NOTES.md`; numbers below are those numbers. Faces are invented on purpose. No shape is computed from photo pixels.

## Next step, in this order
1. The {len(old)} figures of findings 1 to {len(old)}, by `parts/padrao/SCULPTOR.md` with the workbench `measure/bench.py` (start, try, put, check), one helper per file at a time, about 35 minutes a figure.
2. Put each finished name into `ARMOUR` in `build.py` (the names finished so far are in). When all 33 are in, the choice between `rel_` and `fig_` files in `build.py` can go.
3. `build.py -- figures`, then `build.py` (the monument's corner shade uses the figures), then `far.py` (new `row()`: one closed skin per row; `far.bin` on disk is still the old one). Before that, look at the thin ledge under the north end of the west row (cut raised to +.13, not looked at again).
4. Pictures of both rows (`view.mjs`, cameras `cams_row.json`, east side with `--sun=.45,-.75,.55`), size as delivered at most 20 MB, at most 1 million triangles.
5. Review by a fresh reviewer with `cache/work/review-brief.md` (text also at the end of this file), walking and speed tests, then the restaurant and basin (`parts/padrao/espelho.md`, study done).

## Figures still the old ones
""")
k = 0
for n in old:
    k += 1; h = P / f'HANDOVER-{n}.md'; w = P / 'cache/work' / n
    out.append(f"### {k}. Figure `{n}` is still the old blocky one\n- Where: {LEFT[n]}. Text: `parts/padrao/{FILE(n)}`, function `{n}`\n- Now: rough body and plain cloth of the first round; beside the new men it looks like a doll\n- Should be: as in the photos, see \"Notes per figure\" in `parts/padrao/SCULPTOR.md`\n- How: " + (f"half done, see `parts/padrao/HANDOVER-{n}.md`; the new text is in `cache/work/{n}/new.py`, a copy of it in git: `parts/padrao/HANDOVER-{n}-text.py.txt`" if h.exists() else '`sh cache/work/r.sh start ' + n + '`, then by `SCULPTOR.md`') + '\n- Seen from: walking past\n- State: open\n')
out.append('## Finished figures: what is still wrong beside the photos\n')
for f in sorted(P.glob('HANDOVER-*.md')):
    n = f.stem[9:]
    if n in old: continue
    t = f.read_text(); m = re.search(r'^(?:## |\*\*)Still wrong[^\n]*\n(.*?)(?=^## |^\*\*[A-Z]|\Z)', t, re.S | re.M); k += 1; body = m[1].strip() if m else 'see the file'
    out.append(f"### {k}. Figure `{n}`\n- Where: {WHERE.get(n, 'east')} side; views and measures in `parts/padrao/HANDOVER-{n}.md`\n- Now and should be (sculptor's own list, in full):\n" + '\n'.join('  ' + l for l in body.splitlines()) + '\n- How: edit the function in `fig_*.py` with the workbench\n- Seen from: close by\n- State: open\n')
out.append('## Text for the reviewer\n' + '\n'.join('> ' + l for l in (P / 'cache/work/review-brief.md').read_text().strip().splitlines()) + '\n')
(P.parents[1] / 'docs/polish/padrao.md').write_text('\n'.join(out)); print(k, 'points;', len(old), 'old:', *old)
