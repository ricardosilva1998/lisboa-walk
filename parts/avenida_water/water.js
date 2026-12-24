// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The look of the ponds' water (material `pond_water` of ponds.glb): what it mirrors is followed up to the crowns and out to the trunks, not taken from the open sky. Photos 267, 405.
// pondWater(material) once after loading; pondFlow(material, seconds) each frame.
const ALONG = [-.273959, -.961741], ROW = 6.5;      // the avenue's direction in the page (x, z); trunks stand about this far from the middle of a pond
export function pondWater(m) {
  if (m.normalMap) m.normalMap.anisotropy = 8; const before = m.onBeforeCompile, key = m.customProgramCacheKey();
  m.onBeforeCompile = (s, r) => { before.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
{ vec3 seen = normalize(vViewPosition); float flat_ = 1. - abs(dot(seen, nonPerturbedNormal)); vec3 way = inverseTransformDirection(reflect(-seen, normalize(mix(nonPerturbedNormal, normal, mix(.055, .03, flat_ * flat_)))), viewMatrix), at = cameraPosition - (vec4(vViewPosition, 0.) * viewMatrix).xyz; way.y = max(way.y, .03);
  vec2 A = vec2(${ALONG.map((v) => v.toFixed(6))}), B = vec2(-A.y, A.x), c = (at + way * 9. / max(way.y, .1)).xz;
  // crowns, 9 m up: large dark heaps of leaves with a few soft gaps of sky; flat views see them blurred
  float leaf = sin(c.x * .61 + 2. * sin(c.y * .27)) + sin(c.y * .73 + 2. * sin(c.x * .31));
  vec3 up_ = mix(vec3(.050, .072, .022), vec3(.115, .150, .045), smoothstep(-1.6, .9, leaf)); up_ = mix(up_, vec3(.62, .66, .66), smoothstep(1.35, 2.2, leaf));
  // below the crowns: trunks of the row on the side one looks to, light street between them
  float side = dot(way.xz, B), d = ${ROW.toFixed(1)} / max(abs(side), .02), high = way.y * d, a = dot(at.xz + way.xz * d, A), n = floor(a / 7.5), x = abs(fract(a / 7.5) - .5 - .22 * sin(n * 12.9)) * 7.5, trunk = 1. - smoothstep(.20, .34, x);
  vec3 low = mix(vec3(.088, .102, .062), vec3(.055, .055, .032), trunk); vec3 seen_ = mix(low, up_, smoothstep(1.6, 6.5, high + .6 * sin(a * 1.3)));
  // the two grottoes stand in their ponds: a dark heap, the pale god on top
  for (int i = 0; i < 2; i++) { vec2 g = i == 0 ? vec2(-237.10, -578.44) : vec2(-197.48, -591.64); float t = dot(g - at.xz, way.xz) / max(dot(way.xz, way.xz), 1e-4), h = way.y * t, off = length(at.xz + way.xz * t - g); if (t > 0.) { seen_ = mix(seen_, vec3(.022, .026, .015), smoothstep(.25, -.25, off - 2.7 * (1. - h / 3.6))); seen_ = mix(seen_, vec3(.17, .155, .12), smoothstep(.12, -.12, length(vec2(off, (h - 3.7) * .8)) - .55)); } }
  radiance = length(radiance) * .577 * seen_;
}`); };
  m.customProgramCacheKey = () => key + 'pond5'; m.needsUpdate = true; return m;
}
export const pondFlow = (m, t) => m.normalMap?.offset.set(t * m.userData.flow[0] % 1, t * m.userData.flow[1] % 1);
