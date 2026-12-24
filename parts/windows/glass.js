// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lisbon windows, one shader for all: what stands behind a pane (dark or lit room, curtains, blind, inner shutters) and what the pane mirrors (houses opposite, sky). Nothing is loaded, everything is computed from the window's number.
// How to use it: NOTES.md. Numbers of a window: id = habit of the house (0 to 7) + its own share (0 to 1), so a house looks lived in by the same people and no two windows are alike.
import * as THREE from 'three';

export const WINDOWS = /* glsl */`
uniform float winAcross;      // metres to the houses opposite
vec3 winInk(float k) { return k < .5 ? vec3(.010, .060, .042) : k < 1.5 ? vec3(.54, .54, .51) : k < 2.5 ? vec3(.10, .022, .018) : k < 3.5 ? vec3(.20, .085, .034) : vec3(.018, .021, .021); }      // green, white, wine, brown, iron
float winHash(float x) { return fract(sin(x * 91.17) * 43758.5453); }
float winBar(float x, float a, float b, float px) { return clamp((min(x + px, b) - max(x - px, a)) / (2. * px), 0., 1.); }      // share of a pixel (half width px) that a..b covers: thin bars fade instead of flickering
// q: metres from the window's lower left corner, s: its size, d: the ray, x right, y up, z into the room, px: half a pixel in metres. rgb: colour, a: light of a lamp
vec4 winRoom(vec2 q, vec2 s, vec3 d, float id, float px) {
  float house = floor(id), r = fract(id), k = winHash(r * 17. + house), k2 = winHash(r * 31. + 3.), k3 = winHash(r * 57. + 9.), hh = winHash(house + .5); d.z = max(d.z, .14);
  // the room: a box 80 cm wider than the window, seen from the street mostly its ceiling
  vec2 e = vec2(d.x < 0. ? -1. : 1., d.y < 0. ? -1. : 1.) * max(abs(d.xy), 1e-3); vec3 t3 = vec3(((e.x > 0. ? s.x + .8 : -.8) - q.x) / e.x, ((e.y > 0. ? s.y + .35 : -1.) - q.y) / e.y, (2.6 + 2. * k2) / d.z); float t = min(t3.z, min(t3.x, t3.y)); vec3 h = vec3(q, 0.) + d * t;
  vec3 paint = mix(vec3(1., .95, .87), vec3(.84, .92, .95), k3), c = paint * (t == t3.y ? e.y > 0. ? .050 : .016 : .030) * exp(-.5 * h.z);
  if (t == t3.z) { float a = s.x * (k2 * 1.4 - .4); c *= 1. - .6 * winBar(h.x, a, a + .9, .03) * winBar(h.y, -1., 1.1, .03); }      // a wardrobe or a door
  float lamp = step(.97, winHash(r * 71. + house)); vec4 o = vec4(c + lamp * c * 2., lamp * (.55 + .45 * exp(-.7 * length(h - vec3(s.x * .5, s.y + .3, 1.6)))));
  // what hangs a hand behind the pane
  vec2 p = q + d.xy / d.z * .09, u = p / s; int kind = 0;      // 0 nothing, 1 net curtain, 2 curtains drawn aside, 3 blind, 4 shutters closed, 5 one leaf closed, 6 half curtain
  if (house < 3.) kind = k < .28 ? 0 : k < .48 ? 1 : k < .66 ? 2 : k < .88 ? 3 : k < .91 ? 4 : k < .97 ? 5 : 6; else if (house < 5.) kind = k < .20 ? 0 : k < .54 ? 2 : k < .84 ? 1 : 3; else kind = k < .32 ? 0 : k < .44 ? 4 : k < .64 ? 5 : k < .86 ? 1 : 3;      // shares counted in photos 09, 13, 19 of Rua dos Fanqueiros, some 80 windows: curtains 42 %, blinds 17, shutters or half covered 15, dark 26
  float n = 7. + 5. * k2, wave = p.x + .015 * sin(p.y * 2.3 + 9. * k3), fine = clamp(1.4 - px * n * 5., 0., 1.), fold = 1. + fine * .22 * (.6 * sin(wave * n * 6.283 + 1.5 * sin(wave * 9.)) + .4 * sin(wave * n * 13.7 + 1.)), on = 0.;
  vec3 cloth = mix(vec3(.40, .385, .35), vec3(.36, .39, .42), step(.6, hh)) * (.62 + .5 * k2), wood = (hh < .7 ? vec3(.40, .385, .34) : vec3(.20, .24, .20)) * (.85 + .2 * k2);
  if (kind == 0 && k2 > .35) { float w = .07 + .10 * k3; on = .94 * (1. - winBar(u.x, k2 > .7 ? -1. : w, 1. - w * 1.3, px / s.x)); cloth *= fold; }      // an open room mostly has a curtain at its side
  else if (kind == 1) { on = .82 * winBar(u.y, .015 + .05 * k3, 2., px); cloth *= fold; }
  else if (kind == 2) { float w = (.20 + .16 * k3) * (.80 + .20 * cos(u.y * 5. - .6)); on = .96 * (1. - winBar(u.x, w, 1. - w * (.7 + .5 * k2), px / s.x)); cloth *= fold; }
  else if (kind == 3) { float low = k3 < .2 ? .02 : .25 + .6 * k3 * k3; on = .97 * winBar(u.y, low, 2., px); cloth = mix(vec3(.41, .40, .37), vec3(.45, .45, .44), hh) * (1. - .16 * clamp(1. - px * 45., 0., 1.) * step(.72, fract(p.y / .045)) - .3 * winBar(p.y, low * s.y, low * s.y + .03, px)); }
  else if (kind == 4 || kind == 5) { float leaf = u.x * 2., own = floor(leaf), v = abs(fract(leaf) - .5), z = fract(u.y * 2.06); on = kind == 4 || own == step(.5, k3) ? 1. : winBar(u.x, own > .5 ? .93 : 0., own > .5 ? 1. : .07, px); cloth = wood * (1. - .5 * winBar(v, .47, .6, px) - .22 * (winBar(v, .30, .325, px) + winBar(z, .10, .125, px) + winBar(z, .90, .925, px))); }
  else if (kind == 6) { on = .9 * (1. - winBar(u.y, .52, 2., px)); cloth *= fold * 1.05; }
  o.rgb += vec3(.011, .016, .023) * (1. - .5 * lamp); o = mix(o, vec4(cloth * (.86 + .1 * sin(u.y * 3.)), o.a * .25), on);
  vec2 rim = min(q, s - q); o.rgb *= (.45 + .55 * smoothstep(-.02, .28, s.y - q.y)) * (.72 + .28 * smoothstep(0., .10, rim.x)); return o;      // the wall's thickness keeps light from the edges, most at the top
}
// A shop (mode 1), a restaurant (mode 2) or a bright empty hall with columns (mode 3) behind a big pane, lit by its own lamps: what it returns is light. D: metres from the eye. A third of the shops is shut, empty or has paper behind the glass
vec3 winShop(vec2 q, vec2 s, vec3 d, float id, float px, float D, float mode) {
  float house = floor(id), r = fract(id), k = winHash(r * 13. + house), k2 = winHash(r * 31. + 3.), k3 = winHash(r * 57. + 9.), hh = winHash(house * 1.7 + .5); d.z = max(d.z, .14); bool hall = mode > 2.5, dine = mode > 1.5 && !hall;
  float low = hall ? -.05 : s.y > 3.9 ? -4.3 : s.y > 2.9 ? -.05 : -.45, high = s.y + (dine ? .3 : .5), side = hall ? 14. : dine ? 9. : 1.3, deep = hall ? 11. : dine ? 9. : 3.5 + 3. * k2, W = .5 * s.x;
  vec2 e = vec2(d.x < 0. ? -1. : 1., d.y < 0. ? -1. : 1.) * max(abs(d.xy), vec2(1e-3)); vec3 t3 = vec3(((e.x > 0. ? s.x + side : -side) - q.x) / e.x, ((e.y > 0. ? high : low) - q.y) / e.y, deep / d.z); float t = min(t3.z, min(t3.x, t3.y)); vec3 h = vec3(q, 0.) + d * t; float g = px * (1. + t / D);
  vec3 wall = hall ? vec3(.21, .21, .20) : dine ? vec3(.050, .034, .022) : mix(vec3(.17, .145, .11), vec3(.14, .145, .14), k3), c = wall;
  float state = dine || hall ? 0. : k < .62 ? 0. : k < .76 ? 1. : k < .88 ? 2. : 3.;      // 0 open, 1 shut and dark, 2 empty and pale, 3 paper behind the glass
  if (state == 1.) c *= .10; else if (state == 2.) c *= .8;
  if (t == t3.y) { if (e.y > 0.) { float strip = winBar(abs(h.x - W), dine ? 9. : .45, .60, g) * winBar(abs(fract(h.z / 1.9) - .5) * 1.9, -1., .62, g); c = c * .75 + (state == 0. ? 1.1 : 0.) * strip * vec3(1., .93, .80); } else c *= hall ? vec3(.62, .60, .56) : vec3(.30, .25, .21); }
  else if (t == t3.x) c *= .72; 
  float y = h.y - low;
  if (state == 0. && !hall && t != t3.y) {      // shelves on the walls, or the bar with its bottles
    float a = t == t3.z ? h.x : h.z, row = dine ? .42 : .40, base = dine ? 1.25 : .55, up = (y - base) / row, n = floor(up), wide = dine ? .085 : .12 + .16 * winHash(n + hh * 9.), item = floor(a / wide), v = winHash(item * 1.31 + n * 7.7 + house), full = clamp(1.6 - 5. * g / wide, 0., 1.);
    float on = winBar(y, base, dine ? 2.5 : 2.55, g) * (dine ? winBar(abs(h.x - W), -1., 2.4, g) * (t == t3.z ? 1. : 0.) : 1.);
    vec3 tone = v < .2 ? vec3(.20, .045, .035) : v < .38 ? vec3(.045, .075, .14) : v < .55 ? vec3(.21, .19, .15) : v < .7 ? vec3(.19, .12, .04) : v < .85 ? vec3(.05, .10, .075) : vec3(.03); if (dine) tone = v < .5 ? vec3(.035, .06, .025) : v < .8 ? vec3(.12, .055, .015) : vec3(.16, .15, .12);
    float z = fract(up) * row, tall = row * (.45 + .4 * winHash(item * 3.1 + n)), body = winBar(z, .025, tall, g) * winBar(fract(a / wide), .08, .92, g / wide); vec3 mean = vec3(.10, .085, .065);
    vec3 shelf = mix(mean, mix(c * .55, tone * (dine ? 1.5 : 1.1), body), full); shelf = mix(shelf, vec3(.10, .07, .045) * (dine ? .8 : 1.6), winBar(z, -1., .025, g)); c = mix(c, shelf, on); }
  c *= exp(-.05 * h.z);
  // what stands in the room, as flat pictures one behind the other, the farthest first
  if (hall) { for (int i = 1; i >= 0; i--) { float z = 3. + 4. * float(i); if (z > t * d.z) continue; vec2 p = q + d.xy / d.z * z; float o = px * (1. + z / (d.z * D)), x = (fract(p.x / 4.2) - .5) * 4.2; c = mix(c, vec3(.26, .26, .25) * (.75 + .25 * x / .22), winBar(abs(x), -1., .22, o)); } }
  else if (state == 0.) for (int i = 3; i >= 0; i--) { float f = float(i), z = dine ? 1.3 + 1.9 * f : i == 3 ? deep * .62 : .45 + .22 * f, step_ = dine ? 2.1 : .62; if (!dine && i == 2) continue; if (z > t * d.z) continue;
    vec2 p = q + d.xy / d.z * z; float o = px * (1. + z / (d.z * D)), v = p.y - low, n = floor(p.x / step_ + .5 * f), x = (fract(p.x / step_ + .5 * f) - .5) * step_, m = winHash(n * 2.3 + f * 5.1 + r * 40.), m2 = winHash(n * 4.7 + f + house);
    if (dine) { float cloth = winBar(abs(x), -1., .48, o) * winBar(v, .42, .75, o), leg = winBar(abs(x), -1., .035, o) * winBar(v, 0., .42, o), chair = winBar(abs(abs(x) - .74), -1., .20, o) * winBar(v, .40, .90, o), glass = winBar(abs(abs(x) - .18), -1., .035, o) * winBar(v, .75, .93, o); c = mix(c, vec3(.020, .012, .008), max(chair, leg) * .9); c = mix(c, vec3(.17, .15, .12) * (1. - .09 * f), cloth); c = mix(c, vec3(.22, .20, .16), glass * .5);
      float hang = 2.15 + .12 * m, shade = winBar(abs(x), -1., .17 - .5 * (v - hang), o) * winBar(v, hang, hang + .2, o), cord = winBar(abs(x), -1., .008, o) * winBar(v, hang + .2, 9., o); c = mix(c, vec3(.02), cord); c = mix(c, vec3(.05, .03, .02), shade); c += vec3(1.6, .95, .42) * winBar(length(vec2(x, v - hang)), -1., .055, o) + vec3(.16, .085, .032) * exp(-9. * length(vec2(x, v - hang))); }
    else if (i == 3) { float from = s.x * (k3 - .3), top = winBar(p.x, from, from + 1.7, o); c = mix(c, vec3(.11, .07, .04), top * winBar(v, 0., .95, o)); c = mix(c, vec3(.20, .18, .15), top * winBar(v, .95, 1., o)); }      // the counter
    else if (hh < .45) { float body = winBar(abs(x), -1., v > 1.05 ? .19 - .10 * smoothstep(1.35, 1.45, v) : .13 + .05 * m2, o) * winBar(v, m2 < .5 ? .75 : .12, 1.45, o), post = winBar(abs(x), -1., .015, o) * winBar(v, .1, 1.62, o); vec3 dress = m < .3 ? vec3(.20, .19, .17) : m < .55 ? vec3(.03, .04, .075) : m < .8 ? vec3(.17, .035, .035) : vec3(.05, .09, .075); if (m2 > .18) c = mix(mix(c, vec3(.12), post), dress * (1. - .25 * step(.0, x) * .5), body); }      // clothes on stands
    else { float tall = .30 + .55 * m, body = winBar(abs(x), -1., .10 + .16 * m2, o) * winBar(v, .5, .5 + tall, o); vec3 tone = m < .25 ? vec3(.19, .16, .11) : m < .5 ? vec3(.17, .05, .03) : m < .75 ? vec3(.05, .08, .13) : vec3(.18, .17, .15); c = mix(c, vec3(.13, .115, .09), winBar(v, .40, .5, o)); c = mix(c, vec3(.07, .06, .05), winBar(v, 0., .40, o)); c = mix(c, tone, body); } }      // goods on a low bench
  if (state == 3.) { vec2 p = q + d.xy / d.z * .03; float sheet = floor(p.x / .62), seam = winBar(abs(fract(p.x / .62) - .5) * .62, .30, 9., px); c = vec3(.135, .115, .085) * (.85 + .25 * winHash(sheet + r * 9.)) * (1. - .35 * seam) * (.8 + .2 * smoothstep(0., 1.5, p.y)); }
  vec2 rim = min(q, s - q); return c * (.62 + .38 * smoothstep(-.02, .25, s.y - q.y)) * (.80 + .20 * smoothstep(0., .10, rim.x));
}
#ifdef STANDARD
// The row across the street: u along, h up, e: half the width in metres that one pixel of the pane shows. Frames, bars and stone round the openings: a bare dark square in a pane belongs to nothing
vec3 winRow(float u, float h, float e, float lit, vec3 sun) {
  float id = floor(u / 13.), r = winHash(id * .37), col = floor(u / 3.1), x = abs(fract(u / 3.1) - .5) * 3.1, fl = floor((h - 4.3) / 3.3), z = h - 4.3 - fl * 3.3, k = winHash(col * .71 + fl * 1.93), up = smoothstep(4., 4.3, h);
  vec3 wall = r < .3 ? vec3(.52, .49, .41) : r < .55 ? vec3(.60, .59, .56) : r < .8 ? vec3(.54, .53, .49) : vec3(.48, .45, .43), stone = vec3(.56, .55, .51), pane = k < .35 ? vec3(.36, .36, .35) : vec3(.03, .034, .04);
  float bars = max(max(winBar(x, -1., .05, e), winBar(z, 1.98, 2.08, e)), 1. - winBar(x, -1., .50, e) * winBar(z, .58, 2.67, e));
  vec3 high = mix(mix(wall * (1. - .3 * winBar(z, 0., .14, e)), stone, winBar(x, -1., .78, e) * winBar(z, .32, 2.93, e)), mix(pane, vec3(.55), bars), winBar(x, -1., .57, e) * winBar(z, .50, 2.75, e)), low = mix(stone * .9, vec3(.05), winBar(x, -1., 1.05, e) * winBar(h, .1, 3.2, e));
  return mix(low, high, up) * (vec3(.36, .40, .46) + sun * lit * .45);
}
// w: the spot in the page, V: from the eye to it, N: the pane. rgb: what it mirrors, a: how much
vec3 winSide(vec3 n) { return abs(n.y) < .999 ? normalize(cross(vec3(0., 1., 0.), n)) : vec3(1., 0., 0.); }      // along the pane; one that lies flat has no such direction of its own
vec4 winMirror(vec3 w, vec3 V, vec3 N, float id, float win, float px) {
  vec3 T = winSide(N); N = normalize(N + T * ((winHash(win * 5.3) - .5) * .05 + (winHash(id * 7.) - .5) * .012) + vec3(0., (winHash(win * 11.7) - .5) * .10 + (winHash(id * 13.) - .5) * .010, 0.) + .0022 * vec3(sin(w.z * 2.1 + w.y * 1.7), sin(w.y * 2.7 + w.z * .9 + w.x), sin(w.x * 2.3 + w.y * 1.9)));      // every window hangs a little out of true, so one shows sky and the next the house opposite, its panes a little less, old glass is faintly wavy. Computed: a picture of such small slopes tears into steps
  float c = min(abs(dot(N, V)), 1.), F = min((.08 + .92 * pow(1. - c, 5.)) * (.45 + .75 * winHash(win * 23.1)), 1.);      // rounding can make c a little more than 1, and GLSL knows no power of a negative number (the MacBook's card forgives it, others may not). A share above 1 makes negative light
  vec3 R = reflect(V, N); float far = winAcross / max(dot(R, N), .05), h = w.y + R.y * far - min(cameraPosition.y - 1.6, w.y - 3.), e = .06 + .004 * far + px * (1. + far / distance(w, cameraPosition)), lit = 0.; vec3 sun = vec3(0.), sky = vec3(.50, .68, 1.);
#if NUM_DIR_LIGHTS > 0
  { vec3 S = normalize((vec4(directionalLights[0].direction, 0.) * viewMatrix).xyz); float on = max(dot(-N, S), 0.); sun = directionalLights[0].color * on * RECIPROCAL_PI; float shade = 17. - winAcross * S.y / max(on, .06); lit = smoothstep(shade - 1.5, shade + 1.5, h); }
#endif
#ifdef ENVMAP_TYPE_PMREM
  sky = textureLod(envMap, envMapRotation * normalize(vec3(R.x, max(R.y, .40), R.z)), roughnessToMip(.1)).rgb * envMapIntensity;
#endif
  vec3 row = winRow(dot(w + R * far, T), h, e, lit, sun); row = mix(row, vec3(.40, .39, .37) * (vec3(.36, .40, .46) + sun * lit * .45), .38 * smoothstep(0., .3, h)); vec3 ground = vec3(.36, .34, .30) * (vec3(.42) + .3 * sun); row = mix(row, vec3(.33, .32, .30) * (vec3(.42) + .5 * lit * sun), smoothstep(60., 160., far));
  return vec4(mix(mix(ground, row, smoothstep(-e, e, h)), sky, smoothstep(17. - e, 17. + e, h)), F);
}
#endif`;

