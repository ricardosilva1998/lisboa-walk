// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// CHROME: draws on the MacBook
import {URL0,sleep,D,until} from './lib.mjs'; import {launch} from './s5lib.mjs';
const b=await launch(), p=await (await b.newContext({viewport:{width:1920,height:1080}})).newPage(); await p.goto(URL0,{waitUntil:'commit'}); await until(p,()=>window.menu?.open&&menu.screen=='start'&&window.walk&&!document.querySelector('.loading'),180000); await sleep(3000); await p.screenshot({path:D+'s5/start.jpg',type:'jpeg'});
await p.evaluate(()=>document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=map]').click()); await sleep(5000); await p.screenshot({path:D+'s5/map0.jpg',type:'jpeg'}); await p.mouse.move(960,540); for(let i=0;i<5;i++){ await p.mouse.wheel(0,400); await sleep(600);} await sleep(3000); await p.screenshot({path:D+'s5/map1.jpg',type:'jpeg'}); await b.close(); process.exit(0);
