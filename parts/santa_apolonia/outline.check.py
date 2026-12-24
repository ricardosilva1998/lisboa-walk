# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The outline line of tools/zonecheck.py against the city of our package copy (the tool itself reads the repo's live city, for which our floor is not cut): uv run -q --with numpy --with shapely python parts/santa_apolonia/outline.check.py"""
import pathlib, sys
sys.path.insert(0, 'tools')
s=pathlib.Path('tools/zonecheck.py').read_text()
R=pathlib.Path('.').resolve(); far=R/'parts/santa_apolonia/cache/r33g/site/far'
s=s.replace("ROOT / 'far/data/index.json'","FAR / 'data/index.json'").replace("ROOT / f'far/tiles/{name}.tile'","FAR / f'tiles/{name}.tile'")
g={'__name__':'x','__file__':str(R/'tools/zonecheck.py'),'FAR':far}; exec(compile(s,'zc','exec'),g); g['outline']('santa_apolonia')
