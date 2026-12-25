# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys,os,subprocess,pathlib
sys.path.insert(0,'tools')
for tag,site in (('r36a8new','parts/ground/cache/r38t/site'),('r36a8','parts/sky/cache/w/r36a8/.public/site')):
    os.environ['WALK']=os.getcwd()+'/'+site; sys.modules.pop('seams',None); import seams
    for p in ('restauradores','alecrim'):
        out=pathlib.Path('parts/roads_plan/cache/seams')/f'{p}-{tag}'; out.mkdir(parents=True,exist_ok=True)
        print(p,tag,subprocess.call(['python3','tools/slot.py','--pics','node','tools/seams.mjs','--place',p,'--places',','.join([p,*seams.neighbours(p)]),'--out',str(out.resolve()),'--shots','0']),flush=True)
