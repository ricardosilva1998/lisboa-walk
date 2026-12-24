// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Milliseconds a frame in the finished game, not capped by the screen: ROOT=site [SWAP=other part.glb of the fountain] node ms.mjs [rim,landing]      only with tools/slot.py --web (msrun.sh does it). Same cameras, page size and city.bench() as parts/fountain/view.mjs --bench, so the numbers can be compared with parts/fountain/NOTES.md; here every place of the package stands as well. Limit 18
import {URL0,sleep,tell,until,places} from './lib.mjs'; import {launch} from './s5lib.mjs'; import {loadavg} from 'os';
const CAMS={landing:{pos:[12,-65,1.7],look:[-5,-20,5],mm:26},rim:{pos:[7.6,-57.6,1.75],look:[.1,-50.5,2.6],mm:28}}, errs=[]; let swapped=0;
const b=await launch(), c=await b.newContext({viewport:{width:1280,height:853}}), p=await c.newPage(); tell(p,errs); p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
if(process.env.SWAP) await p.route('**/parts/fountain/part.glb*',r=>{ swapped++; r.fulfill({path:process.env.SWAP,contentType:'model/gltf-binary'}) });
await p.goto(URL0,{waitUntil:'commit'}); await until(p,()=>window.menu?.open&&menu.screen=='start'&&window.walk&&!document.querySelector('.loading'),180000); await p.evaluate(()=>document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if(await until(p,()=>!menu.open,300000)<0) throw new Error('never landed');
if(process.env.SWAP&&!swapped) throw new Error('the fountain file was not swapped');
await p.evaluate(()=>{ window.C=window.city??window.joined.city }); await sleep(20000); await until(p,()=>!C.square.pictures?.().waiting,60000);
for(const n of (process.argv[2]??'rim,landing').split(',')){ await p.evaluate(v=>C.setCamera(v),CAMS[n]); await sleep(4000); await p.evaluate(()=>C.bench(60)); const ms=[]; let s; for(let i=0;i<3;i++){ s=await p.evaluate(()=>C.bench(120)); ms.push(s.msPerFrame) } ms.sort((x,y)=>x-y);
  console.log(ms[1]<=18?'ok   ':'OVER ',n.padEnd(8),ms[1].toFixed(2)+' ms a frame (three readings '+ms.map(v=>v.toFixed(2)).join(', ')+'),',(s.triangles/1e6).toFixed(2)+' M triangles,',s.calls+' calls, load',loadavg()[0].toFixed(1)) }
console.log('places',JSON.stringify(await p.evaluate(places)),'errors',JSON.stringify([...new Set(errs)].slice(0,4))); await b.close(); process.exit(0);
