# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 -I parts/sky/pack/carry.py <old base> <new site> <package...>: which files of <new> go into each package: "copy" (package still has the base's file), "merge" (it changed the file itself; + how many pieces clash), "same"
import os,re,sys,subprocess,tempfile
W='parts/sky/cache/w/'; site=lambda n:W+n+'/.public/site/'
def read(n,p):
  f=site(n)+p
  return re.sub(rb'20261\d{7}',b'STAMP',open(f,'rb').read()) if os.path.exists(f) else None
base,new,*packs=sys.argv[1:]; files=[]
for d,_,fs in os.walk(site(new)):
  for f in fs:
    p=os.path.relpath(os.path.join(d,f),site(new)); q=site(base)+p
    if os.path.exists(q) and os.path.getsize(q)==os.path.getsize(site(new)+p) and not p.endswith(('.js','.css','.html','.json')): continue
    if read(base,p)!=read(new,p): files.append(p)
split=lambda b:re.sub(rb'([;{},])(?!\n)',rb'\1\n',b)      # long lines: merge by statement
for p in sorted(files):
  row=[]
  for k in packs:
    a,b,c=read(k,p),read(base,p),read(new,p)
    if a==c: row.append('same'); continue
    if a==b: row.append('copy' if b is not None else 'new'); continue
    if a is None or b is None: row.append('MISSING/BOTH NEW'); continue
    with tempfile.TemporaryDirectory() as t:
      for n,x in zip('abc',(a,b,c)): open(t+'/'+n,'wb').write(split(x))
      r=subprocess.run(['git','merge-file','-p','-q',t+'/a',t+'/b',t+'/c'],capture_output=True); row.append(f'merge, {r.returncode} clash')
  print(f'{p:34}',*(f'{x:18}' for x in row))
