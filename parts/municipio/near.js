// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Município in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { meet } from '../comercio/near.js';
import { wearModel } from '../walls/wear.js';
import { glaze } from '../windows/glass.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
// rain runs below the ministry's cornice, band, hoods and sills, damp foot (photo 784). The city hall has the same stone and stays as it is
const stained = g => wearModel(g, o => o.material.name === 'municipio_minist' ? { much: .7, kind: 'plaster', ground: -6.2 } : o.material.name === 'municipio_lioz' && /ministry/.test(o.name) && { much: .8, kind: 'stone', ground: -6.2 });
const FLOOR = /^municipio_plain_(asphalt|sett|calcada|steps)/, PIECES = ['part', 'things'], eye0 = new THREE.Vector3(-185, 0, 613);

export async function addMunicipio(scene, kit) {
  const [houses, roofs, walk, light, feet] = await Promise.all([json('./data/houses.json'), json('./data/roofs.json'), json('./data/walk.json'), kit.load('municipio/far.glb', { join: true, dress: stained }), kit.load('municipio/floor.glb')]);
  const dressed = g => { stained(g); glaze(g, { across: 60, match: /^municipio_glass$/, defines: kit.defines }); };      // 60: metres over the square between ministry, city hall and rows
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  const rows = addRows(scene, houses, { near: 14, dense: true, wear: 1, windows: 60, roofs }), free = g => kit.drop(g); scene.add(light, feet);
  let real = null, floor = null, job = 0, gone = false, wait = 0, quiet = false;
  // the heights just outside our open borders: a street that takes the simple city's place changes them. quiet: our own edge must not answer for the ground beyond it
  const outside = () => walk.open.map(([ax, ay, bx, by]) => { const l = .3 / Math.hypot(bx - ax, by - ay); return [.1, .5, .9].map(t => Math.round((kit.ground(ax + (bx - ax) * t + (by - ay) * l, ay + (by - ay) * t - (bx - ax) * l)?.z ?? 99) * 50)); }).join(), fit = o => { quiet = true; meet(o, walk.open, kit.ground); quiet = false; };
  let known = outside(); fit(feet);
  let ground = kit.floor(feet, FLOOR, kinds);      // the net you walk on stays the plain one; the detailed floor has the same corners
  return {
    ground: (x, y, top) => quiet ? null : ground(x, y, top), walls: [...rows.walls, ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, got = await Promise.all(PIECES.map(n => kit.load(`municipio/${n}.glb`, { dress: dressed, join: n === 'things' }))); await rows.full(eye); if (gone || my !== job) return got.forEach(free);
      real = got; floor = got[0].getObjectByName('municipio_pave'); fit(floor); scene.add(...got); light.visible = feet.visible = false;
    },
    light() { job++; real?.forEach(free); real = null; rows.light(); light.visible = feet.visible = true; },
    update(eye, dt) {
      if ((wait -= dt) < 0) {      // the streets around arrive on their own
        wait = 1; const n = outside();
        if (n !== known) { known = n; fit(feet); if (real) fit(floor); ground = kit.floor(feet, FLOOR, kinds); }
      }
      return !!rows.update(eye);
    },
    dispose() { gone = true; this.light(); rows.dispose(); free(light); free(feet); },
  };
}
