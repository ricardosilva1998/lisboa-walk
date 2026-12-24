// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua dos Douradores as one place of three pieces; why: join.py
import { street } from './street.js';
export const FILES = ['north/place.json', 'north/data/houses.json', 'north/data/walls.json', 'north/data/roofs.json', 'north/data/things.json', 'mid/place.json', 'mid/data/houses.json', 'mid/data/walls.json', 'mid/data/roofs.json', 'south/place.json', 'south/data/houses.json', 'south/data/walls.json', 'south/data/roofs.json']; // what street.js reads; publish/build.py finds the files by these names
export const addDouradores = async (scene, kit) => {
  const pieces = await Promise.all(['north', 'mid', 'south'].map((p) => street(p)(scene, kit)));
  return {
    ground: (x, y, top) => pieces.map((p) => p.ground(x, y, top)).filter(Boolean).sort((a, b) => b.z - a.z)[0] ?? null,
    posts: pieces.flatMap((p) => p.posts), walls: pieces.flatMap((p) => p.walls),
    full: (eye) => Promise.all(pieces.map((p) => p.full(eye))),
    light: () => pieces.forEach((p) => p.light()),
    update: (eye) => pieces.map((p) => p.update(eye)).some(Boolean),
    dispose: () => pieces.forEach((p) => p.dispose()),
  };
};
