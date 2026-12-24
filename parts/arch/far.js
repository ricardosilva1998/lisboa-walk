// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Arco da Rua Augusta for views from away (from about 80 m): one mesh, 1 draw call, made by far.py.
//   import { addFarArch } from '/parts/arch/far.js';  const arch = await addFarArch(scene);      // in its place in the city; arch.visible = false hides it
// Works with any light, fog and shadow map of three.js. Our metres: x east, y north, z up are x, -z, y here. Level 0 is the pavement in the passage, 6.35 m under Rossio.
import { ShaderChunk, Group, DoubleSide } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
// volume: `shared` of /city/look.js. The arch then takes the light that the street's houses throw back, as they do; from the passage on to the south it is the open sky's again.
// ground: height of the passage floor in the page
// stones: courses and streaks painted by the shader, for the far version that has no pictures
// figure: 0, or how much deeper the painted shade of a carved figure gets
export function streetLight(material, volume, stones = false, ground = 0, figure = 0) {
  const from = 'vec3 getIBLIrradiance( const in vec3 normal ) {', chunk = ShaderChunk.envmap_physical_pars_fragment;
  if (volume && !chunk.includes(from)) volume = null;
  material.onBeforeCompile = (s) => {
    if (volume) for (const k of ['volR', 'volG', 'volB', 'axis']) s.uniforms[k] = volume[k];
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vArch;').replace('#include <project_vertex>', '#include <project_vertex>\nvArch = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vArch;\n#define GROUND ${ground.toFixed(3)}${BLOCKS} ${volume ? 'uniform sampler3D volR, volG, volB; uniform vec4 axis;' : ''}\n${stones || figure ? STONES : ''}`)
      .replace('#include <color_fragment>', '#include <color_fragment>' + (stones ? '\ndiffuseColor.rgb *= stones(vArch, diffuseColor.rgb);' : figure ? `\n{ float l = dot(diffuseColor.rgb, vec3(.3, .6, .1)); if (l > .1) diffuseColor.rgb *= mix(vec3(1.), vec3(.97, .95, .91) * pow(min(l / .74, 1.), ${figure.toFixed(2)}) * (1. - .05 * max(0., cloud(vec2((vArch.x + vArch.z) * 1.7, vArch.y * .35)) + .3)), smoothstep(.1, .2, l)); }` : ''))
      // so far away the page draws no sun shade: what the houses of the street shade stood out as white lines
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>' + (stones && volume ? '\nif (vArch.z < 627.4) { float sun = smoothstep(14., 19., vArch.y - GROUND); reflectedLight.directDiffuse *= sun; reflectedLight.directSpecular *= sun; }' : ''))
      // the sun passes the long fronts at under 2 degrees: the shadow map calls such a wall shaded, beyond its edge it was lit, and a straight line ran down the pier
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
#if NUM_DIR_LIGHTS > 0
  { float faces = smoothstep(.04, .12, dot(nonPerturbedNormal, directionalLights[0].direction)) ; if (faces > 0.) faces *= sunOpen(vArch, normalize((vec4(directionalLights[0].direction, 0.) * viewMatrix).xyz)); reflectedLight.directDiffuse *= faces; reflectedLight.directSpecular *= faces; }
#endif
#ifdef USE_COLOR_ALPHA      // alpha of the corners: the share of the sky that this spot sees (build.py, far.py); what is left in the depth of the vault is light from the paving
  { float a = vColor.a, down = max(0., -(vec4(normal, 0.) * viewMatrix).y); vec3 q = inArch(vArch), eye = inArch(cameraPosition);
    float inside = (1. - smoothstep(6.4, 7.6, abs(q.z + .1))) * (1. - smoothstep(9.8, 10.2, abs(q.x))) * (1. - smoothstep(21.2, 22.2, q.y));      // the passage and its vault: the bright paving on both sides lights them from below (photos 30, 438)
    float arcade = smoothstep(7.3, 8.6, abs(q.x)) * (1. - smoothstep(16.4, 16.7, abs(q.x))) * step(q.y, 7.6) * smoothstep(-4.1, -3.3, q.z) * (1. - smoothstep(2.1, 2.5, q.z));
    float side = arcade * smoothstep(3., 9., -eye.z - 3.5);
    float open = mix(mix(.32, 1.15 - .33 * smoothstep(8., 16., q.y) + .15 * down, max(inside, .22 * (arcade - side))), 1., smoothstep(0., .85, a));
    vec3 base = max(diffuseColor.rgb, .01), e = reflectedLight.indirectDiffuse / base;      // light that has gone from stone to stone is a warm cream: without this, walls in there were blue and all undersides golden
    e = mix(dot(e, vec3(.2126, .7152, .0722)) * mix(vec3(1.05, 1., .91), vec3(1.05, 1., .89), inside), e, smoothstep(.3, .95, a) * (1. - .8 * down));
    reflectedLight.indirectDiffuse = e * base * open; reflectedLight.indirectSpecular *= open * open;
    reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(.43, .40, .35), inside * smoothstep(12.5, 18., q.y));      // the vault: dark and warm against the front (photos 418, 480: .14 to .24 of a front in shade; 1402, 1439: .20 to .30)
    { float u = abs(q.x), behind = max(smoothstep(-8.3, -7.4, q.z) * (1. - step(-6.95, q.z)) * smoothstep(4.6, 5.3, u) * (1. - step(8.95, u)), smoothstep(-5.75, -4.95, q.z) * (1. - step(-4.65, q.z)) * smoothstep(9., 9.4, u) * (1. - smoothstep(11., 11.3, u)));      // behind the columns: narrow dark gaps (photos 418, 480, 488)
      reflectedLight.indirectDiffuse *= 1. - .45 * behind * smoothstep(2.3, 3.2, q.y) * (1. - smoothstep(12.6, 13., q.y)); }
    // the two side arcades: deep and dark seen from the square (photo 480), light stone for who stands in the passage or in them (photo 22); parts/comercio does the same in its own
    vec3 deep = mix(vec3(1.), mix(vec3(.86, .83, .78), vec3(1.), smoothstep(.35, 1., a)), side); reflectedLight.indirectDiffuse *= deep; reflectedLight.indirectSpecular *= deep; }
#endif`)
      .replace('#include <envmap_physical_pars_fragment>', !volume ? '#include <envmap_physical_pars_fragment>' : chunk.replace(from, `vec3 skyOnly( const in vec3 normal );
  vec3 getIBLIrradiance( const in vec3 normal ) {
    vec3 n = normalize((vec4(normal, 0.) * viewMatrix).xyz), c = vec3(clamp((vArch.x - axis.x - axis.y * vArch.z) / 5.6, -1., 1.) + 1.5, 3. * pow(clamp((vArch.y - GROUND) / 16.5, 0., 1.), .625) + .5, -min(vArch.z, 630.) / 12.) / vec3(textureSize(volR, 0));
    vec4 d = vec4(1., n * .6667), r = texture(volR, c), g = texture(volG, c), b = texture(volB, c);
    return mix(skyOnly(normal), PI * 1.25 * max(vec3(dot(r, d), dot(g, d), dot(b, d)), .12 * vec3(r.x, g.x, b.x)), smoothstep(640., 630., vArch.z));
  }
  vec3 skyOnly( const in vec3 normal ) {`));
  };
  material.customProgramCacheKey = () => 'arch3' + !!volume + stones + ground + figure;
}
const BLOCKS = `
// the arch's own frame: x east, y up, z north of the middle of the passage (model.world backwards)
vec3 inArch(vec3 p) { vec2 d = vec2(p.x - 26.37, 633.75 - p.z); return vec3(.99985 * d.x - .01745 * d.y, p.y - (GROUND), .01745 * d.x + .99985 * d.y); }
bool hit(vec3 p, vec3 v, vec3 lo, vec3 hi) { vec3 a = (lo - p) * v, b = (hi - p) * v, s = min(a, b), e = max(a, b); return min(min(e.x, e.y), e.z) > max(max(max(s.x, s.y), s.z), 0.); }
// The shadow map is too coarse for ledges a few centimetres deep: the sun came through in broken white lines along mouldings and corners. So the big blocks of the arch also shade exactly, 5 cm smaller than they are; on the north front, along which the sun passes at 2 degrees, they reach out over all its mouldings. 0: shaded
float sunOpen(vec3 p, vec3 sun) {
  p = inArch(p); vec3 v = 1. / (vec3(.99985 * sun.x + .01745 * sun.z, sun.y, .01745 * sun.x - .99985 * sun.z) + 1e-5);
  for (float g = -1.; g < 2.; g += 2.) {
    vec2 a = g < 0. ? vec2(-10.05, -5.31) : vec2(5.31, 10.05), c = g < 0. ? vec2(-5.2, -4.54) : vec2(4.54, 5.2);
    if (hit(p, v, vec3(a.x, -1., 2.9), vec3(a.y, 31.3, 8.)) || hit(p, v, vec3(a.x, -1., -6.99), vec3(a.y, 31.3, -3.1)) || hit(p, v, vec3(c.x, -1., 3.47), vec3(c.y, 15.9, 6.55)) || hit(p, v, vec3(c.x, -1., -6.99), vec3(c.y, 15.9, -3.8))) return 0.;
    vec2 w = g < 0. ? vec2(-8.15, -7.05) : vec2(7.05, 8.15);      // the wall with the side arch
    if (hit(p, v, vec3(w.x, 6.25, -3.1), vec3(w.y, 15.9, 2.9)) || hit(p, v, vec3(w.x, -1., -3.1), vec3(w.y, 6.25, -1.5)) || hit(p, v, vec3(w.x, -1., 1.7), vec3(w.y, 6.25, 2.9))) return 0.;
  }
  return hit(p, v, vec3(-10.05, 22.6, -6.9), vec3(10.05, 31.3, 8.)) || hit(p, v, vec3(-5.4, 15., 6.76), vec3(5.4, 31.3, 8.)) ? 0. : 1.;
}`;
const STONES = `
float hash_(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float cloud(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash_(i), hash_(i + vec2(1, 0)), f.x), mix(hash_(i + vec2(0, 1)), hash_(i + 1.), f.x), f.y) * 2. - 1.; }
float line(float d, float w) { return (1. - smoothstep(w * .4, w, d)) * min(1., .010 / w); }      // a joint about 1 cm wide; from afar it fades instead of flickering
vec3 stones(vec3 p, vec3 c) {
  p.y -= GROUND; vec3 n = abs(normalize(cross(dFdx(p), dFdy(p)))); float x = n.x > n.z ? p.z : p.x, w = max(.012, fwidth(p.y)), wx = max(.012, fwidth(x)), row = floor(p.y / .62), wall = step(n.y, .5) * smoothstep(.35, .5, min(c.r, c.b));
  float at = x / 1.25 + hash_(vec2(row, 3.)), block = hash_(vec2(floor(at), row)) * 2. - 1., warm = hash_(vec2(row, floor(at) + 7.)) * 2. - 1., fy = fract(p.y / .62), fx = fract(at);
  float joint = max(line(min(fy, 1. - fy) * .62, w), line(min(fx, 1. - fx) * 1.25, wx)), broad = cloud(vec2(x * .33, p.y * .27) + 9.) + .5 * cloud(vec2(x, p.y * .8)), soot = cloud(vec2(x * 1.3, p.y * .16)) + .6 * cloud(vec2(x * 3.1, p.y * .45));
  float under = 0.; vec4 lip = vec4(7.05, 15.0, 18.7, 28.5) - p.y; for (int i = 0; i < 4; i++) under = max(under, step(0., lip[i]) * exp(-lip[i] / .9));      // what the rain has washed down from the ledges
  float dirt = .055 * soot + .06 * max(0., soot + .2) * (.4 + 1.8 * under) + .07 * max(0., broad) + .34 * joint - .075 * block;
  return mix(vec3(1.), (1. - dirt) * vec3(1.) + (.016 * warm + .020 * broad) * vec3(1., -.1, -1.2), wall);
}`;
// the figures of the south front, each in its file at its own origin: the four standing men (parts/arch_men/), the group on top and the two rivers (figs.py); u east, v north, z up in the arch's frame
const SEATS = { glory: [0, -5.1, 34.38], wreaths: [0, -5.1, 34.38], valour: [-2.75, -5.9, 32.33], genius: [2.75, -5.9, 32.33], river_w: [-12.35, -3.85, 20.95], river_e: [12.35, -3.85, 20.95], arch_man_w: [-6.92, -8.15, 20.45], arch_man_e: [6.92, -8.15, 20.45], arch_man_ww: [-10.08, -5.75, 20.6], arch_man_ee: [10.08, -5.75, 20.6] };
// a scene with a sun map of its own size says so in userData.defines (app/around.js): without them its shade falls beside us
export const shaded = (m, defines) => { if (defines) { m.defines = { ...m.defines, ...defines }; m.shadowSide = DoubleSide; } return m; };
export async function addFigures(parent, url, volume, ground, defines) {
  try {
    const got = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url)).scene, set = new Group();
    set.position.set(26.37, 0, 633.75); set.rotation.y = -.01745;      // model.world
    for (const o of [...got.children]) {
      const [u, v, z] = SEATS[o.name.replace(/_far$/, '')] ?? [];
      if (u === undefined) continue;
      o.position.x += u; o.position.y += z; o.position.z -= v; set.add(o);      // added: packing keeps an offset in the node
      o.traverse((m) => { if (m.isMesh) { streetLight(shaded(m.material, defines), volume, false, ground, /^arch_man/.test(o.name) ? .1 : 0 /* the others bring their shade and dirt along */); m.castShadow = m.receiveShadow = true; } });
    }
    parent.add(set);
  } catch (e) { console.error('arch figures', url, e); }      // the arch stands without them
}
export async function addFarArch(scene, { url = '/parts/arch/far.glb', ground = -6.35, volume } = {}) {
  const arch = (await new GLTFLoader().loadAsync(url)).scene;
  const { defines } = scene.userData; arch.name = 'arch far';
  arch.position.y = ground;
  arch.traverse((o) => {
    if (!o.isMesh) return;
    streetLight(shaded(o.material, defines), volume, true, ground);
    o.castShadow = o.receiveShadow = true;      // keeps its standard material: the street page's shadow code knows no other
  });
  await Promise.all(['/parts/arch_men/far.glb', '/parts/arch/figs_far.glb'].map((f) => addFigures(arch, f, volume, ground, defines)));
  scene.add(arch);
  return arch;
}
