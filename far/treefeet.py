# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees keep the height of the city whose ground is used: uv run -q --with numpy python far/treefeet.py <folder with that city's *.house> <folder with new *.house, changed in place>
For houses.py run alone: cache/mesh.npz may belong to another build of the ground than the tiles."""
import gzip, json, pathlib, struct, sys
import numpy as np


def trees(b):  # five numbers each: x, y, foot, height, width
    n = struct.unpack_from("<I", b)[0]
    h = json.loads(b[4 : 4 + n])
    return np.frombuffer(b, "<u2", 5 * h["trees"], 4 + n + 10 * h["n"]).reshape(-1, 5)


old, new, moved = *map(pathlib.Path, sys.argv[1:3]), 0
for f in new.glob("*.house"):
    if not (old / f.name).exists():
        continue
    foot = {(x, y): z for x, y, z, *_ in trees(gzip.decompress((old / f.name).read_bytes())).tolist()}
    b = bytearray(gzip.decompress(f.read_bytes()))
    t = trees(b)
    z = np.array([foot.get((x, y), z) for x, y, z, *_ in t.tolist()], "<u2")
    m = z != t[:, 2]
    if m.any():
        t[:, 2] = z
        moved += int(m.sum())
        f.write_bytes(gzip.compress(bytes(b), 9, mtime=0))
print(moved, "trees put back to the height of the ground that is used")