const NONE = '\n vec4 wm = vec4(0.); float wglass = 0., wclear = 0.;\n';
// Goes after normal_fragment_maps. at: metres from the lower left corner, size, id: GLSL for one window; pane: a number that differs between its panes; when: which pixels are windows
const behind = ({ at, size, id, pane = 'wid', when = 'true', flat = false, clear = false }) => /* glsl */`${NONE}
  { vec2 wq = ${at}, ws = max(${size}, .01); float wpx = .35 * length(fwidth(wq)) + 1e-4, wid = ${id}, wroom = floor(wid / 64.); wid -= 64. * wroom; vec3 wshine = vec3(0.); if (${when}) {
    vec3 wN = normalize((vec4(normal, 0.) * viewMatrix).xyz), wV = normalize(vW - cameraPosition), wU = winSide(wN), wd = vec3(dot(wV, wU), wV.y, -dot(wV, wN)); wglass = 1.; ${clear ? CLEAR : flat ? FLAT : `
    vec4 o = vec4(0.); if (wroom > .5) wshine = winShop(wq, ws, wd, wid, wpx, distance(vW, cameraPosition), wroom); else o = winRoom(wq, ws, wd, wid, wpx); diffuseColor.rgb = o.rgb; totalEmissiveRadiance += o.a * vec3(1., .78, .52) * .22 + wshine;`}
    if (wglass > 0.) { wm = winMirror(vW, wV, wN, ${pane}, wid, wpx); wm.a *= wglass; } } }`;
