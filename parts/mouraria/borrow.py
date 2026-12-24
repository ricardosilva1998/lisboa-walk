# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Functions and constants of another part's script, without running the script: borrow('martim_moniz/ground.py', globals(), 'Field', 'main').
Those scripts work on their own place as soon as they are imported. Here the named pieces are compiled into the caller's module, so they read OUR outline, laser and layers. When the owner improves them, we get it with the next run."""
import ast, pathlib
PARTS = pathlib.Path(__file__).resolve().parents[1]
def borrow(path, into, *names):
    left = set(names); tree = ast.parse((PARTS / path).read_text())
    for n in tree.body:
        own = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else {t.id for a in getattr(n, 'targets', []) for t in ast.walk(a) if isinstance(t, ast.Name)} if isinstance(n, ast.Assign) else set()
        if own & left: exec(compile(ast.Module([n], []), str(PARTS / path), 'exec'), into); left -= own
    assert not left, f'{path} no longer has {left}'
