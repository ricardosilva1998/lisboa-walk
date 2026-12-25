# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 -I parts/sky/pack/carry-in.py <old base> <new site> <package> <copy's name>: a copy of the package with everything <new> changed since <old base>, merged by statement; the places that clash are printed and left as the package has them. swapL: the small map about 30 times a second
import os,re,sys,subprocess,tempfile
W='parts/sky/cache/w/'; site=lambda n:W+n+'/.public/site/'; base,new,pack,out=sys.argv[1:]
assert not os.path.exists(W+out),out+' is there already'; subprocess.run(['cp','-cR',W+pack,W+out],check=True)
STAMP=rb'20261\d{7}'; mine=re.search(STAMP,open(site(pack)+'app/rossio.js','rb').read())[0]
def read(n,p): f=site(n)+p; return re.sub(STAMP,b'STAMP',open(f,'rb').read()) if os.path.exists(f) else None
cut=lambda b:re.sub(rb'([;{},])',rb'\1'+b'\x01\n',b); join=lambda b:b.replace(b'\x01\n',b'')
for d,_,fs in os.walk(site(new)):
  for f in fs:
    p=os.path.relpath(os.path.join(d,f),site(new)); b,c=read(base,p),read(new,p)
    if b==c or p=='app/first-data.js': continue
    a=read(pack,p)
    if a==c: print('same ',p); continue
    if a is None or a==b: r=c; print('copy ',p)
    else:
      with tempfile.TemporaryDirectory() as t:
        for n,x in zip('abc',(a,b,c)): assert join(cut(x))==x; open(t+'/'+n,'wb').write(cut(x))
        m=subprocess.run(['git','merge-file','-p','-q','--diff3',t+'/a',t+'/b',t+'/c'],capture_output=True); print('merge',p,m.returncode,'clash')
        def clash(m): print('   PACKAGE',join(m[1]).decode()[:700],'\n   BASE   ',join(m[2]).decode()[:500],'\n   OURS   ',join(m[3]).decode()[:900]); return m[1]
        r=join(re.sub(rb'<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',clash,m.stdout,flags=re.S)); assert b'\x01' not in r
    if p=='menu/menu.js':
      r,n=re.subn(rb'if \((set\.mini|!box\.hidden)\) sheet\.mini\(box, w\);',rb'if (\1 && now - mapped > 30) { mapped = now; sheet.mini(box, w); }',r); assert n==1; assert r.count(b'flown = 0, styled')==1; r=r.replace(b'flown = 0, styled',b'flown = 0, mapped = 0, styled')
    q=site(out)+p; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(r.replace(b'STAMP',mine))
