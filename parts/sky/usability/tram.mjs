// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A visitor and the trams: ROOT=site OUT=folder node tram.mjs <test>:<street> ...      tests: side (walk against a standing tram), pass (walk against one that passes), rails (stand on the rails, then step off), close (stand still 1.75 m from the middle of the rails while one passes)      streets: comercio, prata
// CHROME: draws on the MacBook. The trams come by themselves, as for a visitor: up to 6 minutes each. gap: metres from the eye to the nearest body, below 0 is inside it
import {URL0,sleep,D,tell,until} from './lib.mjs'; import {launch} from './s5lib.mjs'; import fs from 'fs';
const STREET={comercio:[10,-660.5,90],prata:[107.3,-301.4,150]}, out=D+'tram/', errs=[]; fs.mkdirSync(out,{recursive:true});
const b=await launch(), c=await b.newContext({viewport:{width:1280,height:720}}), p=await c.newPage(); tell(p,errs); p.on('pageerror',e=>errs.push(e.message.slice(0,200))); p.on('console',m=>{ if(m.type()=='error') errs.push(m.text().slice(0,200)) });
await p.goto(URL0,{waitUntil:'commit'}); await until(p,()=>window.menu?.open&&menu.screen=='start'&&window.walk&&!document.querySelector('.loading'),180000); await p.evaluate(()=>document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); console.log('landed',await until(p,()=>!menu.open,300000)>=0); await p.mouse.click(640,360);
await p.evaluate(()=>{ const y=window.city??window.joined?.city; window.T={
  all:()=>((y.square?.town??y.town)?.spots?.all.find(q=>q.folder=='vehicles')?.up?.trams)??[],
  gap:(o,x,y)=>o.p&&o.parts?.length?Math.min(...o.parts.map(([p,u,[back,front,side]])=>{ const f=(x-p[0])*u[0]+(y-p[1])*u[1], l=(y-p[1])*u[0]-(x-p[0])*u[1]; return Math.max(back-f,f-front,Math.abs(l)-side) })):1e9,
  near(){ const w=walk.where(); let best=[1e9,null]; for(const o of T.all()){ const g=T.gap(o,w.x,w.y); if(g<best[0]) best=[g,o] } return best },
  rail(x,y){ let best=[1e9]; for(const o of T.all()){ const K=o.T(); for(let s=0;s<K.length;s+=1){ const [a,e]=K.at(s), d=Math.hypot(a-x,e-y); if(d<best[0]) best=[d,K,s] } } const [,K,s]=best, a=K.at(s), e=K.at(s+1), l=Math.hypot(e[0]-a[0],e[1]-a[1]); return {at:a,u:[(e[0]-a[0])/l,(e[1]-a[1])/l]} },
  beside(at,u,m){ for(const k of [1,-1]){ const x=at[0]-u[1]*m*k, y=at[1]+u[0]*m*k; if(walk.spot(x,y)) return [x,y] } return null },
  key(code,on){ dispatchEvent(new KeyboardEvent(on?'keydown':'keyup',{code,bubbles:true})) }, log:[], on:false,
  put([x,y],[a,e]){ walk.land({x,y,look:[a,e,(walk.spot(x,y)?.z??0)+1.6]}) } };
  const f=()=>{ if(T.on){ const w=walk.where(), [g,o]=T.near(); T.log.push([+(performance.now()/1000).toFixed(2),+w.x.toFixed(2),+w.y.toFixed(2),+w.z.toFixed(2),+g.toFixed(2),o?+o.t.v.toFixed(2):null,o?.t.line??null]) } requestAnimationFrame(f) }; requestAnimationFrame(f) });
