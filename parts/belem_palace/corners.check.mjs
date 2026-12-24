// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Fronts whose windows are closed by the side wall of another front: mostly a missing `corner` in houses.json (parts/chiado/houses.py sets it).   node parts/belem_palace/corners.check.mjs [parts/<place>/data/houses.json]
// shortcut: windows are taken as evenly spread and bays, floors and roofs are ignored; good enough to find the fronts, look at the page for the rest. Exit code 1 when there are any.
import { readFileSync } from 'node:fs';
const l=JSON.parse(readFileSync(process.argv[2]??new URL('data/houses.json',import.meta.url))).filter(f=>f.a&&f.b).map(f=>({deep:11,...f,z:[f.z??0].flat()}));
const seg=(p,a,b)=>{const u=b[0]-a[0],v=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v||1)));return Math.hypot(a[0]+t*u-p[0],a[1]+t*v-p[1]);};
const F=l.map(f=>{const L=Math.hypot(f.b[0]-f.a[0],f.b[1]-f.a[1]),d=[(f.b[0]-f.a[0])/L,(f.b[1]-f.a[1])/L],o=[d[1],-d[0]];return{...f,L,d,o};});
for(const f of F){const u=f.d,at=p=>[(p[0]-f.a[0])*u[0]+(p[1]-f.a[1])*u[1],(p[1]-f.a[1])*u[0]-(p[0]-f.a[0])*u[1]],lines=F.filter(g=>g!==f&&Math.hypot(g.a[0]-f.a[0],g.a[1]-f.a[1])<g.L+f.L+9).map(g=>[at(g.a),at(g.b)]);
 const cot=(y,d)=>d>.3?Math.min(3,Math.max(0,y/d)):0;f.cut=[0,0,f.deep];for(const g of F)if(g!==f){if(Math.hypot(g.b[0]-f.a[0],g.b[1]-f.a[1])<.1)f.cut[0]=cot(...at(g.a));if(Math.hypot(g.a[0]-f.b[0],g.a[1]-f.b[1])<.1){const[y,d]=at(g.b);f.cut[1]=cot(f.L-y,d);}}
 for(const t of[.15,.5,.85])for(const[[p,d],[q,e]]of lines){const y=t*f.L,k=(y-p)/(q-p);if(k>0&&k<1&&d+(e-d)*k>.5)f.cut[2]=Math.min(f.cut[2],d+(e-d)*k);}}
const sides=F.flatMap(g=>[[g.a,0],[g.b,1]].filter(([,k])=>!g.corner?.[k]).map(([p,k])=>({id:g.id,k,top:g.top,z:Math.min(...g.z),a:p,b:(D=>{const w=(k?-1:1)*g.cut[k]*D;return[p[0]-g.o[0]*D+g.d[0]*w,p[1]-g.o[1]*D+g.d[1]*w]})(g.cut[2])})));
let n=0; for(const f of F){const c=Math.max(1,Math.round(f.L/3.1)),by=new Map();let hit=0;for(let i=0;i<c;i++){const y=(i+.5)*f.L/c,p=[f.a[0]+f.d[0]*y+f.o[0]*.06,f.a[1]+f.d[1]*y+f.o[1]*.06];const s=sides.find(s=>s.id!==f.id&&s.top>Math.max(...f.z)+2&&seg(p,s.a,s.b)<.25);if(s){hit++;by.set(s.id+(s.k?' right':' left'),1);}}if(hit){n++;console.log(f.id,`${hit} of ${c}`,[...by.keys()].join());}}
console.log('fronts with closed windows:',n,'of',F.length); process.exitCode=n?1:0;
