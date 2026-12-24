// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Panes that mirror the houses opposite (REVIEW1, rule 7): the ray from the eye is mirrored at the pane and followed to the fronts across the street, so the picture moves as one walks past.
// tex/mirror.webp: 24 m of the east side, 24 m high, painted by looks.py
import * as THREE from 'three';
const START = [-51.1, -101.1], END = [-75.1, -172.2];      // the east fronts, x and y, from Rossio to the lift

/** kind: 'pane' lets the room through, 'mirror' (the old glass in the jeweller's heart) hardly anything */
export function mirrorLook(picture, kind = 'pane') {
  const l = Math.hypot(END[0] - START[0], END[1] - START[1]), u = [(END[0] - START[0]) / l, (END[1] - START[1]) / l];
  const m = new THREE.MeshBasicMaterial({ name: `carmo_${kind}_glass`, transparent: true, depthWrite: kind === 'mirror' });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { opposite: { value: picture }, start: { value: new THREE.Vector2(START[0], -START[1]) }, uphill: { value: new THREE.Vector2(u[0], -u[1]) } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vOut;').replace('#include <project_vertex>', '#include <project_vertex>\nvOut = mat3(modelMatrix) * normal; vAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vOut; uniform sampler2D opposite; uniform vec2 start, uphill;').replace('#include <color_fragment>', `
      vec3 ray = normalize(vAt - cameraPosition), n = normalize(vOut); n *= -sign(dot(n, ray)); float pane = floor(vAt.x * .83 + vAt.z * .83 + .37) + 7. * floor(vAt.y * .8); vec2 bent = vec2(fract(sin(pane * 12.99) * 437.5), fract(sin(pane * 78.23) * 437.5)) - .5; n = normalize(n + vec3(bent.x, .7 * bent.y, bent.x) * .05 + .006 * vec3(sin(vAt.y * 9. + pane), sin(vAt.x * 7. + vAt.z * 5.), sin(vAt.y * 6. + pane * 2.))); vec3 r = reflect(ray, n);      // old panes: each hangs a little askew and is wavy
     
      vec2 over = vec2(-uphill.y, uphill.x); if (dot(over, start - vAt.xz) < 0.) over = -over;      // towards the other side
      float way = dot(over, start - vAt.xz) / max(dot(over, r.xz), .04); vec3 hit = vAt + r * way; float s = dot(hit.xz - start, uphill), high = (hit.y - .2 - .088 * max(s - 8., 0.)) / 24.;
      vec2 at = vec2(s / 24., clamp(high, .004, .996)); vec3 house = texture2D(opposite, at).rgb; if (high > .996) house = vec3(.62, .74, .92); if (high < 0.) house = vec3(.16, .15, .14);
      house = mix(house, vec3(.30, .29, .28), smoothstep(35., 90., way));      // looking along the street everything runs together
      float edge = pow(1. - min(abs(dot(n, ray)), 1.), 5.), q = sin(vAt.y * 31. + 2. * sin(vAt.x * 43.)) * sin(vAt.x * 37. + vAt.y * 11. + 1.7 * sin(vAt.y * 53.)), blind = smoothstep(.55, .75, q * (1.1 - .5 * smoothstep(-.35, .1, sin(vAt.y * 5.3 + 1.))));      // silver gone in spots
      diffuseColor = vec4(house * ${kind === 'mirror' ? 'vec3(.86, .95, 1.06) * (1. - .75 * blind) + vec3(.02, .035, .055) * (1. - blind)' : '1.05'}, ${kind === 'mirror' ? '.97' : 'clamp(.105 + .80 * edge, 0., .92)'});`);
  };
  m.customProgramCacheKey = () => `carmo-${kind}`; return m;
}
