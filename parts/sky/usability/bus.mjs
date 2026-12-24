// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A bus or tram at given places of its line, seen from beside the road: ROOT=site OUT=folder node bus.mjs 736:717 736:759 ...   (line:number of the point in parts/vehicles/traffic.json)
import {URL0,sleep,D,tell,until} from './lib.mjs'; import {launch} from './s5lib.mjs'; import fs from 'fs';
const out=D+'bus/'; fs.mkdirSync(out,{recursive:true}); const b=await launch(), p=await (await b.newContext({viewport:{width:1280,height:720}})).newPage(), errs=[]; tell(p,errs); p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
const L=JSON.parse(fs.readFileSync(new URL('../../vehicles/traffic.json',import.meta.url))).lines;
await p.goto(URL0,{waitUntil:'commit'}); await until(p,()=>window.menu?.open&&menu.screen=='start'&&window.walk&&!document.querySelector('.loading'),180000); await p.evaluate(()=>document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if(await until(p,()=>!menu.open,300000)<0) throw new Error('never landed');
for(const a of process.argv.slice(2)){ const [line,i]=a.split(':'), q=L[line].points, k=+i, s=q.slice(1,k+1).reduce((n,v,j)=>n+Math.hypot(v[0]-q[j][0],v[1]-q[j][1]),0), [x,y]=q[k], [u,w]=q[k+3], d=Math.hypot(u-x,w-y), nx=(w-y)/d, ny=-(u-x)/d;
  const go=o=>p.evaluate(([x,y,a,b])=>{ walk.land({x,y,look:[a,b,(walk.spot(x,y)?.z??walk.where().z??0)+1.6]}); return !!walk.spot(x,y) },[x+nx*o+(u-x)/d*9,y+ny*o+(w-y)/d*9,x,y]);
  await go(9); await sleep(15000); let o=9; for(const t of [9,7,11,-9,-11,13]) if(await go(t)){ o=t; break } await sleep(3000);
  const put=()=>p.evaluate(([line,s])=>{ const V=(window.city??window.joined.city).square.town.spots.all.find(p=>p.folder=='vehicles').up, T=V.run.trams.filter(t=>t.line==line).sort((a,b)=>Math.abs(a.s-s)-Math.abs(b.s-s)), t=T[0]; if(!t) return 'no '+line; for(const o of T.slice(1)) if(Math.abs(o.s-s)<60) o.s+=90; const k=V.trams.find(o=>o.t===t).T().stops.findIndex(q=>q>s+.1); Object.assign(t,{s,v:0,stands:3,doors:0,hold:0,stop:k}); return 'line length '+(V.trams.find(o=>o.t===t).T().length??'?') },[line,s]);
  const r=await put(); await sleep(6000); await put(); await sleep(700); await p.screenshot({path:`${out}${line}-${i}.jpg`,type:'jpeg',quality:88}); console.log(a,'s',s.toFixed(1),'at',x.toFixed(1),y.toFixed(1),'seen from',o,'m aside;',r) }
console.log('errors',JSON.stringify(errs.slice(0,5))); await b.close(); process.exit(0);
// CHROME: tools/slot.py looks for that word here before it gives a place on the MacBook
