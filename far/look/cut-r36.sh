# the cut for r36 in a copy, far/ stays the online city: python3 tools/slot.py sh far/look/cut-r36.sh <place> <place> ...    (the places that come new into the package; OUT=far-r37 for another folder; FAR="parque luz alvalade" for their light versions from afar)
cd "$(dirname "$0")/../.." || exit 1
N=far/cache/next/${OUT:-far-r36} R="uv run -q --with numpy --with shapely>=2.1 --with triangle python"
mkdir -p $N && rsync -a --delete --exclude cache --exclude look --exclude shots --exclude __pycache__ --exclude above.js --exclude data/hide.json far/ $N/ && { [ -e $N/cache ] || ln -s ../../../cache $N/cache; } || exit 1
cp far/cache/uncut/*.tile $N/tiles/ && cp far/cache/uncut/index.json $N/data/ || exit 1
# Sao Vicente from afar: its line in the list and the plain houses and ground under it
python3 - "$N" "$@" <<'P' || exit 1
import json, os, pathlib, sys
n = pathlib.Path(sys.argv[1]); new = sys.argv[2:]; root = pathlib.Path('.')
s = (root / 'far/above.js').read_text(); a = "  ['/parts/panteao/far.js', 'addFarPanteao', [1240, -272], Infinity],\n"
if 'sao_vicente' in new and 'sao_vicente' not in s: assert s.count(a) == 1; s = s.replace(a, a + "  ['/parts/sao_vicente/far.js', 'addFarSaoVicente', [1000, -223], 3000],\n")
FAR = {'parque': ('Parque', [-626, 1883]), 'luz': ('Luz', [-2401, 5326]), 'alvalade': ('Alvalade', [-134, 5581])}  # as in small-above.js; the stadiums' own ground is in their small cities
for k in os.environ.get('FAR', '').split(): assert k not in s and s.count(a) == 1; s = s.replace(a, a + f"  ['/parts/{k}/far.js', 'addFar{FAR[k][0]}', {FAR[k][1]}, 3000],\n")
(n / 'above.js').write_text(s)
h = (root / 'far/data/hide.json').read_text(); a = '"panteao": {'
if 'sao_vicente' in new and 'sao_vicente' not in json.loads(h)['stands']: assert h.count(a) == 1; h = h.replace(a, '"sao_vicente": {"place": "sao_vicente"}, ' + a)
if 'parque' in os.environ.get('FAR', '').split(): assert h.count(a) == 1; h = h.replace(a, '"parque": {"place": "parque"}, ' + a)
json.loads(h); (n / 'data/hide.json').write_text(h)
old = json.loads((root / 'app/places.json').read_text()); (n / 'cut-places.json').write_text(json.dumps(old + [p for p in new if p not in old]))
print(len(old), 'places online,', [p for p in new if p not in old], 'new')
P
$R $N/stands.py && $R $N/cutlines.py $N parts $N/cut-places.json && $R $N/columns.py $N && $R $N/hidden.py $N || exit 1
(cd $N && cat tiles/* data/* | shasum -a 256 | cut -c1-12 | sed 's/^/whole city: /' && shasum -a 256 above.js data/hide.json data/stands.json data/index.json cutlines.py | cut -c1-12,65-)
