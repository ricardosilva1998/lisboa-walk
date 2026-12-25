# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The three near.js with a row of cars: today's near.js of the place (the original stays) + kerb.js -> next/<place>/near.js. python3 parts/kerb/rows_in.py [folder with parts/]"""
import pathlib, sys
D = pathlib.Path(__file__).resolve().parent; P = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else D.parent
IN = "import { kerb } from '../kerb/kerb.js';\n"
def make(place, *changes):
    s = (P / place / 'near.js').read_text(); assert 'kerb.js' not in s, place + ' has its row already'
    for a, b in changes: assert s.count(a) == 1, (place, a, s.count(a)); s = s.replace(a, b)
    (D / 'next' / place / 'near.js').write_text(s); print(place, 'written')
ROW = "// parked cars, signs and bins: kerb.json, lines by parts/kerb/rows.py\n"
make('sapateiros', ("import { addRows } from '../chiado/rows.js';\n", "import { addRows } from '../chiado/rows.js';\n" + IN),
     ("const [walk, plain, floor] = await Promise.all([json('./walk.json'), json('./front.json'), kit.load('sapateiros/floor.glb')]);", "const [walk, plain, floor, line] = await Promise.all([json('./walk.json'), json('./front.json'), kit.load('sapateiros/floor.glb'), json('./kerb.json')]);"),
     ("  let real = null, job = 0, gone = false;\n", "  let real = null, job = 0, gone = false;\n  const row = kerb(ground, line.lines, { posts: walk.posts, walls: walk.walls, open: line.open }); " + ROW),
     ("ground, walls: walk.walls, posts: walk.posts,", "ground, walls: [...walk.walls, ...row.walls], posts: [...walk.posts, ...row.posts],"),
     ("      if (gone || my !== job) return kit.drop(part);\n", "      await row.load(kit);\n      if (gone || my !== job) { row.drop(kit); return kit.drop(part); }\n"),
     ("      scene.add(real);\n", "      scene.add(real, row.root);\n"),
     ("    light() { job++;", "    update: (eye) => row.update(eye),\n    light() { job++; row.drop(kit);"))
make('fanqueiros', ("import { lay } from '../ground/lay-next.js';\n", "import { lay } from '../ground/lay-next.js';\n" + IN),
     ("const [place, houses, open, posts, floor, wires] =", "const [place, houses, open, posts, line, floor, wires] ="), ("json('./data/posts.json'), kit.load(", "json('./data/posts.json'), json('./kerb.json'), kit.load("),
     ("  scene.add(floor, wires);\n", "  scene.add(floor, wires);\n  const poles = posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), row = kerb((x, y, top) => ground?.(x, y, top), line.lines, { posts: poles, walls: rows.walls, open: line.open }); let job = 0; " + ROW),
     ("walls: rows.walls, posts: posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),", "walls: [...rows.walls, ...row.walls], posts: [...poles, ...row.posts],"),
     ("    full: () => rows.full(),\n", "    async full() { const my = ++job; await Promise.all([rows.full(), row.load(kit)]); if (my !== job) return row.drop(kit); scene.add(row.root); },\n"),
     ("    light() { rows.light();", "    light() { job++; row.drop(kit); rows.light();"), ("const changed = rows.update(eye);", "const parked = row.update(eye), changed = rows.update(eye);"), ("return changed; },", "return changed || parked; },"),
     ("    dispose() { far.drop();", "    dispose() { job++; row.drop(kit); far.drop();"))
make('madalena', ("import { addRows } from '../chiado/rows.js';\n", "import { addRows } from '../chiado/rows.js';\n" + IN),
     ("const [houses, walls, posts, far] =", "const [houses, walls, posts, line, far] ="), ("json('./data/posts.json'), kit.load(", "json('./data/posts.json'), json('./kerb.json'), kit.load("),
     ("  return {\n    ground, walls: [", "  const poles = posts.map(([x, y, z]) => ({ x, y, r: .06, z0: z, z1: z + 1 })), row = kerb(ground, line.lines, { posts: poles, walls: rows.walls, open: line.open }); " + ROW + "  return {\n    ground, walls: [...row.walls, "),
     ("posts: posts.map(([x, y, z]) => ({ x, y, r: .06, z0: z, z1: z + 1 })),\n", "posts: [...poles, ...row.posts],\n"),
     ("await rows.full(eye);\n      if (gone || my !== job) return kit.drop(part);\n      real = part; scene.add(part);", "await rows.full(eye); await row.load(kit);\n      if (gone || my !== job) { row.drop(kit); return kit.drop(part); }\n      real = part; scene.add(part, row.root);"),
     ("    light() { job++;", "    light() { job++; row.drop(kit);"), ("    update: eye => rows.update(eye),", "    update: eye => { const parked = row.update(eye); return rows.update(eye) || parked; },"))