const shot=n=>p.screenshot({path:out+n+'.jpg',type:'jpeg',quality:82}).catch(()=>{}), key=(k,on)=>p.evaluate(([k,on])=>T.key(k,on),[k,on]), log=()=>p.evaluate(()=>{ T.on=false; const l=T.log; T.log=[]; return l }), start=()=>p.evaluate(()=>{ T.log=[]; T.on=true });
const moved=l=>+Math.max(...l.map(q=>Math.hypot(q[1]-l[0][1],q[2]-l[0][2]))).toFixed(2), LONG=360000;
// after the test: can the visitor walk away? the longest way of four directions
const away=async()=>{ let far=0; for(const k of ['KeyS','KeyA','KeyD','KeyW']){ await start(); await key(k,true); await sleep(2500); await key(k,false); far=Math.max(far,moved(await log())); if(far>2) break } return far };
for(const a of process.argv.slice(2)){ const [test,street]=a.split(':'), [x,y,R]=STREET[street], name=test+'-'+street, say=(ok,what)=>console.log(ok?'ok   ':'FAIL ',name,JSON.stringify(what));
  await p.evaluate(([x,y])=>walk.land({x,y,look:[x+10,y,2]}),[x,y]); await until(p,([x,y])=>!!walk.spot(x,y)&&T.all().length>0,60000,[x,y]); await sleep(5000);
  if(!await p.evaluate(()=>T.all().length)){ say(false,'no trams on this page'); continue }
  if(test=='side'){
    const at=async()=>p.evaluate(([x,y,R])=>{ const o=T.all().find(o=>o.p&&o.t.v===0&&o.t.stands>.5&&o.t.stands<9&&Math.hypot(o.p[0]-x,o.p[1]-y)<R); if(!o) return false; const q=T.beside(o.p,o.u,4.5); if(!q) return false; T.put(q,o.p); return true },[x,y,R]);
    let ok=false; for(const t=Date.now(); Date.now()-t<LONG&&!ok; await sleep(300)) ok=await at(); if(!ok){ say(false,'no tram stood here in 6 minutes'); continue }
    await sleep(700); await start(); await key('KeyW',true); await sleep(4000); await shot(name); await key('KeyW',false); const l=await log(), g=l.map(q=>q[4]); say(Math.min(...g)>0&&moved(l)>1.5,{line:l[0][6],gap_at_the_start:g[0],smallest_gap:Math.min(...g),walked:moved(l),tram_speed:Math.max(...l.map(q=>q[5]))});
  } else {
    const side=test=='rails'?0:test=='close'?1.75:3.2;
    const put=await p.evaluate(([x,y,side,test])=>{ const r=T.rail(x,y), q=side?T.beside(r.at,r.u,side):r.at; if(!q) return null; T.put(q,test=='pass'?r.at:[q[0]-r.u[0]*10,q[1]-r.u[1]*10]); return {q,rail:r.at,u:r.u} },[x,y,side,test]); if(!put){ say(false,'no free place beside the rails'); continue }
    await sleep(1500); const w0=await p.evaluate(()=>walk.where());
    const come=await until(p,m=>{ const [g,o]=T.near(); return m<0?g<.1||g<8&&o.t.v<.05:g<m&&(o.t.v>.8||m>5) },LONG,test=='rails'?-1:test=='pass'?3.6:9); if(come<0){ say(false,'no tram came in 6 minutes'); await shot(name); continue }
    await start();
    if(test=='pass'){ await key('KeyW',true); await sleep(1500); await shot(name); await sleep(4500); await key('KeyW',false); const l=await log(), g=l.map(q=>q[4]), hit=l.filter(q=>q[4]<.6); say(Math.min(...g)>0,{line:l[0][6],smallest_gap:Math.min(...g),tram_speed_when_touching:hit.length?Math.max(...hit.map(q=>q[5])):'never touched',biggest_jump_in_one_frame:+Math.max(...l.slice(1).map((q,i)=>Math.hypot(q[1]-l[i][1],q[2]-l[i][2]))).toFixed(2),walked_away_m:await away()}) }
    if(test=='close'){ await sleep(3500); await shot(name); await until(p,()=>T.near()[0]>6,60000); const l=await log(), g=l.map(q=>q[4]), far=moved(l); say(Math.min(...g)>0&&far<.3,{line:l[0][6],smallest_gap:Math.min(...g),pushed_m:far,tram_speed_beside_me:Math.max(...l.filter(q=>q[4]<1.5).map(q=>q[5]),0),walked_away_m:await away()}) }
    if(test=='rails'){ await sleep(16000); await shot(name); const l=await log(), end=l.slice(-60), g=Math.min(...l.map(q=>q[4])), stood=Math.max(...end.map(q=>q[5]))<.05; await start(); await key('KeyD',true); await sleep(2500); await key('KeyD',false); await sleep(12000); const m=await log(); say(g>.3&&stood&&moved(l)<.3,{line:l[0][6],smallest_gap:g,tram_stood:stood,pushed_m:moved(l),stepped_off_m:moved(m),tram_goes_on:Math.max(...m.slice(-120).map(q=>q[5]))>.3}) }
  } }
console.log('errors',JSON.stringify([...new Set(errs)].slice(0,6))); await b.close(); process.exit(0);
