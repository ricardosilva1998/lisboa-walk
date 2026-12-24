// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Shader text only: walls and tiles painted by formula, in metres. surfaces.js lays the walls on models, patterns 21 and up are for `tiles` in a house list (city/look.js after next/tiles.json). Nothing is copied from a photo.
// Keep to the small language that next/draw.py can read (no if, no ?:, no int): it paints the same text without a browser: next/draw.py <out.png>
// c colour of the material (linear), p metres along the wall and height, up metres above the foot, down metres below the top edge (99 = not known), e size of a pixel in metres, o four numbers, A and B two more colours
export const HELP = /* glsl */`
#ifndef WALL_HELP
#define WALL_HELP
float sh(vec2 i) { return fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); }
float rim(float d, float w, float e) { return smoothstep(w + e, w * .5, d) * min(1., 1.2 * w / e); }
vec2 turn(vec2 p) { return vec2(.8 * p.x + .6 * p.y, .8 * p.y - .6 * p.x); }      // the picture repeats: turned and large copies on top of each other hide it
float inside(float d, float e) { return smoothstep(e, -e, d); }
#endif
`;
export const WALLS = /* glsl */`
vec3 sRuns(vec3 c, vec2 p, float up, float down, float e, vec4 o, float led) {      // o: black below ledges, runs from the top edge, dark foot, how green the foot is
  float run = pic(vec2(p.x / 2.9, p.y / 17.)).g, thin = pic(vec2(p.x / 1.1 + .3, p.y / 9.)).g, mid = pic(turn(p) / 5.3).r, wide = pic(vec2(p.x / 19. + .2, .37)).r, len = .25 + 5. * run * run * wide;
  float top = smoothstep(len, 0., down) * smoothstep(.52, .95, .40 * run + .25 * thin + .45 * wide) + .55 * smoothstep(.45, 0., down + .3 * (mid - .5)), foot = smoothstep(1.7, 0., up + 1.1 * (mid - .5)) * (.45 + .55 * mid);
  float k = min(.92, o.x * smoothstep(.12, .85, led * (.35 + .95 * thin)) + o.y * top + o.z * foot);
  return mix(c, mix(c * vec3(.21, .20, .175), vec3(.050, .062, .028), .55 * o.w * foot), k);
}
vec3 sBlocks(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  float row = floor(p.y / o.y), len = o.x * (.8 + .4 * sh(vec2(row, 3.))), u = p.x / len + sh(vec2(row, 7.)), t = sh(vec2(floor(u), row)), t2 = fract(t * 57.31);
  float ex = (.5 - abs(fract(u) - .5)) * len, ey = (.5 - abs(fract(p.y / o.y) - .5)) * o.y, line = max(rim(ex, .005, e), rim(ey, .005, e));
  float cloud = pic(p / 3.7 + t).r, fine = pic(p / .9).b;
  c = c * mix(vec3(1.), A, smoothstep(.45, .95, .6 * t2 + .4 * cloud));
  c = c * (1. + o.w * (t - .5) + .12 * (cloud - .5) + .10 * (fine - .5));
  return c * mix(vec3(1.), B, o.z * line * (.5 + .5 * cloud));
}
vec3 sRubble(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  vec2 q = vec2(p.x / 1.25, p.y) / o.x + .5 * vec2(pic(p / (o.x * 7.)).r, pic(p / (o.x * 7.) + .4).r), cell = floor(q), near = vec2(0.), id = vec2(0.);
  float a = 9., b = 9.;
  for (float i = -1.; i < 1.5; i += 1.) {
    for (float j = -1.; j < 1.5; j += 1.) {
      vec2 g = cell + vec2(i, j), r = q - g - .12 - .76 * vec2(sh(g), sh(g + 31.));
      float d = length(r) - .30 * sh(g + 17.), first = step(d, a);
      b = mix(min(b, d), a, first); a = min(a, d); near = mix(near, r, first); id = mix(id, g, first);
    }
  }
  float edge = (b - a) * o.x * .5, mortar = smoothstep(o.y + e, o.y * .35, edge), tone = sh(id + 5.), k = sh(id + 11.), fine = pic(p / .8).b, cloud = pic(p / 2.9).r, far = smoothstep(.12, .45, e / o.x);
  vec3 stone = mix(mix(c, A, step(.42, k)), B, step(.76, k)) * (.70 + .60 * tone) * (.62 + .76 * fine) * (1. + .30 * near.y) * (1. - .35 * smoothstep(.03, 0., edge - o.y * .6)), joint = vec3(.40, .34, .27) * (.75 + .5 * cloud);
  return mix(mix(stone, joint, mortar * o.z), (.42 * c + .34 * A + .24 * B) * .93, far);
}
vec3 sPlaster(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  float big = pic(p / 23. + .11).r, mid = pic(turn(p) / 7.9 + .37).r, small = pic(turn(p) / 1.9).r, fine = pic(p / 1.1).b, low = smoothstep(2.4, 0., up);
  float bad = .42 * big + .38 * mid + .20 * small + .15 * low, edge = 1.02 - .46 * o.x, soft = .006 + .12 * min(e, .2), off = smoothstep(edge - soft, edge + soft, bad), coat = smoothstep(edge - .075 - soft, edge - .075 + soft, bad);
  vec2 g = vec2(p.x / 2.6 + sh(vec2(floor(p.y / 1.9), 5.)), p.y / 1.9), id = floor(g), f = fract(g);
  float mend = step(1. - o.y, sh(id)) * inside(max(abs(f.x - .5) * 2.6 - 1.2 * sh(id + 3.) + .10 * mid, abs(f.y - .5) * 1.9 - .85 * sh(id + 9.) + .10 * small), .01 + e), grey = dot(c, vec3(.33));
  c = c * (1. + .30 * (big - .5) + .22 * (mid - .5) + .10 * (fine - .5));
  c = mix(c, mix(c, vec3(grey), .55) * (.80 + .45 * sh(id + 13.)), mend * .85);
  c = c * (1. - .45 * o.z * pic(p * .74).a * smoothstep(.45, .7, mid));
  c = mix(c, A * (.85 + .3 * small), coat * o.w);
  c = mix(c, B * (.55 + .9 * fine) * (.85 + .3 * small), off);
  return c * (1. - .50 * smoothstep(.030, .0, abs(bad - edge)) * (1. - smoothstep(.02, .10, e)) * step(.01, o.x));
}
vec3 sConcrete(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  vec2 q = p / o.xy, id = floor(q), d = (.5 - abs(fract(q) - .5)) * o.xy;
  float line = max(rim(d.x, .007, e), rim(d.y, .007, e)), tone = sh(id), cloud = pic(p / 6.1 + .2).r, mid = pic(p / 1.9).r, fine = pic(p / .55).b, run = pic(vec2(p.x / 3.3, p.y / 13.)).g;
  float y = p.y / .11, plank = (sh(vec2(floor(y), id.x)) - .5) * (1. - smoothstep(.04, .10, e)), hole = rim(length(vec2(d.x - .45, d.y - .45)), .018, e);
  c = c * (.94 + .12 * tone) * (1. + .20 * (cloud - .5) + .12 * (mid - .5) + o.w * (fine - .5)) * (1. + .16 * o.z * plank);
  c = c * mix(vec3(1.), vec3(.80, .77, .72), .55 * smoothstep(.62, .95, .6 * run + .4 * cloud));
  return c * (1. - .42 * line) * (1. - .45 * o.z * hole);
}
vec3 sSheet(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  float rib = sin(6.2832 * p.x / o.x) * (1. - smoothstep(.18, .5, e / o.x)), id = floor(p.x / o.y), seam = rim((.5 - abs(fract(p.x / o.y) - .5)) * o.y, .006, e), lap = rim((.5 - abs(fract(p.y / o.z) - .5)) * o.z, .006, e), cloud = pic(p / 5.3).r, run = pic(vec2(p.x / 2.7, p.y / 12.)).g;
  return c * (1. + .20 * rib) * (.96 + .08 * sh(vec2(id, floor(p.y / o.z)))) * (1. + .10 * (cloud - .5)) * (1. - .30 * max(seam, .7 * lap)) * mix(vec3(1.), vec3(.84, .80, .74), .5 * smoothstep(.70, .97, run));
}
vec3 sClimber(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  float big = pic(p / 27. + .3).r, mid = pic(turn(p) / 8.3).r, sway = .10 * pic(p / 1.3).r, close = 1. - smoothstep(.02, .12, e);
  float s1 = abs(pic(vec2((p.x + sway) / .9, p.y / 5.2)).g - .5), s2 = abs(pic(vec2((p.x - sway) / 1.7 + .4, p.y / 3.6)).g - .5), stem = max(smoothstep(.10, .02, s1), smoothstep(.08, .02, s2)), leaf = smoothstep(.45, .75, .5 * pic(turn(p) / 1.37).r + .5 * pic(p / 2.3).r), leaf2 = smoothstep(.45, .70, .5 * pic(p / 1.13 + .6).r + .5 * pic(turn(p) / 1.9).r), t = pic(turn(p) / .37).r;
  float cover = smoothstep(.16, .42, .5 * big + .5 * mid + .18 * smoothstep(3., 0., down)), alive = smoothstep(.58, .80, .55 * big + .45 * mid + o.x * smoothstep(1.6, 0., down));
  vec3 wall = c * (.8 + .4 * mid), web = mix(vec3(.045, .028, .018), A, .85 * stem) * (.55 + .9 * t), brown = mix(vec3(.150, .070, .032), vec3(.21, .125, .062), pic(turn(p) / 1.7 + .5).r) * (.6 + .8 * t), green = B * (.45 + 1.1 * t);
  vec3 plant = mix(mix(web, brown, .8 * leaf), green, max(alive, .10) * leaf2 * .92);
  return mix(wall, plant, cover * (.72 + .28 * max(stem, leaf)));
}
vec3 sRock(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  vec2 q = vec2(p.x + .35 * p.y, p.y * 1.25) / o.x + .22 * vec2(pic(p / 6.).r, pic(p / 6. + .4).r), cell = floor(q), id = vec2(0.), near = vec2(0.);
  float a = 9., b = 9.;
  for (float i = -1.; i < 1.5; i += 1.) {
    for (float j = -1.; j < 1.5; j += 1.) {
      vec2 g = cell + vec2(i, j), r = q - g - vec2(sh(g), sh(g + 31.));
      float d = length(r) - .25 * sh(g + 17.), first = step(d, a);
      b = mix(min(b, d), a, first); a = min(a, d); near = mix(near, r, first); id = mix(id, g, first);
    }
  }
  float crack = smoothstep(.09, .0, (b - a) * o.x), mid = pic(turn(p) / 8.7).r, small = pic(turn(p) / 1.7).r, fine = pic(p / .8).b, moss = smoothstep(.60, .85, .6 * mid + .4 * small);
  vec3 r = mix(c, A, smoothstep(.55, .95, sh(id + 3.))) * (.55 + .7 * sh(id)) * (1. + .75 * near.y + .45 * near.x) * (.6 + .8 * fine);
  return mix(r * (1. - .7 * crack), B * (.5 + small), moss * o.y);
}
vec3 sStar(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  vec2 q = p / .30, id = floor(q), s = fract(q) - .5, k = abs(s) - .5; float w = e / .30, r = length(s), a = atan(s.y, s.x + .00001), t = sh(id), t2 = sh(id + 7.), ten = a * 1.5915, gap = abs(fract(ten) - .5) * r / 1.5915, far = smoothstep(.10, .30, w);
  vec3 blue = vec3(.09, .17, .52), green = vec3(.012, .13, .065), ochre = vec3(.33, .095, .02), black = vec3(.015, .015, .018), white = vec3(.62, .60, .52);
  vec3 one = mix(mix(ochre, blue, step(.4, t)), black, step(.78, t)), two = mix(mix(green, black, step(.4, t2)), ochre, step(.7, t2));
  float petal = inside(max(abs(r - .300) - .095, .018 - gap), w), hub = inside(r - .115 - .040 * cos(10. * a), w), eye = inside(r - .045, w), corner = inside(length(k) - .105 - .03 * cos(8. * atan(k.y, k.x + .00001)), w), dot_ = inside(abs(k.x) * .0 + length(vec2(min(abs(k.x), abs(k.y)) - .0, max(abs(k.x), abs(k.y)) - .30)) - .045, w);
  vec3 star = mix(mix(mix(mix(mix(white, one, petal), two, hub), white, eye), green, corner), blue, dot_);
  star = mix(star, .30 * white + .20 * one + .18 * two + .16 * blue + .16 * green, far);
  float x = abs(fract(p.x / .14) - .5) * 2., y = (o.x - up) / .16, tooth = inside((x - y) * .5, e / .16), belt = step(up, o.x) * step(o.x - .16, up), line1 = step(up, o.x - .16) * step(o.x - .20, up), low = step(up, .10), tint = step(.5, fract(p.x / .28 + .25));
  vec3 zig = mix(white, mix(green, ochre, tint), tooth), res = mix(star, zig, belt);
  res = mix(res, blue, max(line1, low));
  vec2 j = (.5 - abs(fract(p / .15) - .5)) * .15; res = res * (1. - .25 * max(rim(j.x, .0015, e), rim(j.y, .0015, e))) * (.90 + .2 * sh(floor(p / .15)));
  return mix(res, c, step(o.x, up));
}
vec3 sFields(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  vec2 q = p / .15, id = floor(q), big = floor(vec2(id.x / 7. + floor(id.y / 2.) * .37, id.y / 2.)), d = (.5 - abs(fract(q) - .5)) * .15; float t = sh(id), k = sh(big + 2.), k2 = sh(floor(id / vec2(3., 1.)) + 8.), joint = max(rim(d.x, .002, e), rim(d.y, .002, e));
  vec3 white = vec3(.60, .60, .56) * (.92 + .16 * t), dark = vec3(.014, .022, .018) * (.6 + 1.2 * t), red = vec3(.17, .018, .022) * (.75 + .5 * t);
  float high = step(o.y, up), x = abs(fract(p.x / o.z) - .5) * o.z, band = step(x + .35 * sh(vec2(id.y, 4.)), 1.1) * step(o.y + .6, up), arc = step(.56, pic(id / vec2(23., 41.)).r);
  vec3 field = mix(mix(dark, white, step(.70, k) * step(.12, k2)), red, step(.60, k) * step(k, .70)), vault = mix(white, red, band * arc);
  return mix(mix(field, vault, high), vec3(.10), .55 * joint) * step(o.x, up) + c * step(up, o.x);
}
vec3 sScrawl(vec3 c, vec2 p, float up, float down, float e, vec4 o, vec3 A, vec3 B) {
  float cell = floor(p.x / 2.3), have = step(1. - o.x, sh(vec2(cell, 1.))), size = .8 + .6 * sh(vec2(cell, 2.)), y0 = .75 + .65 * sh(vec2(cell, 3.)), k = 5. + 6. * sh(vec2(cell, 4.)), ink = sh(vec2(cell, 5.)), d = 9.;
  vec2 q = vec2((fract(p.x / 2.3) - .5) * 2.3, up - y0 - .12 * (fract(p.x / 2.3) - .5)), last = vec2(-9.);
  for (float i = 0.; i < 38.5; i += 1.) {
    float t = i / 38., s = t * k * 2.3 + 6. * sh(vec2(cell, 6.)); vec2 at = vec2((t - .5) * 1.3 + (.10 + .22 * sh(vec2(cell, 7.))) * cos(s), (.12 + .20 * sh(vec2(cell, 8.))) * sin(s) + .13 * sin(s * .41 + 9. * ink)) * size, ab = at - last, ap = q - last;
    d = min(d, length(ap - ab * clamp(dot(ap, ab) / max(dot(ab, ab), .0001), 0., 1.)) + 9. * step(i, .5)); last = at;
  }
  vec3 paint = mix(mix(vec3(.02, .02, .025), vec3(.38, .02, .03), step(.55, ink)), vec3(.03, .10, .36), step(.78, ink));
  return mix(c, paint, have * rim(d, .014 + .014 * sh(vec2(cell, 9.)), e) * .88);
}`;
// Tiles for house fronts. g colour of the glaze (`plaster` of the house), k colour of the drawing, both linear
export const TILES = /* glsl */`
float tJoint(vec2 p, vec2 size, float w, float e) { vec2 d = (.5 - abs(fract(p / size) - .5)) * size; return max(rim(d.x, w, e), rim(d.y, w, e)); }
vec3 t21(vec3 g, vec3 k, vec2 p, float e) {
  vec2 s = abs(fract(p / .28) - .5), c = .5 - s; float w = e / .28, r = length(s), a = atan(s.y, s.x + .00001), far = smoothstep(.10, .32, w), hi = max(s.x, s.y);
  float flower = inside(abs(r - .185 - .035 * cos(8. * a)) - .022, w), heart = inside(r - .075 - .03 * cos(4. * a), w) * inside(.025 - r, w), frame = max(inside(abs(hi - .435) - .030, w), inside(c.x + c.y - .20, w)), knot = inside(abs(c.x + c.y - .20) - .014, w), dot_ = inside(length(c) - .050, w), leaf = inside(abs(s.x - s.y) - .016, w) * step(.25, r) * step(r, .40);
  vec3 yellow = vec3(.50, .245, .022), res = mix(mix(mix(g, k, max(max(flower, heart), .7 * leaf)), yellow, frame), k * .6, max(knot, dot_));
  return mix(res, .56 * g + .22 * k + .22 * yellow, far) * (1. - .22 * tJoint(p, vec2(.14), .0015, e)) * (.92 + .16 * sh(floor(p / .14)));
}
vec3 t22(vec3 g, vec3 k, vec2 p, float e) {
  vec2 q = p / .14, id = floor(q), s = abs(fract(q) - .5); float w = e / .14, odd = mod(id.x + id.y, 2.), r = length(s), a = atan(s.y, s.x + .00001), far = smoothstep(.12, .4, w);
  float dia = inside(s.x + s.y - .36, w) * inside(.045 - abs(r - .17), w), core = inside(r - .09, w), cross = max(inside(abs(s.x - s.y) - .022, w) * step(.10, r) * step(r, .52), inside(abs(r - .13 - .04 * cos(4. * a)) - .025, w));
  return mix(mix(g, k, mix(.45 * cross, max(dia, core), odd)), .78 * g + .22 * k, far) * (1. - .20 * tJoint(p, vec2(.14), .0018, e)) * (.93 + .14 * sh(id));
}
vec3 t23(vec3 g, vec3 k, vec2 p, float e) {
  vec2 size = vec2(.155, .076); float row = floor(p.y / size.y), x = p.x + .5 * size.x * mod(row, 2.), t = sh(vec2(floor(x / size.x), row)), far = smoothstep(.03, .10, e), shine = smoothstep(.62, .95, fract(p.y / size.y));
  return mix(mix(g * (.55 + .85 * t) * (1. + .5 * shine), k, .75 * tJoint(vec2(x, p.y), size, .0035, e)), g * 1.05, far);
}
vec3 t24(vec3 g, vec3 k, vec2 p, float e) {
  vec2 s = abs(fract(p / .14) - .5), c = .5 - s; float w = e / .14, far = smoothstep(.12, .4, w), r = length(s), net = inside(abs(s.x + s.y - .5) - .035, w), bloom = inside(r - .12 - .045 * cos(4. * atan(s.y, s.x + .00001)), w), seed = inside(length(c) - .07, w);
  return mix(mix(g, k, max(max(net, bloom), seed)), .70 * g + .30 * k, far) * (1. - .22 * tJoint(p, vec2(.14), .0015, e)) * (.92 + .16 * sh(floor(p / .14)));
}
vec3 t25(vec3 g, vec3 k, vec2 p, float e) {
  vec2 s = abs(fract(p / .14) - .5), c = .5 - s; float w = e / .14, far = smoothstep(.12, .4, w), r = length(s), ring = inside(abs(r - .27) - .030, w), four = inside(length(vec2(max(s.x, s.y) - .15, min(s.x, s.y))) - .06, w), quarter = inside(abs(length(c) - .22) - .03, w);
  return mix(mix(g, k, max(max(ring, four), quarter)), .66 * g + .34 * k, far) * (1. - .35 * tJoint(p, vec2(.14), .002, e)) * (.88 + .24 * sh(floor(p / .14)));
}
vec3 t26(vec3 g, vec3 k, vec2 p, float e) {
  vec2 s = abs(fract(p / .14) - .5), c = .5 - s; float w = e / .14, far = smoothstep(.12, .4, w), grid = max(inside(c.x - .045, w), inside(c.y - .045, w)), dot_ = inside(s.x + s.y - .10, w);
  return mix(mix(g, k, max(grid, .6 * dot_)), .80 * g + .20 * k, far) * (.92 + .16 * sh(floor(p / .14)));
}
vec3 t27(vec3 g, vec3 k, vec2 p, float e) {
  vec2 q = vec2(p.x + p.y, p.x - p.y) / .14, s = abs(fract(q) - .5); float w = e / .10, far = smoothstep(.12, .4, w), net = max(inside(.44 - s.x, w), inside(.44 - s.y, w)), star = inside(max(s.x, s.y) - .16, w) * inside(.045 - length(s), w);
  return mix(mix(g, k, max(net, star)), .70 * g + .30 * k, far) * (1. - .22 * tJoint(p, vec2(.14), .0015, e)) * (.92 + .16 * sh(floor(p / .14)));
}
vec3 t28(vec3 g, vec3 k, vec2 p, float e) {
  vec2 q = vec2(p.x + .5 * p.y, p.y) / vec2(.07, .14), s = fract(q); float w = e / .07, far = smoothstep(.12, .4, w), leaf = inside(abs(s.x - .5) - .36 * sin(3.1416 * s.y), w), rib = inside(abs(s.x - .5) - .05, w);
  return mix(mix(g, k, leaf * (1. - rib)), .58 * g + .42 * k, far) * (1. - .22 * tJoint(p, vec2(.14), .0015, e)) * (.90 + .20 * sh(floor(p / .14)));
}`;
// one pattern by its number, for city/look.js
export const CHOOSE = '{ ' + [21, 22, 23, 24, 25, 26, 27, 28].map(n => `if (tiles.a > ${n - 1}.5 && tiles.a < ${n}.5) c = t${n}(g, k, p, e);`).join(' ') + ' }';
// its mean colour from far, for the painted fronts of city/build.js: channel i of glaze g and drawing k. The same shares as at the end of every pattern above
const SHARE = { 21: .22, 22: .22, 23: 0, 24: .30, 25: .34, 26: .20, 27: .30, 28: .42 };
export const tileMean = (n, g, k, i) => n === 21 ? .56 * g + .22 * k + .22 * [.50, .245, .022][i] : (1 - SHARE[n]) * g + SHARE[n] * k;
