# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Still pictures of part.blend in the project's light, by the tool of the King José: python3 tools/slot.py blender -b --factory-startup -P parts/eca/tools/preview.py -- <part> "x,y,z>x,y,z>mm;..." [ground]   (own frame, front to -y) -> parts/<part>/cache/look/pv*.png"""
import json, math, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; i = sys.argv.index('--'); part, views = sys.argv[i + 1:i + 3]; HERE = ROOT / 'parts' / part; os.environ['PART'] = str(HERE); sys.path.insert(0, str(HERE)); import model
a = -math.radians(model.TURN); x, y, z = json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']; sun = f'{x * math.cos(a) - y * math.sin(a)},{x * math.sin(a) + y * math.cos(a)},{z}'      # the monument stays at its own origin, so the sun turns
model.AT, model.TURN, model.Z, model.GROUND = (0, 0), 0, 0, float(sys.argv[i + 3]) if len(sys.argv) > i + 3 else 0; (HERE / 'cache/look').mkdir(parents=True, exist_ok=True); f = ROOT / 'parts/king_jose/preview.py'
sys.argv = [*sys.argv[:i + 1], '--out', str(HERE / 'cache/look/pv'), f'--views={views}', f'--sun={sun}', '--width', '900', '--samples', '48', '--res', '900x1100']; exec(compile(f.read_text(), str(f), 'exec'), {'__file__': str(f), '__name__': '__main__'})