// one sees through it: a little of its own colour, the mirror on top. wclear: share of the light it keeps back
const CLEAR = ' bool wgreen = wroom > 4.5; diffuseColor.rgb = wgreen ? vec3(.012, .150, .125) : vec3(.10, .11, .11); wclear = wgreen ? .62 : .16;';
// one flat quad in the wall: the stone reveal 17 cm deep, frame and sashes are drawn too. The frame's colour is in id: + 8 for each step in the list
const FLAT = /* glsl */`
    float ink = floor(wid / 8.); wid = mod(wid, 8.); vec3 stone = vec3(.42, .39, .33), wood = winInk(ink), white = vec3(.56, .55, .51);
#ifdef SASH
    white = winInk(SASH);
#endif
#ifdef STONE
    wq -= STONE; ws -= 2. * STONE;
#endif
#ifndef DEPTH
#define DEPTH .17
#endif
    vec2 h = wq + wd.xy / max(wd.z, .14) * DEPTH;
    if (min(wq.x, wq.y) < 0. || wq.x > ws.x || wq.y > ws.y) { diffuseColor.rgb = stone * 1.5; wglass = 0.; }
    else if (h.x < 0. || h.x > ws.x || h.y < 0. || h.y > ws.y) { diffuseColor.rgb = stone * (h.y > ws.y ? .35 : h.y < 0. ? 1. : .62); wglass = 0.; }
    else { vec2 m = min(h, ws - h); float leafs = max(2., floor(ws.x / .8 + .5)), wide = ws.x / leafs, mid = abs(fract(h.x / wide + .5) - .5) * wide, top = ws.y < 1.3 ? -9. : ws.y * .68, box = 1. - winBar(m.x, .05, 9., wpx) * winBar(m.y, .05, 9., wpx), sash = max(1. - winBar(m.x, .11, 9., wpx) * winBar(m.y, .11, 9., wpx), max(winBar(mid, -1., .055, wpx), max(winBar(h.y, top - .045, top + .045, wpx), max(winBar(h.y, top * .5 - .014, top * .5 + .014, wpx), ws.y > 2.4 ? winBar(h.y, 0., .55, wpx) : 0.))));
#ifdef GRID      // GRID: small panes across and up. The leaves meet in the middle, a thicker bar lies two thirds up
      { vec2 n = GRID; if (n.y < 1.) n.y = max(1., floor(ws.y / n.y + .5)); vec2 one = (ws - .14) / n, at = (h - .07) / one, near = abs(fract(at + .5) - .5) * one; float over = floor(n.y * .66 + .5), thin = max(winBar(near.x, -1., .013, wpx), winBar(near.y, -1., .013, wpx)), post = mod(n.x, 2.) < .5 ? winBar(abs(h.x - .5 * ws.x), -1., .045, wpx) : 0., rail = n.y > 3.5 ? winBar(abs(h.y - .07 - over * one.y), -1., .04, wpx) : 0.; sash = max(1. - winBar(m.x, .10, 9., wpx) * winBar(m.y, .10, 9., wpx), max(thin, max(post, rail)));
#ifdef RAIL
        box = max(box, rail);
#endif
      }
#endif
      vec4 o = vec4(0.); if (wroom > .5) wshine = winShop(h, ws, wd, wid, wpx, distance(vW, cameraPosition), wroom); else o = winRoom(h, ws, wd, wid, wpx); diffuseColor.rgb = mix(mix(o.rgb, white, sash), wood, box) * (.55 + .45 * smoothstep(0., .22, ws.y - h.y)); wglass = (1. - sash) * (1. - box); totalEmissiveRadiance += (o.a * vec3(1., .78, .52) * .22 + wshine) * wglass; }`;
