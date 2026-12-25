# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two repairs of the dark crowns for app/shaders.js. 1: a leaf card is lit on the side its own normal points to, however its corners were drawn. The kit's cards are drawn at random, so half of them turned their normal away from the sun (leafstat.mjs: 'turned'); trees with 0 % turned stay as they are.
2: whether a tree stands in the sun was read from the sharp sun map only, which ends 60 m from you: beyond it every crown lost its scattered light and went black (Estrela's garden). There the wide map answers now.
  python3 parts/trees_lamps/leafside.py <shaders.js> [...]      writes into the file; twice does nothing"""
import pathlib, sys
AT = "  // Leaves: sun on the far side comes through yellower"
NEW = """  // A leaf card belongs to its crown: the side its normal points to is the lit one, however its corners run (half the kit's cards run the other way and took the light of the wrong side: black crowns).
  patch('normal_fragment_begin', 'normal *= faceDirection;', `#ifdef LEAF
      vec3 card = cross(dFdx(vViewPosition), dFdy(vViewPosition)); faceDirection = dot(card, vViewPosition) * dot(card, vNormal) < 0. ? -1. : 1.;
    #endif
    normal *= faceDirection;`);
"""
SUN = '    float lit = 0.; for (int i = 0; i < 4; i++) lit += step(c.z - 6. / SHADOW_RANGE,'
FAR = """    #ifdef WIDE_SIZE
      vec2 e = min(c.xy, 1. - c.xy); if (min(e.x, e.y) < .012) {      // the sharp map ends here
        vec4 d = vDirectionalShadowCoord[1]; e = min(d.xy, 1. - d.xy); if (min(e.x, e.y) < .004) return 1.;
        float far = 0.; for (int i = 0; i < 4; i++) far += step(d.z - 6. / WIDE_RANGE, textureLod(directionalShadowMap[1], d.xy + spiral(i, 4, 0.) * 1.2 / WIDE_SIZE, 0.).r);
        return far / 4.;
      }
    #endif
"""
def put(path):
    s = path.read_text()
    if NEW in s: return 'already in'
    assert s.count(AT) == s.count(SUN) == 1, f'{path}: place not found'; path.write_text(s.replace(AT, NEW + AT).replace(SUN, FAR + SUN)); return 'in'
if __name__ == '__main__':
    for f in sys.argv[1:]: print(f, put(pathlib.Path(f)))
