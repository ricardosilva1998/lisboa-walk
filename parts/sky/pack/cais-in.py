# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 -I parts/sky/pack/cais-in.py <package>: Cais do Sodré's exits and fence from the frozen copy into a package, as publish/build.py would: the _public models under the ordinary names, never the ones with real names
import hashlib,json,re,shutil,struct,sys
R=''; F=R+'parts/cais_do_sodre/cache/handin-1225/'; S=R+f'parts/sky/cache/w/{sys.argv[1]}/.public/site/parts/'
h=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:12]; L=[l.split() for l in open(F+'SUMS.txt') if l.strip()]; assert len(L)==17
for s,n in L: assert h(F+n)==s,(n,h(F+n))
names={n for s,n in L}
for n in sorted(names):
  if n.endswith('_public.glb'): continue
  src=n[:-4]+'_public.glb' if n[:-4]+'_public.glb' in names else n
  if n.endswith('.glb'):
    b=open(F+src,'rb').read(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]); bad=[x['name'] for x in j['nodes'] if x.get('name','').startswith('brand_') or x.get('name','').endswith('_standin_stone')]; assert not bad,(src,bad)
  if n.endswith('place.json'):
    old=json.load(open(S+n)); new=json.load(open(F+n)); new['early']=old['early']; print(n,'keys changed',[k for k in new if new[k]!=old.get(k)],'gone',[k for k in old if k not in new],'early',old['early']); open(S+n,'w').write(json.dumps(new)); continue
  if n.endswith('.js'): assert "has('nobrands')" not in open(F+n).read(),n
  shutil.copyfile(F+src,S+n); print(h(S+n),src,'->',n)
