// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// fronts of tower blocks, flats and offices (look/modern.glsl): tiles.js puts them into the houses of a small city
export default `
      // ---------- tower blocks, flats and offices of the last hundred years: 16 paints; k 29 rows of windows, 30 flats, 31 glass. In metres like facade()
      const vec3 PAINT[16] = vec3[16](vec3(.700, .680, .630), vec3(.542, .503, .445), vec3(.460, .480, .500), vec3(.633, .575, .484), vec3(.740, .710, .650), vec3(.535, .438, .288), vec3(.500, .350, .279), vec3(.642, .564, .408), vec3(.720, .700, .660), vec3(.277, .194, .154), vec3(.360, .410, .330), vec3(.576, .465, .413), vec3(.550, .550, .530), vec3(.358, .204, .156), vec3(.340, .390, .450), vec3(.656, .604, .513));
      vec3 mirrored(vec3 R, float tilt) { float a = atan(R.x, R.z) * 5., roofs = .03 + .20 * h2(vec2(floor(a * 2.7), 3.)) + .05 * h2(vec2(floor(a * 9.), 5.)), y = R.y + tilt; vec3 block = vec3(.21, .195, .17) * (.55 + .7 * h2(vec2(floor(a * 2.7), 8.)));
        return mix(block, mix(vec3(.46, .56, .66), vec3(.15, .28, .52), smoothstep(.05, .75, y)), smoothstep(roofs - .006, roofs + .006, y)); }
      vec3 plasterOf(vec3 paint, float A) { return paint * (.93 + .08 * n2(vec2(A, at.y) * .5) + .05 * n2(vec2(A, at.y) * 13.)); }
      vec3 modern(int k, float f, int t, float shops) {
        vec3 dx = dFdx(rel), dy = dFdy(rel), near_ = vec3(mod(at.xz, 64.), at.y).xzy, N = normalize(cross(dx, dy)), T = normalize(vec3(N.z, 0., -N.x) + 1e-6), V = normalize(rel), paint = PAINT[t];
        vec2 p = vec2(mod(vHouse.x, 64.), vHouse.y), e = vec2(dot(dx, T), dot(dy, T)), v = vec2(dx.y, dy.y), px_ = vec2(dFdx(vHouse.x), dFdy(vHouse.x)), py_ = vec2(dFdx(vHouse.y), dFdy(vHouse.y)), w = vec2(length(e), length(v)) * .7 + 1e-4;
        float A = dot(near_, T), blur = smoothstep(.35, 1.3, max(w.x, w.y)); vec3 c = plasterOf(paint, A); if (f < .5) return c;
        float along = dot(px_, e) / max(dot(e, e), 1e-9), down = dot(py_, v) / max(dot(v, v), 1e-9); if (along < 0.) { T = -T; along = -along; }
        float bay = 1. / max(along, .05), tall = clamp(-1. / min(down, -.05), 2., 6.), fromTop = p.y * tall; vec2 cell = floor(p), q = fract(p); if (p.y < 0. ) return c;
        float g = step(f - 1., cell.y), U = (q.x - .5) * bay, H = (1. - q.y) * tall, own = h2(cell + f * 13. + float(t) * 7.), hi_ = float(t / 4), tone = float(t % 4), odd = mod(hi_, 2.), facing = max(abs(dot(V, N)), .2);
        vec2 deep = vec2(dot(V, T), V.y) / facing; vec3 R = reflect(V, N), air = mirrored(R, (own - .5) * .05); float fres = .05 + .75 * pow(1. - min(facing, 1.), 4.);
        float light_ = smoothstep(.30, .45, dot(paint, vec3(.3, .6, .1))); vec3 trim = mix(vec3(.60, .57, .51), min(paint * 1.22 + .03, vec3(.80)), light_);      // frames, sills, floor lines
        // rain: from the edge of the roof downwards, uneven
        float wet = n2(vec2(A * .55, 4.)) * n2(vec2(A * 3.1, 9.)); c *= 1. - .50 * smoothstep(.12, .55, wet) * exp(-fromTop / (.6 + 5. * n2(vec2(A * .8, 21.))));
        if (p.y > f) { c = mix(vec3(.42, .39, .34), paint * .6, .3) * (.9 + .15 * n2(vec2(A, at.y) * 3.)); return c; }
        vec3 outc = mix(c, trim, .8 * step(fromTop, .28)); outc *= 1. - .35 * bar(fromTop - .33, .04, w.y);
        float half_, lo, hi, in_ = .16, wall_ = 0.; vec3 inc;
        if (g < .5) {
          float pair = k == 30 ? odd * step(1.5, mod(cell.x + tone, 4.)) : 0., loggia = k == 30 ? (1. - odd) * step(1.5, mod(cell.x + tone, 3.)) : 0.;
          if (k == 31) { half_ = bay * .5 - .035; lo = .02; hi = tall - .05; in_ = .03; outc = vec3(.27, .28, .29); }
          else if (k == 29) { half_ = odd > .5 ? bay * .41 : bay * .5 + .1; lo = .92; hi = min(2.45, tall - .5); in_ = .20; outc = mix(outc, trim, .6 * bar(H - .05, .08, w.y)); }
          else { half_ = mix(min(.74, bay * .30), min(1.08, bay * .42), pair); lo = mix(.95, .06, pair); hi = min(2.32, tall - .45); in_ = .20; outc = mix(outc, trim, .35 * bar(H - .02, .06, w.y)); }
          if (loggia > .5) { half_ = bay * .5 - .14; lo = 1.02; hi = tall - .24; in_ = 1.25; }
          // under every sill the wall is a little darker, in a few uneven runs
          float under_ = (lo - H); if (k != 31 && under_ > 0.) outc *= 1. - .26 * step(.35, own) * bar(U, half_ + .08, .06) * smoothstep(.35, .8, n2(vec2(A * 5.3, own * 40.))) * exp(-under_ * 2.6);
          float frame = k == 31 ? 0. : bar(U, half_ + .11, w.x) * smoothstep(lo - .10 - w.y, lo - .10 + w.y, H) * (1. - smoothstep(hi + .11 - w.y, hi + .11 + w.y, H)); outc = mix(outc, trim, frame * (loggia > .5 ? .5 : .95));
          if (k != 31 && loggia + pair < .5) { outc = mix(outc, trim * 1.05, bar(U, half_ + .17, w.x) * bar(H - lo + .06, .055, w.y)); outc *= 1. - .40 * bar(U, half_ + .17, w.x) * bar(H - lo + .15, .035, w.y); }      // the sill and its shadow
          float open = bar(U, half_, w.x) * smoothstep(lo - w.y, lo + w.y, H) * (1. - smoothstep(hi - w.y, hi + w.y, H));
          if (open > 0.) { vec2 P = vec2(U, H) + deep * in_; float out_x = abs(P.x) - half_, blind = lo + (hi - lo) * (1. - (own < .30 ? .0 : own < .72 ? .22 + .5 * fract(own * 17.) : own < .84 ? 1. : .12)); bool past = loggia > .5 ? (out_x > 0. || P.y > hi) : max(out_x, max(lo - P.y, P.y - hi)) > 0.;
            if (k == 31 || (k == 29 && odd < .5)) past = P.y < lo || P.y > hi;
            if (past) inc = loggia > .5 ? paint * (P.y > hi ? .30 : .42) : trim * (P.y < lo ? .85 : .42);
            else {
              if (loggia > .5) { float d_ = bar(P.x, half_ * .62, w.x) * step(P.y, 2.2); inc = paint * .42 * (.65 + .35 * smoothstep(tall, 1., P.y)); P.x /= max(half_ * .62, .1); vec3 pane = mix(vec3(.05, .055, .06), air, fres * .5); pane = mix(pane, vec3(.40, .38, .34), max(bar(abs(P.x) - 1., .07, w.x), bar(P.x, .04, w.x))); inc = mix(inc, pane, d_); }
              else { vec2 Q = P + deep * .5, room = vec2(fract(Q.x / bay + .5), clamp((Q.y - .2) / (tall - .4), .02, .98)); float pick = floor(fract(own * 7.) * 15.99); vec3 inside_ = textureGrad(rooms, (vec2(mod(pick, 4.), floor(pick / 4.)) + clamp(room, .02, .98)) / 4., vec2(e.x, v.x) * .09, vec2(e.y, v.y) * .09).rgb;
                if (k == 31) { inside_ = inside_ * .18 + vec3(.012, .018, .024); fres = .24 + .66 * fres; inside_ = mix(inside_, vec3(.05, .06, .07), smoothstep(tall - .75 - w.y, tall - .75 + w.y, H)); }
                inc = inside_ * .8 + air * fres; float slat = .86 + .14 * smoothstep(.15, .4, abs(fract(P.y / .055) - .5)) * (1. - smoothstep(.015, .04, w.y));
                if (k != 31) inc = mix(inc, vec3(.60, .585, .54) * slat * (.85 + .2 * fract(own * 31.)), smoothstep(blind - w.y, blind + w.y, P.y)); else if (own > .93) inc = mix(inc, vec3(.30, .31, .31), .35 * step(tall * .45, P.y));
                float bars = k == 31 ? bar(P.x, .02, w.x) * .7 : max(bar(abs(P.x) - half_, .055, w.x), max(bar(P.x, .035, w.x), max(bar(P.y - lo, .05, w.y), bar(P.y - hi, .05, w.y)))); if (k == 29 && odd < .5) bars = max(bars, bar(abs(P.x) - bay * .5, .06, w.x));
                inc = mix(inc, k == 31 ? vec3(.20, .21, .22) : light_ > .5 && tone > 1.5 ? vec3(.16, .15, .14) : vec3(.62, .61, .58), clamp(bars, 0., 1.)); inc *= .70 + .30 * smoothstep(0., .3, hi - P.y); } }
            outc = mix(outc, inc, open); }
          if (loggia > .5) outc = mix(outc, plasterOf(min(paint * 1.12, vec3(.8)), A) * (H < .08 ? .7 : 1.), bar(U, bay * .5 - .06, w.x) * step(H, 1.02));
          if (pair > .5) { outc *= 1. - .35 * smoothstep(tall - .9, tall, H); if (distance(at, cameraPosition) > 245.) outc = mix(outc, min(paint * 1.12, vec3(.8)), step(H, 1.0)); }      // in the shade of the balcony above; beyond that distance there is none, and it is drawn on the wall
        } else {
          float G = floor((p.x - 1.) / 3.), X = (p.x - 1. - 3. * G - 1.5) * bay, W = 1.5 * bay, pick = h2(vec2(G + float(t) * 3., f + 1.)), trade = h2(vec2(G * 1.7 + 5., float(t) + f)), top_ = min(2.78, tall - .55); bool shop = shops > .5 && pick < .66, shutter = shops > .5 && !shop && pick < .80, lobby = shops < .5 && k != 30 && pick > .3, garage = shops < .5 && k == 30 && pick > .3 && pick < .48, flat_ = shops < .5 && k == 30 && pick >= .48;
          vec3 clad = mix(vec3(.47, .44, .385), mix(vec3(.30, .29, .28), paint * .8, step(.6, h2(vec2(tone, f)))), step(.45, h2(vec2(f, hi_ + 3.)))); vec2 slab = vec2(A / 1.2, at.y / .62), sw = fwidth(slab) + 1e-4, se = abs(fract(slab) - .5); clad *= (.90 + .14 * h2(floor(slab)) * (1. - smoothstep(.2, .7, sw.x)) + .08 * n2(vec2(A, at.y) * 9.)); clad *= 1. - .35 * max(1. - smoothstep(0., .008 + sw.x, .5 - se.x), 1. - smoothstep(0., .012 + sw.y, .5 - se.y)) * (1. - smoothstep(.15, .5, max(sw.x, sw.y)));
          outc = clad; outc = mix(outc, trim, bar(H - tall + .10, .12, w.y)); outc *= 1. - .3 * smoothstep(.5, .0, H) * n2(vec2(A * 2.1, 7.));
          vec3 metal = trade < .25 ? vec3(.045, .05, .055) : trade < .45 ? vec3(.30, .30, .29) : trade < .6 ? vec3(.10, .035, .03) : trade < .75 ? vec3(.03, .075, .055) : trade < .9 ? vec3(.09, .06, .035) : vec3(.55, .54, .51);
          float Xo = X; half_ = W - .20; lo = .32; hi = top_; in_ = .24; float door = 0., dx_ = (floor(trade * 2.99) - 1.) * bay, warm = trade;
          if (shop || lobby) { door = bar(X - dx_, .56, w.x); if (abs(X - dx_) < .56) lo = .02; if (lobby) { lo = .06; hi = tall - .45; } }
          else if (shutter) lo = .02; else if (garage) { half_ = min(1.35, W - .5); lo = .0; hi = 2.35; in_ = .30; }
          else if (flat_) { Xo = U; half_ = min(.52, bay * .3); lo = 1.30; hi = 2.25; } else { half_ = 1.0; lo = .04; hi = 2.45; in_ = .55; }
          float open = bar(Xo, half_, w.x) * smoothstep(lo - w.y, lo + w.y, H) * (1. - smoothstep(hi - w.y, hi + w.y, H));
          float frame = bar(Xo, half_ + .10, w.x) * smoothstep(lo - .1 - w.y, lo - .1 + w.y, H) * (1. - smoothstep(hi + .10 - w.y, hi + .10 + w.y, H)); outc = mix(outc, shop || shutter ? metal : trim, frame * (shutter ? .5 : .9));
          vec2 P = vec2(Xo, H) + deep * in_;
          if (abs(P.x) > half_ || P.y > hi || P.y < min(lo, .02)) inc = clad * (P.y > hi ? .38 : .55);
          else if (shutter || garage) { inc = (garage ? (trade < .5 ? vec3(.10, .14, .11) : vec3(.42, .41, .38)) : vec3(.36, .37, .37)) * (.80 + .24 * smoothstep(.1, .45, abs(fract(P.y / (garage ? .5 : .09)) - .5)) * (1. - smoothstep(.03, .09, w.y))) * (.9 + .15 * n2(P * 3.)); }
          else if (flat_) { inc = mix(vec3(.035, .04, .045), air, fres); inc = mix(inc, vec3(.60, .58, .53), step(own, .4) * step(1.6, P.y)); inc = mix(inc, vec3(.10, .10, .095), step(abs(fract(U / .13) - .5), .10) * (1. - smoothstep(.02, .06, w.x))); }
          else {      // one looks into a room 4 m deep: back wall with shelves, floor, ceiling with lamps
            vec3 far_; float back_ = shop ? 3.6 : 5., high = hi + .25, s = back_; if (deep.y < -1e-4) s = min(s, (.02 - P.y) / deep.y); else if (deep.y > 1e-4) s = min(s, (high - P.y) / deep.y); vec2 Q = P + deep * s; Q.x += trade * 20.; vec3 tint_ = shop ? mix(vec3(.80, .66, .47), vec3(.70, .74, .76), step(.55, warm)) : vec3(.62, .58, .50);
            // four calm kinds of shop: lit shelves in straight rows, a counter in a plain room, a blind half down, a curtain
            float sort_ = shop ? fract(trade * 13.) : 1.;
            if (s > back_ - .01) { far_ = tint_ * (.24 + .10 * n2(Q * .8));
              if (sort_ < .32 && Q.y < 2.3) { float r = Q.y / .42, i_ = floor(r), y_ = fract(r), seen_ = 1. - smoothstep(.25, .8, max(w.x, w.y) * 3.); vec3 row = mix(tint_ * .30, mix(vec3(.26, .20, .15), vec3(.24, .25, .24), h2(vec2(i_, trade * 40.))), .6);
                far_ = mix(tint_ * .46, row * (1. + seen_ * .35 * (n2(vec2(Q.x * 9., i_ * 7.)) - .5)), step(.12, y_) * step(y_, .74)); far_ = mix(far_, tint_ * .62, step(y_, .07)); }
              else if (sort_ < .72 && shop) far_ = mix(far_, tint_ * .13, step(Q.y, 1.05) * bar(mod(Q.x, 6.) - 3., 2.1, .03));
              if (!shop) far_ = mix(far_, vec3(.05, .05, .055), bar(mod(Q.x, 3.) - 1.5, .5, .02) * step(Q.y, 2.1)); }
            else if (deep.y < 0.) far_ = tint_ * .20 * (1. - .10 * s); else { vec2 lamp = abs(fract(vec2(Q.x / 1.5, s / 1.2)) - .5); far_ = tint_ * .34 + vec3(1.1, 1., .85) * step(max(lamp.x, lamp.y), .13); }
            vec2 Z = P + deep * .15; if (sort_ >= .72 && shop) { float fold = .82 + .18 * sin(Z.x * 38. + 2. * n2(Z * vec2(3., .4))) * (1. - smoothstep(.05, .16, w.x)); vec3 cloth = mix(vec3(.36, .33, .28), vec3(.24, .26, .26), step(.5, fract(trade * 29.)));
              far_ = sort_ < .92 ? mix(far_, cloth * (.92 + .08 * smoothstep(.0, .3, abs(fract(Z.y / .22) - .5))), step(hi - (hi - lo) * (.3 + .35 * fract(trade * 17.)), Z.y)) : cloth * fold * .8; }
            inc = far_ * (.20 + .22 * step(.7, fract(trade * 3.))) + air * (.10 + fres * 1.1); float bars = max(bar(abs(Xo) - half_, .05, w.x), max(bar(H - hi, .05, w.y), max(bar(H - lo, .05, w.y), bar(H - 2.12, .025, w.y)))); bars = max(bars, bar(abs(X - dx_) - .56, .035, w.x)); if (shop || lobby) bars = max(bars, bar(abs(X) - bay * .5, .022, w.x)); else bars = max(bars, bar(X, .04, w.x));
            if (door > .5 && (shop || lobby)) bars = max(bars, bar(X - dx_ - .42, .018, w.x) * bar(H - 1.08, .22, w.y)); inc = mix(inc, shop ? metal : vec3(.10, .095, .09), clamp(bars, 0., 1.)); }
          outc = mix(outc, inc, open);
          if (shop || shutter) { float sign = bar(X, W - .22, w.x) * bar(H - hi - .27, .20, w.y); outc = mix(outc, mix(metal * 1.8 + .02, vec3(.66, .64, .59), step(.6, fract(trade * 7.))), sign); outc *= 1. - .35 * bar(X, W - .22, w.x) * bar(H - hi - .05, .03, w.y); }
          else if (!lobby && !garage && !flat_) outc *= 1. - .45 * bar(X, 1.5, .1) * bar(H - 2.72, .05, w.y);
        }
        vec3 far2 = g > .5 ? mix(c * .85, vec3(.12), .5) : k == 31 ? mix(vec3(.05, .06, .07), air, .45) : mix(c, vec3(.13, .14, .155), k == 29 ? .40 : .22);
        return mix(outc, far2, blur); }`;
