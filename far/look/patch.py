# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Repairs of far/tiles.js that need no new city: base bbdd89ce30cf (online) -> new/far/tiles.js. python3 far/look/patch.py"""
import pathlib
SHADE = 'mix(vec3(.49, .515, .495), vec3(.53, .66, .88), side)'      # flat ground, then kerb faces: the light from below is warm
COLOUR = {'aaa294': 'a29f98', 'd6cebd': 'c9c5bb', 'cbc4b4': 'b3b1a7', '9a9386': '97938b'}      # lane, square, pavement, kerb stone
here = pathlib.Path(__file__).resolve().parents[1] / 'cache/look'
s = (here / 'old/far/tiles.js').read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

# 0. the ground alone (must-fix of "avenida", Rua do Salitre): in the shade it went sand brown, beside the hand-built paving it has to be the same grey. House walls keep their own shade
swap("function addLight(s, lift = '.15', baked = false) {", "function addLight(s, lift = '.15', baked = false, shade = 'vec3(.68, .55, .43)') {")
swap("mix(vec3(.68, .55, .43), vec3(1.), open)", "mix(${shade}, vec3(1.), open)")
swap("whatever lies above it\n        diffuseColor.rgb = c;`,\n      );\n    addLight(s);", "whatever lies above it\n        diffuseColor.rgb = c;`,\n      );\n    addLight(s, '.15', false, GROUND_SHADE);")
swap("export function groundMaterial() {", "const GROUND_SHADE = '%s'; // the hand-built floors have their grey from shade() in parts/ground/lay-next.js\nexport function groundMaterial() {" % SHADE)
swap("c *= mix(1., (.66 + .38 * t.r) * (.90 + .17 * t.g), close);", "c *= mix(1., (.46 + .62 * t.r) * (.82 + .32 * t.g), close);")      # the small stones were hardly to be seen
for a, b in COLOUR.items(): swap(f"  '{a}',\n", f"  '{b}',\n")
(here / 'ground/far/tiles.js').write_text(s)

# 0b. ponds and basins: dark green water that takes the sky's colour where one looks along it, with ripples, instead of an even turquoise sheet (main, 25 December)
swap("        if (k == 14 && vAcross > .5) {", """        if (k == 14 && vAcross < .5) { vec2 q = at.xz * vec2(1.3, 2.1); float soft = 1. - smoothstep(.05, .5, px), wave = (n2(q + n2(at.xz * .7) * 1.5) - .5) * .6 + (n2(q * 3.7) - .5) * .4, flat_ = clamp(1. + normalize(rel).y + wave * .10 * soft, 0., 1.), sky_ = .04 + .96 * pow(flat_, 5.);
          c = mix(vec3(.040, .068, .045), vec3(.22, .39, .54), sky_) * (.88 + .24 * n2(at.xz * .23)); }
        if (k == 14 && vAcross > .5) {""")

# 1. roofs: the pale pink tints become the red of the real ones, measured with rooftone.py against photo 483: hue 12 to 14, saturation about .5; every third roof is old and brown; rain runs and lichen that stay visible from the viewpoints
swap("'ad6a4c b4775a a2624a b98468 c39b80 c9a88f 9a5d48 8a5342 a87258 b58d74 94694f 7d5042 a55c43 bb8a6c 9d7a66 8d7362 ab7d63 c4a48a 86594a 98826f b2704f a08a78 74503f bf9478'",
     "'a46954 ac715a 9a624f ac725b b0765d b0765d 936050 83564a a16955 ac725b 8b5f52 765148 9e634f af745d 936b5e 835e54 a36b56 b0765d 7c554b 8d665a a96f5a 946b5f 6c4a43 b0755d'")
swap("c *= .87 + .10 * mix(old, .5, smoothstep(.3, 1.5, px)) + .05 * smoothstep(0., 2.5, up);\n          vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); vec2 run = normalize(vec2(-n.z, n.x) + 1e-5);",
     "c *= .87 + .10 * mix(old, .5, smoothstep(.3, 1.5, px)) + .05 * smoothstep(0., 2.5, up);\n          vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); vec2 run = normalize(vec2(-n.z, n.x) + 1e-5);\n          float age = h2(vec2(floor(vHouse.w + .5), float(k)) + 3.); c *= mix(vec3(1.), vec3(.62, .68, .62), smoothstep(.62, .92, age)); float patch_ = n2(at.xz * .13 + 17.), drip = n2(vec2(dot(mod(at.xz, 64.), run) * 1.1, up * .16)); c *= mix(vec3(1.06, 1.03, 1.), vec3(.60, .60, .62), smoothstep(.35, .95, patch_ * .55 + drip * .45 + age * .28) * (.45 + .4 * age));")      # no // comment here: the line goes on
# 2. blank gables: plaster with rain runs from the top and old patches; 3. a shadow under every eave from afar; 4. blinds and sky in the windows instead of black holes
swap("step(128., raw)), k), close); } }\n        diffuseColor.rgb = c;", """step(128., raw)), k), close); }
          if (kind != 3 && k < 29 && (f < .5 || vHouse.y < 0.)) { vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); float h = dot(mod(at.xz, 64.), normalize(vec2(n.z, -n.x) + 1e-5)), runs = n2(vec2(h * 4.6, at.y * .09)) * (.55 + .6 * n2(vec2(h * .7, 3.))), old = n2(vec2(h * .28, at.y * .33) + 5.);      // blank walls and gables, not the cloth of the awnings (29 to 31)
            c = mix(c, vec3(.68, .65, .59), .20 + .35 * smoothstep(.45, .75, old)); c *= 1. - .30 * smoothstep(.42, .80, runs) - .10 * n2(vec2(h * 1.1, at.y * 1.3)); } }
        diffuseColor.rgb = c;""")
swap("vec3 glass = mix(vec3(.075, .085, .095), vec3(.30, .29, .26), step(.72, own) * .7);",
     "float down = step(.66, own) * fract(own * 7.3); vec3 glass = mix(vec3(.10, .115, .135), vec3(.21, .245, .28), fract(own * 3.7) * .8); glass = mix(glass, vec3(.47, .45, .40), step(q.y, mix(a.y, b.y, down)) * (1. - g) * .85);")
swap("vec3 fine = mix(mix(c, vec3(.82, .79, .72), frame * .7), glass, pane)",
     "c *= 1. - .38 * smoothstep(.16 + w.y, .0, p.y) * seen; vec3 fine = mix(mix(c, vec3(.82, .79, .72), frame * .7), glass, pane)")
# 5. review-roofs.md: tiles close by looked like checked cloth, and neighbouring roofs too alike
swap("c *= 1. - .16 * smoothstep(.36, .5, abs(fract(t) - .5)) * (1. - smoothstep(.2, .6, wt));", "c *= 1. - .07 * smoothstep(.36, .5, abs(fract(t) - .5)) * (1. - smoothstep(.2, .6, wt)); c *= 1. + .26 * (h2(floor(vec2(r, t)) + .5) - .5) * (1. - smoothstep(.25, .8, max(w, wt))); c *= .86 + .28 * h2(vec2(floor(vHouse.w + .5) * 3. + 11., float(k)));")
(here / 'new/far/tiles.js').write_text(s)