// Goes before aomap_fragment: the pane's own mirror takes the place of the blurred one
const BEFORE = /* glsl */`if (wglass > 0.) { reflectedLight.directDiffuse *= 1. - wm.a; reflectedLight.indirectDiffuse *= 1. - wm.a; reflectedLight.indirectSpecular = mix(reflectedLight.indirectSpecular * (1. - wglass), wm.rgb, wm.a); if (wclear > 0.) { float a = 1. - (1. - wclear) * (1. - wm.a); reflectedLight.directDiffuse *= wclear / a; reflectedLight.indirectDiffuse *= wclear / a; reflectedLight.indirectSpecular *= 1. / a; diffuseColor.a = a; } }\n`;

const put = (s, ...pairs) => { for (let i = 0; i < pairs.length; i += 2) { if (!s.includes(pairs[i])) throw new Error('windows: shader hook missing: ' + pairs[i]); s = s.replace(pairs[i], () => pairs[i + 1]); } return s; };
/** The fragment shader of a standard material whose pixels are panes. It must have vW, the place in the page */
export const paneShader = (s, how, declare) => put(s, '#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>\n${declare}\n${WINDOWS}`, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>' + behind(how), '#include <aomap_fragment>', BEFORE + '#include <aomap_fragment>');

const INK = ['green', 'white', 'wine', 'brown', 'iron'];
/** The number of a window: house: the house's name, y and z: the window's place in it. The same near and far, so nothing changes as one walks up to it */
export function windowId(house, y, z, joinery) { let h = 7; for (const c of house) h = Math.imul(h, 31) + c.charCodeAt(0) | 0; h = Math.imul(h ^ h >>> 15, 0x2c1b3c6d); let k = Math.imul(h ^ Math.round(y * 20) * 73856093 ^ Math.round(z * 20) * 19349663, 0x297a2d39); k ^= k >>> 15; return ((h >>> 5) & 7) + ((k >>> 0) % 997 + .5) / 1000 + (joinery === undefined ? 0 : 8 * Math.max(0, INK.indexOf(joinery))); }

