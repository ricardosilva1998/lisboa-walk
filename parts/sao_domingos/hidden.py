# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What nobody sees from the Largo and the street, for the sky session: python3 parts/sao_domingos/hidden.py <log of walkview.mjs --probe who.js> -> table on the screen, all names in <log>.json
An object counts as hidden only if it had not one pixel in any view of its group in which it was drawn."""
import json, re, sys
GROUPS = {'Largo': ['church', 'photo19', 'photo98', 'photo1471', 'ginjinha', 'memorial', 'cross', 'terrace', 'rossio', 'portal', 'capital', 'palace'], 'street': ['street', 'coliseu', 'politeama', 'back', 'hotel', 'door', 'polfront', 'colfront', 'alentejo']}
view, got = None, {}
for l in open(sys.argv[1]):
    if m := re.match(r'^(\w+) +[\d.]+ M / \d+', l): view = m[1]
    elif l.startswith('  JSON ') or l.startswith('JSON '): got[view] = json.loads(l.split('JSON ', 1)[1])
save = {}
for g, views in GROUPS.items():
    seen, by = {}, {}
    for v in views:
        here = {}
        for e in got.get(v, []): h = here.setdefault((e['w'], e['k']), [0, 0, 0]); h[0] += e['px']; h[1] += e['t']; h[2] += e['d']      # several objects may share a name
        for k, (px, t, d) in here.items(): s = seen.setdefault(k, dict(px=0, t=0, d=0, n=0)); s['px'] += px; s['t'] = max(s['t'], t); s['d'] = max(s['d'], d); s['n'] += 1
    hid = sorted(((k, s) for k, s in seen.items() if not s['px'] and not k[0].startswith('sao_')), key=lambda q: -q[1]['t'] / 3e3 - q[1]['d'])
    for (w, k), s in hid: b = by.setdefault(w, [0, 0]); b[0] += s['t']; b[1] += s['d']
    print(f'## {g}: {len([v for v in views if v in got])} views, {len(hid)} objects of others never seen'); [print(f'  {w}: {t / 1e3:.0f} k triangles, {d} draws') for w, (t, d) in sorted(by.items(), key=lambda q: -q[1][0])]; [print(f'    {s["t"] / 1e3:6.1f} k / {s["d"]}  in {s["n"]} views  {w} : {k}') for (w, k), s in hid[:25]]
    save[g] = [dict(owner=w, name=k, triangles=s['t'], draws=s['d'], views=s['n']) for (w, k), s in hid]
json.dump(save, open(sys.argv[1] + '.json', 'w'), indent=1)
