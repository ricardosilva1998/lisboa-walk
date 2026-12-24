# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""r33.sh aurea's log as a table: O online, W package without aurea_south, N with it; two rounds each, milliseconds a frame. Differences only count beyond how far one version differs from itself"""
import re, sys
def read(t):
    v, r = None, {}
    for l in t.splitlines():
        if m := re.match(r'== ([OWN]) ', l): v = m[1]
        elif (m := re.match(r'(\S+)\s.*?([\d.]+) ms \(', l)) and v: r.setdefault(m[1], {}).setdefault(v, []).append(float(m[2]))
    return r
def line(n, d):
    m = {k: sum(x) / len(x) for k, x in d.items()}; own = max(max(x) - min(x) for x in d.values())
    return f"{n:18}" + ' '.join(f"{k} {'/'.join(f'{q:.1f}' for q in d[k])}" for k in 'OWN' if k in d) + (f" | with minus without {m['N']-m['W']:+.1f}, with minus online {m['N']-m['O']:+.1f}, same version differs by {own:.1f}" if len(m) == 3 else ' | incomplete')
if __name__ == '__main__':
    x = read('== O 1\na-b  12.00 ms (11 to 13)\n== W 1\na-b 12.5 ms (1 to 2)\n== N 1\na-b 14.00 ms (1 to 2)\n== N 1\na-b 15.00 ms (1 to 2)'); assert x == {'a-b': {'O': [12.0], 'W': [12.5], 'N': [14.0, 15.0]}} and '+2.0' in line('a-b', x['a-b'])
    for n, d in read(open(sys.argv[1]).read()).items(): print(line(n, d))
