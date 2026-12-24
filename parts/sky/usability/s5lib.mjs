// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import {chromium} from './lib.mjs'; import {spawn} from 'child_process';
export async function launch(){ const args=['--headless=new','--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist','--mute-audio','--no-first-run','--window-size=1920,1080','--disable-background-timer-throttling','--disable-renderer-backgrounding'];
  if(!process.env.CHROME){ const b=await chromium.launch({channel:'chrome',headless:true,args:args.slice(1,4)}); console.log('where this Mac'); return b; }
  const kid=spawn(process.env.CHROME,args,{stdio:['ignore','ignore','pipe']});
  const url=await new Promise((ok,no)=>{ let t=''; kid.stderr.on('data',d=>{ t+=d; const m=t.match(/ws:\/\/\S+/); if(m) ok(m[0]) }); kid.on('exit',()=>no(new Error(t.slice(-300)))); setTimeout(()=>no(new Error('no browser '+t.slice(-300))),120000); });
  const b=await chromium.connectOverCDP(url); console.log('where MacBook'); const close=b.close.bind(b); b.close=async()=>{ await close(); kid.kill(); }; return b; }
