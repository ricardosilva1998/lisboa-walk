// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import {sleep,shot} from './lib.mjs';
export const where=p=>p.evaluate(()=>{const w=walk.where();return {x:w.x,y:w.y,z:w.z,h:Math.atan2(w.dx,w.dy),f:__f,t:performance.now(),scr:menu.screen,o:menu.open,lock:!!document.pointerLockElement}});
export async function turn(p,dh){ await p.evaluate(px=>{const el=document.pointerLockElement||document; const n=Math.max(1,Math.ceil(Math.abs(px)/60)); for(let i=0;i<n;i++) el.dispatchEvent(new MouseEvent('mousemove',{bubbles:true,movementX:Math.round(px/n),movementY:0}))},dh/0.0018); }
const norm=a=>Math.atan2(Math.sin(a),Math.cos(a));
export async function go(p,pts,{run=true,tag='w',every=8000,log=true,near=3,stuck=4000}={}){
  let T0=Date.now(), lastShot=0,n=0,res=[]; if(run) await p.keyboard.down('Shift'); await p.keyboard.down('w');
  for(const [i,[tx,ty]] of pts.entries()){ let best=1e9,bt=Date.now(),l=await where(p),s0=l,bad=false; 
    while(true){ const w=await where(p); const d=Math.hypot(tx-w.x,ty-w.y); if(d<near) break;
      if(d<best-0.3){best=d;bt=Date.now()} if(Date.now()-bt>stuck){ res.push({stuckAt:[+w.x.toFixed(1),+w.y.toFixed(1)],toward:[tx,ty],left:+d.toFixed(1)}); await shot(p,tag+'-stuck-'+i); bad=true; break; }
      const e=norm(Math.atan2(tx-w.x,ty-w.y)-w.h); if(Math.abs(e)>0.03) await turn(p,Math.max(-0.5,Math.min(0.5,e))*0.8);
      if(Date.now()-lastShot>every){ if(log) console.log(((Date.now()-T0)/1000).toFixed(1)+'s',w.x.toFixed(1),w.y.toFixed(1),w.z.toFixed(2),'fps',((w.f-l.f)*1000/(w.t-l.t)).toFixed(0),w.scr,w.lock?'lock':'nolock',tag+'-'+n); await shot(p,tag+'-'+String(n++).padStart(2,'0')); lastShot=Date.now(); l=await where(p); }
      await sleep(80); }
    const e=await where(p); if(bad) break; res.push({to:[tx,ty],s:+((e.t-s0.t)/1000).toFixed(1)}); }
  await p.keyboard.up('w'); if(run) await p.keyboard.up('Shift'); return res; }
