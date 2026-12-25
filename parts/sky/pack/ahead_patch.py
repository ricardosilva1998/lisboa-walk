# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The street ahead of the car comes first (car versions only): python3 parts/sky/pack/ahead_patch.py <places.js> <new file> [seconds] """
import pathlib, sys
s = pathlib.Path(sys.argv[1]).read_text(); SEC = sys.argv[3] if len(sys.argv) > 3 else '8'
def put(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
put("CLOSER = 20, CELL = 4;", f"CLOSER = 20, CELL = 4, SOON = {SEC};")
put("to take a shown one's turn\n", "to take a shown one's turn. SOON: seconds the car looks ahead\n")
put("const wanted = () =>", """// In the car the places along the next SOON seconds of the way come first, the nearest of them before the others: at 40 km/h the five seats were held by parallel and passed streets, and the car's own street was plain half of the time (Rua Áurea, 25 December). On foot nothing changes
  const ahead = eye => { const c = globalThis.walk?.car, v = c?.inside ? c.car.speed * SOON : 0; if (Math.abs(v) < 10) return []; const h = c.car.heading(); return [1, 2, 3, 4, 5].map(k => [eye.x + Math.cos(h) * v * k / 5, -eye.z + Math.sin(h) * v * k / 5]); };
  const wanted = () =>""")
put("sort((a, b) => a.e - (a.full || !a.e ? CLOSER : 0) - b.e + (b.full || !b.e ? CLOSER : 0))", "sort((a, b) => a.e - (a.full || !a.e || a.on ? CLOSER : 0) - b.e + (b.full || !b.e || b.on ? CLOSER : 0))")
put("for (const p of all) p.e = far(p, eye); const now = wanted();", "const way = ahead(eye); for (const p of all) { p.e = far(p, eye); const k = p.e && p.e < AHEAD ? way.findIndex(([x, y]) => inside(p.outline, x, y)) + 1 : 0; p.on = k > 0; if (k) p.e = Math.min(p.e, k); } const now = wanted();")
pathlib.Path(sys.argv[2]).write_text(s)
