// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// made by parts/baixa_cross/build.py
// for the packer: load('cross_assuncao_east/floor.glb') load('cross_assuncao_east/part.glb') './data/houses.json' './data/walls.json'
import { cross } from '../baixa_cross/cross.js';
const make = cross('cross_assuncao_east');
export const addCrossAssuncaoEast = async (scene, kit) => { const up = await make(scene, kit); return { ground: up.ground, walls: up.walls, posts: up.posts, update: eye => up.update(eye), dispose: () => up.dispose() }; };      // no full(): the finished ground stands from the start and there are no houses, so this crossing leaves its seat among the two places in full to a street (Rua dos Douradores, 24 December)
