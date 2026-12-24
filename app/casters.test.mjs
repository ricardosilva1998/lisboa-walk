// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node app/casters.test.mjs: of the kinds that share one shadow material, each must follow one with the other `isInstancedMesh`, or three.js does not make it
import assert from 'assert'; import { casters } from './casters.js';
const shared = casters().children.filter(o => !o.material.alphaTest), kinds = shared.map(o => [!!o.isInstancedMesh, !!o.material.map, o.material.side, o.material.shadowSide].join());
assert(new Set(kinds).size === 12 && kinds.length === 12); shared.forEach((o, i) => i && assert(!!o.isInstancedMesh !== !!shared[i - 1].isInstancedMesh)); console.log('casters ok');
