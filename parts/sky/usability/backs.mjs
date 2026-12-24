// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Which houses get another depth from a new parts/chiado/rows.js than from the one in a packed site: node parts/sky/usability/backs.mjs (no browser). Then look at them: VIEWS=... compare.mjs
import fs from 'fs';
const L='', O=L+'parts/sky/cache/usability/try/r31-rest/';
const take=f=>{ const t=fs.readFileSync(f,'utf8').split('\n'), a=t.findIndex(l=>/^export function prepare/.test(l)); let b=a; while(t[b]!=='}') b++; let c0=t.findIndex(l=>/^export function complete/.test(l)), c1=c0; while(t[c1]!=='}') c1++;
  const helpers=t.slice(0,c0).filter(l=>/^(export )?(const|function)/.test(l)&&!/new THREE/.test(l)).join('\n');
  return {src:[helpers,...t.slice(c0,c1+1),...t.slice(a,b+1)].join('\n').replace(/^export /gm,'')} };
const need=take(L+'parts/chiado/rows.js').src; if(process.argv[2]==='src'){ console.log(need.slice(0,1500)); process.exit() }
const mk=f=>new Function('random',take(f).src+'\nreturn prepare')(s=>{let a=(typeof s=='number'?s:[...String(s)].reduce((h,c)=>h*31+c.charCodeAt(0)|0,7))>>>0;return()=>(a=(a*1664525+1013904223)>>>0)/4294967296}); const N=mk(L+'parts/chiado/rows.js'), P=mk(O+'parts/chiado/rows.js');
for(const pl of ['martim_moniz','figueira','sao_domingos','restauradores','fanqueiros','madalena','cais_do_sodre','avenida','carmo_streets','chiado']){ let d; try{ d=JSON.parse(fs.readFileSync(O+`parts/${pl}/data/houses.json`)) }catch{ console.log(pl,'no houses.json'); continue }
  const H=Array.isArray(d)?d:d.houses??d.fronts??Object.values(d).find(Array.isArray); try{ const n=N(structuredClone(H)), p=P(structuredClone(H)), ch=n.map((f,i)=>[f,p[i].cut[2],f.cut[2]]).filter(([,a,b])=>Math.abs(a-b)>.3).sort((x,y)=>(x[2]-x[1])-(y[2]-y[1]));
    console.log(pl,H.length,'fronts,',ch.length,'changed'); for(const [f,a,b] of ch.slice(0,pl=='martim_moniz'?30:4)) console.log('  ',f.id,'mid',((f.a[0]+f.b[0])/2).toFixed(0),((f.a[1]+f.b[1])/2).toFixed(0),'depth',a.toFixed(1),'->',b.toFixed(1),'foot',Math.min(...f.z).toFixed(1)) }catch(e){ console.log(pl,e.message) } }