/** Flat windows in a mesh of painted walls. Two attributes tell where: awin = metres from the window's lower left corner and its size, all 0 elsewhere; awid = windowId(...) with the joinery */
export function flatWindows(material, across = 11) {
  const was = material.onBeforeCompile, key = material.customProgramCacheKey(), far = { value: across };
  material.onBeforeCompile = (s, r) => { was.call(material, s, r); s.uniforms.winAcross = far;
    s.vertexShader = put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 awin; attribute float awid; varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;', '#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.)).xyz; vWin = awin.xy; vSize = vec3(awin.zw, awid);');
    s.fragmentShader = paneShader(s.fragmentShader, { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', when: 'vSize.x > 0.', flat: true }, 'varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;'); };
  material.customProgramCacheKey = () => key + ' flat windows'; return material;
}

// ---------- finished houses from a .glb
const looks = new Map();
export const PANES = /^(?!.*(lamp|shop|sign|screen|door|prop|tram|lift)).*(glass|pane(?!l)|window)/i;      // house windows by their usual names; lamps, shops and signs keep their own glass
/** Gives the panes of a loaded model rooms and mirror. match: names of their materials; across: metres to the houses opposite; defines: kit.defines. Returns how many windows it found.
 *  Panes that lie in one plane less than 16 cm apart are one window: its curtain runs on behind the bars.  frame: green, white, wine, brown or iron: the model has bare squares, so frame, posts and 17 cm of depth are drawn too; stone: metres of stone surround inside the square.
 *  frame may be a function of the window like room. depth: metres of wall drawn before the frame, .17; .03 when the pane already lies back in the wall.
 *  grid: [across, up] number of small panes, with frame; up below 1: height of one pane in metres, so tall and low windows fit; rail: true: the bar two thirds up has the frame's colour; sash: colour of the bars, white when left out, 'same': as the frame; room: 'shop', 'restaurant' or 'hall' (bright, empty, columns) behind the panes, or a function of { x, y, z, w, h } (city metres of the lower left corner, z up; width and height) that says so or ''. No triangles, no pictures, one material for all.
 *  clear: 'white' or 'green', or a function like room: real glass, for models with a real room behind it: one sees through, it mirrors, it throws no shadow */
export function glaze(root, { match = PANES, across = 11, defines = {}, gap = .16, frame = '', stone = 0, depth = .17, grid = null, sash = '', rail = false, room = '', clear = '' } = {}) {
  if (clear) { if (frame || room) throw new Error('windows: clear glass has no frame and no room, they stand behind it'); room = clear; }
  if ((grid || rail) && !(frame && grid)) throw new Error('windows: grid needs frame, rail needs grid'); for (const c of [frame, sash]) if (c && c !== 'same' && typeof c !== 'function' && !INK.includes(c)) throw new Error(`windows: no colour "${c}", there are ${INK.join(', ')}`);
  let count = 0; root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh || Array.isArray(o.material) || o.material.name === 'windows' || !match.test(o.material.name)) return; const { geometry, windows } = panesOf(o, gap, frame || undefined, room); if (!windows) return; count += windows; o.geometry = geometry; const key = JSON.stringify([across, defines, !!frame, stone, depth, grid, sash, rail, !!clear]); if (!looks.has(key)) looks.set(key, look(across, defines, !!frame, stone, depth, grid, sash, rail, !!clear)); o.material = looks.get(key); if (clear) o.castShadow = false; });
  return count;
}
function look(across, defines, flat, stone, depth, grid, sash, rail, clear) {
  const m = new THREE.MeshStandardMaterial({ name: 'windows', roughness: .04 }), far = { value: across }; Object.assign(m.defines, defines); if (stone) m.defines.STONE = stone.toFixed(3); if (flat) m.roughness = .6; if (clear) { m.transparent = true; m.depthWrite = false; } if (flat && depth !== .17) m.defines.DEPTH = depth.toFixed(3); if (grid) m.defines.GRID = `vec2(${grid.map(v => v.toFixed(3)).join()})`; if (rail) m.defines.RAIL = 1; if (sash) m.defines.SASH = sash === 'same' ? 'ink' : INK.indexOf(sash).toFixed(1);
  m.onBeforeCompile = s => { s.uniforms.winAcross = far;
    s.vertexShader = put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 awin; attribute vec2 awid; varying vec3 vW; varying vec2 vWin; flat varying vec4 vSize;', '#include <project_vertex>', '#include <project_vertex>\n { vec4 p = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n p = instanceMatrix * p;\n#endif\n vW = (modelMatrix * p).xyz; } vWin = awin.xy; vSize = vec4(awin.zw, awid);');
    s.fragmentShader = paneShader(s.fragmentShader, { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', pane: 'vSize.w', flat, clear }, 'varying vec3 vW; varying vec2 vWin; flat varying vec4 vSize;'); };
  m.customProgramCacheKey = () => 'windows glaze' + flat + clear; return m;
}
/** Splits a mesh of panes into panes and windows; writes awin and awid and one normal per pane */
const ROOMS = ['', 'shop', 'restaurant', 'hall', 'white', 'green'];
export function panesOf(o, gap = .16, frame, room = '') {
  const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(), P = g.attributes.position, N = P.count / 3, W = Array.from({ length: P.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld)), up = Array.from({ length: N }, (_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, join = (a, b) => { up[root(a)] = root(b); };
  const n = [], area = []; for (let t = 0; t < N; t++) { const c = W[3 * t + 1].clone().sub(W[3 * t]).cross(W[3 * t + 2].clone().sub(W[3 * t])); area.push(c.length()); n.push(c.normalize()); }
  // triangles that touch and look the same way: one pane. Numbers instead of text as keys, corners of one key in a chain: this runs in one go while the visitor walks (Santos: 11,000 triangles)
  const seen = new Map(), next = new Int32Array(P.count), K = new Int32Array(3 * P.count); W.forEach((v, i) => { const t = i / 3 | 0, x = K[3 * i] = Math.round(v.x * 500), y = K[3 * i + 1] = Math.round(v.y * 500), z = K[3 * i + 2] = Math.round(v.z * 500), k = Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791); const last = seen.get(k) ?? -1; for (let q = last; q >= 0; q = next[q]) if (K[3 * q] === x && K[3 * q + 1] === y && K[3 * q + 2] === z && n[q / 3 | 0].dot(n[t]) > .97) join(q / 3 | 0, t); next[i] = last; seen.set(k, i); });
  const panes = new Map(); for (let t = 0; t < N; t++) { const k = root(t); if (!panes.has(k)) panes.set(k, { n: new THREE.Vector3(), tris: [] }); const p = panes.get(k); p.n.addScaledVector(n[t], area[t]); p.tris.push(t); }
  // everything is measured from a pane's own middle: seen from the city's zero point a leaf that hangs 1 degree askew would lie metres away
  const list = [...panes.values()].filter(p => p.n.lengthSq() > 0), corners = p => p.tris.flatMap(t => [W[3 * t], W[3 * t + 1], W[3 * t + 2]]), v0 = new THREE.Vector3(), boxOf = (points, f) => { const b = [1e9, 1e9, -1e9, -1e9]; for (const v of points) { const a = v0.copy(v).sub(f.c).dot(f.u); b[0] = Math.min(b[0], a); b[1] = Math.min(b[1], v.y); b[2] = Math.max(b[2], a); b[3] = Math.max(b[3], v.y); } return b; };
  for (const p of list) { p.n.normalize(); p.u = Math.abs(p.n.y) < .8 ? new THREE.Vector3(0, 1, 0).cross(p.n).normalize() : new THREE.Vector3(1, 0, 0); p.c = new THREE.Vector3(); const q = corners(p); for (const v of q) p.c.addScaledVector(v, 1 / q.length); p.box = boxOf(q, p); }
  list.forEach((p, i) => p.w = i); const top = i => { while (list[i].w !== i) i = list[i].w; return i; }, order = [...list.keys()].sort((a, b) => list[a].box[1] - list[b].box[1]);
  const F = new Float64Array(6 * order.length); order.forEach((i, a) => { const { c, box } = list[i]; F.set([c.x, c.y, c.z, box[0], box[2], box[1]], 6 * a); });      // the same facts as plain numbers: millions of pairs
  order.forEach((i, a) => { const p = list[i], { c, n: m, u } = p, hi = p.box[2] + gap, lo = p.box[0] - gap, roof = p.box[3] + gap; for (let b = a + 1, k = 6 * b; b < order.length; b++, k += 6) { if (F[k + 5] > roof) break; const x = F[k] - c.x, z = F[k + 2] - c.z, side = x * u.x + z * u.z; if (F[k + 3] + side > hi || lo > F[k + 4] + side || Math.abs(x * m.x + (F[k + 1] - c.y) * m.y + z * m.z) > .12 || m.dot(list[order[b]].n) < .97) continue; list[top(i)].w = top(order[b]); } });
  const wins = new Map(); list.forEach((p, i) => { const k = top(i); wins.set(k, [...wins.get(k) ?? [], p]); });
  const win = new Float32Array(4 * P.count), wid = new Float32Array(2 * P.count), nor = new Float32Array(3 * P.count), back = new THREE.Matrix3().getNormalMatrix(o.matrixWorld.clone().invert());
  for (const [k, all] of wins) { const f = list[k], b = boxOf(all.flatMap(corners), f), at = { x: f.c.x + f.u.x * b[0], y: -f.c.z - f.u.z * b[0], z: b[1], w: b[2] - b[0], h: b[3] - b[1], along: [f.u.x, -f.u.z], out: [f.n.x, -f.n.z] }, of = v => typeof v === 'function' ? v(at) : v, what = of(room) || '', wood = of(frame), kind = ROOMS.indexOf(what); if (kind < 0) throw new Error(`windows: no room "${what}"`); if (wood && !INK.includes(wood)) throw new Error(`windows: no colour "${wood}"`); const id = windowId(`${Math.round(f.c.x / 14)} ${Math.round(f.c.z / 14)}`, (f.c.x * .9 + f.c.z * 1.1) / 10, b[1] / 10, wood) + 64 * kind;      // a house is about 14 m of wall here: the file does not say where one ends
    all.forEach((p, i) => { const m = p.n.clone().applyMatrix3(back).normalize(); for (const t of p.tris) for (let q = 0; q < 3; q++) { const v = 3 * t + q; win.set([v0.copy(W[v]).sub(f.c).dot(f.u) - b[0], W[v].y - b[1], b[2] - b[0], b[3] - b[1]], 4 * v); wid.set([id, id + .137 * (i % 7)], 2 * v); nor.set([m.x, m.y, m.z], 3 * v); } }); }
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('awin', new THREE.BufferAttribute(win, 4)); g.setAttribute('awid', new THREE.BufferAttribute(wid, 2)); return { geometry: g, windows: wins.size, panes: list.length };
}
