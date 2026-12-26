// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Changes to three's own material shader, then the full-screen passes. All light is linear until FINAL.
import { ShaderChunk, WebGLRenderTarget, DepthTexture, RedFormat, NearestFilter, UnsignedShortType, UnsignedIntType } from 'three';

function patch(chunk, from, to) {   // fail loudly if a three upgrade moves the line
  if (!ShaderChunk[chunk].includes(from)) throw new Error(`three shader changed: ${chunk}`);
  ShaderChunk[chunk] = ShaderChunk[chunk].replace(from, to);
}

export function patchMaterials({ shadowSize, shadowRange, westWall }) {
  // Sun shadow with a real 0.53 degree sun: sharp at contact, softer the further away the thing casting it is.
  ShaderChunk.shadowmap_pars_fragment += /* glsl */`
#ifndef SHADOW_SIZE      // a material may bring its own: the street page draws Rossio with Rossio's shadow map
  #define SHADOW_SIZE ${shadowSize.toFixed(1)}
  #define SHADOW_RANGE ${shadowRange.toFixed(1)}
  #define WEST_X ${westWall.x}
  #define WEST_H ${westWall.h}
  #define WEST_SLOPE ${westWall.slope}
#endif
#ifndef WEST_FROM      // from where to where that block runs, along z. A slope of 0: there is none
  #define WEST_FROM ${westWall.from ?? '-1e9'}
  #define WEST_TO ${westWall.to ?? '1e9'}
#endif
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0 && defined(STANDARD)
  vec2 spiral(int i, int n, float phi) { float a = float(i) * 2.3999632 + phi; return sqrt((float(i) + .5) / float(n)) * vec2(cos(a), sin(a)); }
  float crownSun(sampler2D map, vec4 c) {   // is this tree in the sun at all? What stands within 6 m towards the sun does not count: those are its own leaves, and their light is what scatters on
    #ifdef WIDE_SIZE
      vec2 e = min(c.xy, 1. - c.xy); if (min(e.x, e.y) < .012) {      // the sharp map ends here
        vec4 d = vDirectionalShadowCoord[1]; e = min(d.xy, 1. - d.xy); if (min(e.x, e.y) < .004) return 1.;
        float far = 0.; for (int i = 0; i < 4; i++) far += step(d.z - 6. / WIDE_RANGE, textureLod(directionalShadowMap[1], d.xy + spiral(i, 4, 0.) * 1.2 / WIDE_SIZE, 0.).r);
        return far / 4.;
      }
    #endif
    float lit = 0.; for (int i = 0; i < 4; i++) lit += step(c.z - 6. / SHADOW_RANGE, textureLod(map, c.xy + spiral(i, 4, 0.) * 1.2 / SHADOW_SIZE, 0.).r);
    return lit / 4.;
  }
  #ifdef WIDE_SIZE      // the whole square once more, coarser: everything beyond the sharp map of the finished corner
  float wideShadow(float phase) {
    vec4 c = vDirectionalShadowCoord[1]; c.xyz /= c.w; vec2 edge = min(c.xy, 1. - c.xy); if (min(edge.x, edge.y) < .001 || c.z > 1.) return 1.;
    float lit = 0., phi = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.06711056, .00583715))));      // phase: another grain in every frame, which the blend over time smooths
    for (int i = 0; i < 8; i++) { vec2 o = spiral(i, 8, phi) * .13; lit += step(c.z - (.05 + 1.35 * length(o)) / WIDE_RANGE, textureLod(directionalShadowMap[1], c.xy + o / WIDE_SIZE, 0.).r); }
    return lit / 8.;
  }
  #endif
  float sunShadow(sampler2D map, float phase, vec4 c) {
    vec3 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz;
    vec2 edge = min(c.xy, 1. - c.xy);
    #ifdef WIDE_SIZE
      float beyond = 1. - smoothstep(.002, .03, min(edge.x, edge.y)); if (beyond > .999) return wideShadow(phase); if (beyond > fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.00583715, .06711056))))) return wideShadow(phase);      // over the last two metres one map fades into the other
    #endif
    if (min(edge.x, edge.y) < .002)   // outside the map only the long west block matters: where does the ray to the sun cross it?
      return WEST_SLOPE <= 0. || w.x < WEST_X || w.z < WEST_FROM || w.z > WEST_TO ? 1. : smoothstep(WEST_H - .15, WEST_H + .15, w.y + (w.x - (WEST_X)) * WEST_SLOPE);
    const float S = SHADOW_SIZE, D = SHADOW_RANGE;
    if (phase > 100.) return step(c.z - .08 / D, textureLod(map, c.xy, 0.).r);      // the basin's mirror picture: rippled and half size, hard edges do not show
    float phi = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.06711056, .00583715))));
    const float R = .14, SLOPE = 1.35;
    float n = 0., sum = 0.;
    #ifdef RIPPLE   // cloudy, moving water spreads the light under its surface: a wide blur that sways with the waves, no sharp edge
    { float lit = 0.; vec2 sway = c.xy + waterBend * .25 / S;
      for (int i = 0; i < 10; i++) { vec2 o = spiral(i, 10, 1.3) * .55; lit += step(c.z - (.012 + SLOPE * (length(o) + .15)) / D, textureLod(map, sway + o / S, 0.).r); }
      return smoothstep(0., 1., lit / 10.); }
    #endif
    for (int i = 0; i < 10; i++) {
      vec2 o = spiral(i, 10, phi) * R; float d = textureLod(map, c.xy + o / S, 0.).r;
      if (d < c.z - (.012 + SLOPE * length(o)) / D) { n++; sum += d; }
    }
    if (n < .5) return 1.;
    if (n > 9.5) return 0.;
    float r = clamp((c.z - sum / n) * D * .0046, 2. * S / float(textureSize(map, 0).x), R), lit = 0.;      // at least two texels wide: less showed the texels as teeth where the sun grazes a wall
    for (int i = 0; i < 16; i++) {
      vec2 o = spiral(i, 16, phi) * r; lit += step(c.z - (.012 + SLOPE * length(o)) / D, textureLod(map, c.xy + o / S, 0.).r);
    }
    return lit / 16.;
  }
#elif defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0      // the simple city (Lambert): four looks at the same map, its own drawn shadows go on where that map ends
  float sunShadow(sampler2D map, float phase, vec4 c) {
    c.xyz /= c.w; vec2 edge = min(c.xy, 1. - c.xy); if (min(edge.x, edge.y) < .001 || c.z > 1.) return 1.;
    float lit = 0.; for (int i = 0; i < 4; i++) lit += step(c.z, textureLod(map, c.xy + (vec2(i & 1, i >> 1) - .5) * 1.5 / vec2(textureSize(map, 0)), 0.).r);
    return lit / 4.;
  }
#endif`;
  patch('lights_fragment_begin',
    'getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] )',
    '( UNROLLED_LOOP_INDEX > 0 ? 1. : sunShadow( directionalShadowMap[ 0 ], directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ 0 ] ) )');

  patch('lights_fragment_begin', 'irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );', '\n#ifndef STANDARD\nirradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );\n#endif\n');      // only the simple city (Lambert) takes that light, everything else the environment

  // Small bumps that a mip level has averaged away come back as roughness, so far paving does not sparkle (Toksvig).
  patch('normal_fragment_maps', 'mapN.xy *= normalScale;', /* glsl */`
  #ifdef STANDARD
    { float l = clamp(length(mapN), .1, 1.); float a = roughnessFactor * roughnessFactor;
      roughnessFactor = pow(min(a * a + max((1. - l) / l - .015, 0.), 1.), .25); }
  #endif
  mapN.xy *= normalScale;`);

  ShaderChunk.uv_pars_vertex += `
#if defined(LM_TILES) && defined(USE_LIGHTMAP)
  attribute vec4 lmTile;   // x, y, width, height of this copy's place in the part's lightmap
#endif`;
  ShaderChunk.uv_vertex += `
#if defined(LM_TILES) && defined(USE_LIGHTMAP)
  vLightMapUv = vLightMapUv * lmTile.zw + lmTile.xy;
#endif`;

  // Wear painted on the vertices as `_ROUGH` multiplies the roughness texture.
  ShaderChunk.uv_pars_vertex += '\n#ifdef ROUGH_WEAR\n  attribute float _rough; varying float vRough;\n#endif';
  ShaderChunk.uv_vertex += '\n#ifdef ROUGH_WEAR\n  vRough = _rough;\n#endif';
  ShaderChunk.uv_pars_fragment += '\n#ifdef ROUGH_WEAR\n  varying float vRough;\n#endif';
  ShaderChunk.roughnessmap_fragment += '\n#ifdef ROUGH_WEAR\n  roughnessFactor *= vRough;\n#endif';

  // Water: 12 waves of 80 cm to 7 cm, each at its real speed, in short broken trains (POOL: the basin's middle, RING: where the curtain lands, from rossio.js). Waves too small for the pixel (seen along their own direction) turn into roughness.
  ShaderChunk.normal_pars_fragment += /* glsl */`
#ifdef RIPPLE
  vec3 waterMirror = vec3(0.); vec2 waterBend = vec2(0.); uniform float waterTime, mirrorLevel; uniform sampler2D mirror; uniform mat4 mirrorProj;
  vec3 mirrored(vec3 pos, vec3 n, float rough, vec3 far) {   // what the basin reflects: the picture rossio.js took from under the water, bent by the ripples
    vec3 up = viewMatrix[1].xyz, world = ((vec4(pos, 1.) - viewMatrix[3]) * viewMatrix).xyz; if (abs(world.y - mirrorLevel) > .1) return far;
    vec3 ray = reflect(normalize(pos), n); ray -= 2. * max(dot(ray, up), .02) * up;
    vec4 q = mirrorProj * vec4(pos + ray * 5., 1.); vec2 uv = q.xy / q.w * .5 + .5; uv.x = 1. - uv.x;   // 5 m: about how far the figures and jets are
    return textureLod(mirror, clamp(uv, .002, .998), 8. * rough * rough).rgb;
  }
  vec3 ripple(vec3 w, out float lost) {
    vec2 q = w.xz, p = q + .3 * sin(q.yx * .83 + vec2(0., 1.9) + waterTime * .11) + .09 * sin(q.yx * 2.9 + vec2(2.3, .4) - waterTime * .23);   // bent at two scales: no crest runs straight for long
    vec2 slope = vec2(0.), sx = dFdx(q), sy = dFdy(q); lost = 0.;
    float r = length(q - POOL) - RING, chop = 1. + 1.3 * exp(-r * r / 1.4), calm = 1. - .35 * smoothstep(1.5, 3.6, r);   // choppier where the curtain lands, calmer towards the rim
    for (int i = 0; i < 12; i++) {      // directions 30, 60, 120 and 150 degrees off the square's axes, give or take 12: none lies flat across a view along them
      float f = float(i), k = 8. * pow(1.25, f), a = .5236 * (1. + mod(f, 2.)) + 1.5708 * floor(mod(f, 4.) / 2.) + .2 * sin(f * 1.7) + 3.1416 * step(6., f);
      vec2 d = vec2(cos(a), sin(a)), n = vec2(-d.y, d.x);
      float patchy = .25 + .75 * smoothstep(-.4, .6, sin(dot(n, p) * k / 4.5 + f * 2.1 + waterTime * .17) * sin(dot(d, p) * k / 7. - f * 1.3 - waterTime * .13 + 1.));   // each train of waves lives in patches a few waves long and wide
      float amp = RIPPLE * .6 * patchy * calm * (f > 4.5 ? chop : 1.), seen = 1. - smoothstep(.8, 2.5, k * max(abs(dot(d, sx)), abs(dot(d, sy))));
      slope += d * amp * seen * cos(dot(d, p) * k - waterTime * sqrt(9.81 * k + 7.3e-5 * k * k * k) + f * 1.7); lost += amp * amp * (1. - seen);
    }
    return normalize(vec3(-slope.x, 1., -slope.y));
  }
#endif`;
  ShaderChunk.normal_fragment_maps += /* glsl */`
#ifdef RIPPLE
  { float lost; vec3 flat_ = ripple(((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz, lost), n = (viewMatrix * vec4(flat_, 0.)).xyz;
    waterBend = flat_.xz; normal = dot(n, normal) < 0. ? -n : n; roughnessFactor = pow(min(pow(roughnessFactor, 4.) + lost, 1.), .25);
    vec3 up = viewMatrix[1].xyz, bent = normal - up * dot(normal, up);
    diffuseColor.rgb *= clamp(1. + 1.5 * dot(bent, normalize(viewMatrix[0].xyz + viewMatrix[2].xyz)), .75, 1.35);      // ripples gather and spread the light under them
    diffuseColor.a = 1. - (1. - diffuseColor.a) * smoothstep(.05, 1.4, dot(normalize(vViewPosition), up)); }      // seen flat, the way through the water is long and nothing shows below
#endif`;

  // Glass: old panes are never quite flat. Slow waves of a few hundredths of a degree bend what they mirror (more, and the far ground heaves like dunes).
  ShaderChunk.normal_fragment_maps += /* glsl */`
#ifdef GLASS
  { vec3 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz;
    normal = normalize(normal + mat3(viewMatrix) * (.0004 * vec3(sin(w.y * 7. + w.z * 4.3), sin(w.z * 5.1 - w.x * 3.7 + 1.), sin(w.x * 6.3 + w.y * 4.9 + 2.)))); }
#endif`;

  // A probe shows the street from one point, so a pane far from it mirrored the paving as dunes at waist height. A mirrored ray that goes down
  // meets the ground; the probe is asked for the direction from its own place to that spot. Close to the horizon the ray meets something standing there before it meets
  // the ground: bent as well, trunks, stalls and doors were pressed flat into bright streaks. So it bends only from about 6 degrees down, fully from 20.
  patch('envmap_physical_pars_fragment', 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', /* glsl */`reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			#ifdef GLASS
			if (reflectVec.y < 0.) { vec3 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; reflectVec = normalize(mix(reflectVec, normalize(w + reflectVec * ((w.y - .1) / -reflectVec.y) - PROBE), smoothstep(.1, .35, -reflectVec.y))); }
			#endif`);

  // share of the sky a parasol or awning hides, from coverUnlit in rossio.js; a mesh without it reads 0
  ShaderChunk.uv_pars_vertex += '\n#if defined(STANDARD) && !defined(USE_LIGHTMAP)\n  attribute float cover; varying float vCover;\n#endif';
  ShaderChunk.uv_vertex += '\n#if defined(STANDARD) && !defined(USE_LIGHTMAP)\n  vCover = cover;\n#endif';
  ShaderChunk.uv_pars_fragment += '\n#if defined(STANDARD) && !defined(USE_LIGHTMAP)\n  varying float vCover;\n#endif';
  ShaderChunk.uv_pars_vertex += '\n#ifdef LEAF\n  attribute float leafSky; varying float vLeafSky;\n#endif';
  ShaderChunk.uv_vertex += '\n#ifdef LEAF\n  vLeafSky = leafSky;\n#endif';
  ShaderChunk.uv_pars_fragment += '\n#ifdef LEAF\n  varying float vLeafSky; const float LEAF_GLOW = .17;\n#endif';

  // A leaf card belongs to its crown: the side its normal points to is the lit one, however its corners run (half the kit's cards run the other way and took the light of the wrong side: black crowns).
  patch('normal_fragment_begin', 'normal *= faceDirection;', `#ifdef LEAF
      vec3 card = cross(dFdx(vViewPosition), dFdy(vViewPosition)); faceDirection = dot(card, vViewPosition) * dot(card, vNormal) < 0. ? -1. : 1.;
    #endif
    normal *= faceDirection;`);
  // Leaves: sun on the far side comes through yellower and brighter than what they reflect. They keep their coverage when the
  // texture gets small, or distant crowns would thin out.
  patch('lights_physical_pars_fragment', 'reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );', /* glsl */`
  #ifdef LEAF   // LEAF_LIGHT: share of the sun a leaf reflects, then what comes through from behind in red, green, blue. From the material's leaf_light, see rossio.js
    irradiance *= LEAF_LIGHT.x; reflectedLight.directDiffuse += saturate(-dot(geometryNormal, directLight.direction)) * directLight.color * BRDF_Lambert(material.diffuseContribution * LEAF_LIGHT.yzw);
  #endif
  reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );`);
  // Leaves smaller than a pixel: the pixel is covered as much as the texture is, so a far crown stays lacy. Only the shadow map, which has no partial cover, fattens them.
  patch('alphatest_fragment', '#ifdef USE_ALPHATEST', /* glsl */`#ifdef USE_ALPHATEST
  vec2 texel = vMapUv * vec2(textureSize(map, 0)), across = dFdx(texel), down = dFdy(texel); float lod = max(0., .5 * log2(max(dot(across, across), dot(down, down))));
  #ifndef ALPHA_TO_COVERAGE
    diffuseColor.a *= 1. + .25 * lod;
  #endif
  #ifdef LEAF
    diffuseColor.a *= smoothstep(.08, .35, abs(dot(normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))), normalize(vViewPosition))));      // a leaf card seen edge-on fades instead of standing there as a line
  #endif`);
  patch('alphatest_fragment', 'diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );',
    /* glsl */`float chance = fract(sin(dot(gl_FragCoord.xyz + vMapUv.xyx * 97., vec3(12.9898, 78.233, 4371.7))) * 43758.5453);      // each leaf draws its own lot, so layers add up; TAA smooths it
	diffuseColor.a = mix(smoothstep(alphaTest, alphaTest + fwidth(diffuseColor.a), diffuseColor.a), smoothstep(-.25, .25, diffuseColor.a * 1.35 - chance) * smoothstep(0., .05, diffuseColor.a), min(lod, 1.));      // the last factor: an empty texel must stay empty, or each card shows as a faint rectangle against the sky`);

  // A baked lightmap replaces the sky light instead of adding to it. The bumps still turn it (ratio of the probe seen by the
  // bumped and the flat normal), and rough reflections darken where little light arrives.
  patch('lights_fragment_maps', 'irradiance += lightMapIrradiance;', 'irradiance += lightMapIrradiance; vec3 lmFlat = vec3(1.);');
  ShaderChunk.lights_fragment_maps = 'float indoor = 1.;\n' + ShaderChunk.lights_fragment_maps;
  patch('lights_fragment_maps', 'irradiance += getIBLIrradiance( geometryNormal );', /* glsl */`
      #ifdef USE_LIGHTMAP
        lmFlat = getIBLIrradiance(nonPerturbedNormal) + 1e-4;
        irradiance *= clamp(luminance(getIBLIrradiance(geometryNormal)) / luminance(lmFlat), .35, 2.);
      #else
        #ifdef STANDARD      // the simple city takes the hemisphere light instead
        #if !defined(GLASS) && !defined(PLAIN)      // PLAIN: a block of walk.js. Rooms behind the west shop fronts (x -46.7) get little sky; the baked light knows this by itself
        { vec3 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; indoor = 1. - .88 * smoothstep(-47.1, -48., w.x) * step(-56., w.x) * step(w.y, 4.5);
          #ifdef WIDE_SIZE      // but the side streets there are open, and the passage under the Arco do Bandeira gets its light from both ends only
            if (w.z > -4.3 && w.z < 4.7 || w.z > 88.4 || w.z < -86.3) indoor = 1.;
            if (w.x > -2.4 && w.x < 2.9 && w.y < 5.5 && w.z > 101.9 && w.z < 112.5) { float in1 = min(w.z - 101.9, 112.5 - w.z) / 1.8; indoor *= .06 + .94 / (1. + in1 * in1); }
          #endif
        }
        #endif
        irradiance += indoor * getIBLIrradiance( geometryNormal ) * mix(vec3(1.), vec3(.64, .485, .32), vCover); indoor *= 1. - .75 * vCover;      // under a parasol: what comes through the cloth and back from the paving, warmer than the sky (matched to Blender)
        #endif
      #endif
      #ifdef LEAF      // as the mix in the trees' .blend: the near side reflects its share of the sky light, the far side's sky light comes through in the leaf's through colour
        irradiance = (LEAF_LIGHT.x * irradiance + LEAF_LIGHT.yzw * getIBLIrradiance(-geometryNormal)) * vLeafSky;
        #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0      // sun that other leaves of a sunlit crown pass on and throw back: without it the inside of a crown is far darker than in Blender (measured)
          irradiance += LEAF_GLOW * vLeafSky * vLeafSky * crownSun(directionalShadowMap[0], vDirectionalShadowCoord[0]) * directionalLights[0].color;      // no leaf colour here: the reflection below multiplies it in, twice made the crowns neon. Squared: deep leaves get far less of it, as in Blender
        #endif
      #endif`);
  patch('lights_fragment_maps', 'radiance += iblRadiance;', /* glsl */`
    #ifdef USE_LIGHTMAP
      iblRadiance *= mix(1., min(luminance(lightMapIrradiance) / luminance(lmFlat), 1.), smoothstep(.1, .5, material.roughness));
    #endif
    iblRadiance *= indoor;
    #ifdef LEAF
      iblRadiance *= vLeafSky * vLeafSky;      // shiny leaves deep in a crown mirror other leaves, not the blue sky
    #endif
    #ifdef RIPPLE
      iblRadiance = waterMirror = mirrored(-vViewPosition, normal, material.roughness, iblRadiance);
    #endif
    radiance += iblRadiance;`);

  // Alpha of solid things carries how much of their light is indirect; ambient occlusion only touches that share.
  patch('opaque_fragment', 'gl_FragColor = vec4( outgoingLight, diffuseColor.a );', /* glsl */`
#ifdef RIPPLE
  { vec3 up = viewMatrix[1].xyz, pos = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; float px = length(fwidth(pos));
    vec3 body = (reflectedLight.directDiffuse * .55 + reflectedLight.indirectDiffuse + diffuseColor.rgb * vec3(.44, .52, .54) * .9);   // cloudy water: light spreads under the surface, so shadows on it are half as deep
    float facing = 0., sunSeen = 0., glint = 0., patchy = .5 + .5 * sin(pos.x * 2.3 + waterTime * .7 + 1.7 * sin(pos.z * 1.9 - waterTime * .5)); patchy *= patchy * patchy;
    float land = exp(-pow((length(pos.xz - POOL) - RING) / 1.5, 2.)); patchy = mix(patchy, .35 + .65 * sqrt(patchy), land);      // where the curtain lands the water is choppy: more and steeper small faces catch the sun (photo 298)
    #if NUM_DIR_LIGHTS > 0      // glitter: how nearly this wave mirrors the sun into the eye, with the small chop no wave here draws (slopes of about 9 degrees) spread round it
    { vec3 hv = normalize(normalize(vViewPosition) + directionalLights[0].direction); float fc = max(dot(hv, normal), .05);
      facing = exp(-(1. - fc * fc) / (fc * fc) / mix(.05, .16, land)); sunSeen = saturate(luminance(reflectedLight.directDiffuse) / (luminance(diffuseColor.rgb) * .8 + 1e-4)); }
    #endif
    for (int k = 0; k < 2; k++) {      // fine sparks on every wave that faces the sun, and fewer, larger, blown ones where it faces it squarely; each lasts a ninth of a second
      float cell = k == 0 ? max(.008, px) : max(.045, 3.5 * px), seed = fract(sin(dot(floor(pos.xz / cell), vec2(12.9898, 78.233)) + float(k) * 7.1) * 43758.5453);
      float turn = waterTime * 9. + seed * 40., spark = fract(sin((floor(turn) + seed) * 91.7) * 4375.85), chance = k == 0 ? .9 * patchy * facing : .6 * patchy * smoothstep(.3, .8, facing);
      float hit = step(1. - chance, spark) * (1. - smoothstep(k == 0 ? .15 : .05, .5, length(fract(pos.xz / cell) - .5))) * sin(fract(turn) * 3.1416); glint += (k == 0 ? 60. : 110.) * hit * hit;
    }
    reflectedLight.directSpecular = reflectedLight.directSpecular * .15 + vec3(1., .96, .9) * sunSeen * glint;      // the sun shows as sparks gathered towards it, not as a sheet; with the sun behind you no wave is steep enough
    float F = .02 + .75 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 5.);      // real water reaches 1, but waves always show some of their steeper sides
    reflectedLight.indirectSpecular = waterMirror * F; outgoingLight = body * (1. - F) + reflectedLight.directSpecular + reflectedLight.indirectSpecular; }
#endif
#if defined(RIPPLE) || defined(GLASS)   // see-through water and panes still reflect at full strength
  outgoingLight += (reflectedLight.directSpecular + reflectedLight.indirectSpecular) * (1. / max(diffuseColor.a, .05) - 1.);
#endif
#if defined(OPAQUE) && defined(STANDARD)
  diffuseColor.a = clamp(luminance(reflectedLight.indirectDiffuse + reflectedLight.indirectSpecular + totalEmissiveRadiance) / max(luminance(outgoingLight), 1e-5), .15, 1.);   // its own glow is not sun: glowing parasols made the eye close under them. Never 0: see blendAlpha in rossio.js
#endif
gl_FragColor = vec4( max(outgoingLight, vec3(0.)), clamp(diffuseColor.a, 0., 1.) );      // never below 0: seen in the fountain's drops, and what is drawn behind them turned black`);
}

export const SKY_VS = /* glsl */`varying vec3 dir; void main() { dir = position; gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position.z = gl_Position.w; }`;
export const SKY_FS = /* glsl */`
uniform sampler2D clear, clouds; uniform vec3 toSun, ground, tone; uniform float power; uniform float disc; varying vec3 dir;
const float DEEP = 1.25;
void main() {
  vec3 d = normalize(dir);
  if (d.y < 0.) { gl_FragColor = vec4(ground, 1.); return; }
  vec2 a = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(d.y) / 1.5707963);
  vec2 gx = dFdx(a), gy = dFdy(a); gx.x -= round(gx.x); gy.x -= round(gy.x);   // atan jumps at the seam
  vec3 c = mix(vec3(1.), tone, disc) * textureGrad(clear, a, gx, gy).rgb;
  if (disc > .5) c = max(mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, DEEP), 0.);      // the sky you look at, never the light: deeper blue, most of all in the pale west round the sun
  c += 2.0 * textureGrad(clouds, a, gx, gy).rgb;   // 2.0 = CLOUD_MAX in parts/sky/build.py
  if (disc < .5) c = power * mix(c, vec3(dot(c, vec3(.2126, .7152, .0722))), .4);      // the light the sky gives, as in tools/render.py; the sky you look at keeps its blue
  c += disc * vec3(1., .96, .90) * 150. * smoothstep(.0052, .0043, length(d - toSun));
  gl_FragColor = vec4(c, 1.);
}`;

export const PASS_VS = /* glsl */`varying vec2 uv_; void main() { uv_ = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

export const AO_FS = /* glsl */`
uniform sampler2D depth, contact; uniform mat4 iproj, proj, toWorld; uniform vec4 contactBox; uniform bool baked; uniform vec2 px; uniform float phase; varying vec2 uv_;
vec3 at(vec2 uv) { vec4 p = iproj * vec4(vec3(uv, textureLod(depth, uv, 0.).r) * 2. - 1., 1.); return p.xyz / p.w; }
void main() {
  vec3 p = at(uv_); if (-p.z > 150.) { gl_FragColor = vec4(1.); return; }
  vec3 l = at(uv_ - vec2(px.x, 0.)), r = at(uv_ + vec2(px.x, 0.)), b = at(uv_ - vec2(0., px.y)), t = at(uv_ + vec2(0., px.y));
  vec3 dx = abs(l.z - p.z) < abs(r.z - p.z) ? p - l : r - p, dy = abs(b.z - p.z) < abs(t.z - p.z) ? p - b : t - p;
  vec3 n = normalize(cross(dx, dy));
  float R = .6, sr = min(R * proj[1][1] * .5 / -p.z, .25), noise = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.06711056, .00583715)))), phi = 6.2831853 * noise, s = 0.;
  const int N = 12;
  for (int i = 0; i < N; i++) {      // Alchemy ambient obscurance: how much nearby surface rises above this point's plane
    float k = (float(i) + noise) / float(N), a = float(i) * 2.3999632 + phi;
    vec3 v = at(uv_ + sr * k * vec2(cos(a) * px.x / px.y, sin(a))) - p; float d2 = dot(v, v);
    s += max(dot(v, n) - .004 + .001 * p.z, 0.) / (d2 + .003) * k * smoothstep(R * R, 0., d2);
  }
  // contact shade from rossio.js: what small things hide of the sky, known per 5 cm of ground. Where the light is baked, only what the bake was too coarse to hold (never brighter).
  vec3 w = (toWorld * vec4(p, 1.)).xyz; vec2 c = textureLod(contact, (vec2(w.x, -w.z) - contactBox.xy) * contactBox.zw, 0.).rg;
  float flat_ = (mat3(toWorld) * n).y, shade = flat_ > .6 ? (baked ? min(c.r / max(c.g, .05), 1.) : c.r) : mix(1., c.g, .7);      // legs and posts get the soft share (their own square counts as hidden), and only their feet
  gl_FragColor = vec4(clamp(1. - 1.8 * R * s / float(N), 0., 1.) * mix(1., shade, 1. - smoothstep(flat_ > .6 ? .25 : .14, flat_ > .6 ? .6 : .34, w.y)));
}`;

// Blend this frame into the history: follows each point as the camera moves; when it stands still it is a plain average.
// One pixel that is no number (0 / 0 in some material) would stay in the average of the pictures and in the eye for good: the whole picture black. By its bits, because a graphics driver may leave out isnan() and x != x
const FINE = /* glsl */`
bool broken(float v) { uint b = floatBitsToUint(v); return b != 0x7f800000u && (b & 0x7f800000u) == 0x7f800000u; }      // + infinity is fine: the sun, cut to 300 below
float fine(float v, float other) { return broken(v) ? other : v; }
vec3 fine(vec3 v, vec3 other) { return broken(v.r) || broken(v.g) || broken(v.b) ? other : v; }
`;
export const TAA_FS = FINE + /* glsl */`
uniform sampler2D cur, ao, depth, hist; uniform mat4 toPrev; uniform vec2 px; uniform float alpha; uniform bool same, moving; varying vec2 uv_;
vec3 old(vec2 u) { return fine(textureLod(hist, u, 0.).rgb, vec3(0.)); }
vec3 get(vec2 uv) { vec4 c = textureLod(cur, uv, 0.); c.a = fine(c.a, 1.); return min(fine(c.rgb, old(uv)), vec3(300.)) * (1. - (c.a > 1.05 ? 0. : clamp(c.a, 0., 1.)) * (1. - textureLod(ao, uv, 0.).r)); }      // broken: what stood there before
vec3 squash(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b))); }
vec3 unsquash(vec3 c) { return c / max(1. - max(c.r, max(c.g, c.b)), 1e-3); }
vec3 sharp(vec2 uv) {   // Catmull-Rom from 5 bilinear reads, so walking does not blur the paving
  vec2 p = uv / px, c = floor(p - .5) + .5, f = p - c, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f);
  vec2 w12 = w1 + w2, u0 = (c - 1.) * px, u3 = (c + 2.) * px, u12 = (c + w2 / w12) * px;
  float a = w12.x * w0.y, b = w0.x * w12.y, m = w12.x * w12.y, d = w3.x * w12.y, e = w12.x * w3.y;
  return max((old(vec2(u12.x, u0.y)) * a + old(vec2(u0.x, u12.y)) * b + old(u12) * m + old(vec2(u3.x, u12.y)) * d + old(vec2(u12.x, u3.y)) * e) / (a + b + m + d + e), 0.);
}
void main() {
  vec3 c = get(uv_); if (alpha >= 1.) { gl_FragColor = vec4(c, 1.); return; }
  float z = 1., wet = 0.; vec3 lo = vec3(1e3), hi = vec3(0.);
  float before = textureLod(hist, uv_, 0.).a, share = max(alpha, before / (1. + before));      // alpha of the history: this frame's share in it. After a drop has passed, the average starts anew; otherwise that one frame would stay for as long as you stand still
  if (same && !moving) { gl_FragColor = vec4(mix(old(uv_), c, share), share); return; }
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 u = uv_ + vec2(x, y) * px; vec3 s = squash(get(u)); lo = min(lo, s); hi = max(hi, s); z = min(z, textureLod(depth, u, 0.).r); wet = max(wet, fine(textureLod(cur, u, 0.).a, 0.));
  }
  float mixIn = wet > 1.05 ? .9 : same ? share : alpha;      // water moves even when you stand still, so it keeps only a short past
  if (same) { gl_FragColor = vec4(wet > 1.05 ? unsquash(mix(clamp(squash(old(uv_)), lo, hi), squash(c), mixIn)) : mix(old(uv_), c, mixIn), mixIn); return; }
  vec4 q = toPrev * vec4(vec3(uv_, z) * 2. - 1., 1.); vec2 u = q.xy / q.w * .5 + .5;
  if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) { gl_FragColor = vec4(c, 1.); return; }
  gl_FragColor = vec4(unsquash(mix(clamp(squash(sharp(u)), lo, hi), squash(c), mixIn)), mixIn);
}`;

// Like an eye: walking into the shade slowly brightens the picture (in stops, never below the exposure of tools/render.py).
export const EYE_FS = FINE + /* glsl */`
uniform sampler2D img, before, scene, depth; uniform float pin, speed, lod, widest; uniform vec3 sunAt; uniform vec2 px;
const float SUNLIT = .75; const vec2 SHARE = vec2(.004, .014);      // SUNLIT: how bright the brightest sunlit surface near you may get after the eye's gain (white paving then lands near 192 of 255); SHARE: from which share of the picture on it counts
bool inside(vec2 u) { return u.x > 0. && u.y > 0. && u.x < 1. && u.y < 1.; }
void main() {
  float sum = 0., all = 0.;
  for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) {      // the middle counts most, bright sky no more than sunlit stone
    vec2 u = (vec2(x, y) + .5) / 8.; float w = exp(-6. * dot(u - vec2(.5, .42), u - vec2(.5, .42)));
    sum += w * log2(clamp(fine(dot(textureLod(img, u, lod).rgb, vec3(.2126, .7152, .0722)), .2), .01, .5)); all += w;
  }
  float sun = 0.; if (sunAt.z > 0. && inside(sunAt.xy)) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) sun += step(12., textureLod(img, sunAt.xy + vec2(x, y) * 2.5 * px, 0.).r) / 9.;   // how much of the disc shows
  float top = 0., lit = 0.;      // sunlit ground and walls in view: how much of the picture (lit / 576) and how bright (a mean that leans hard to the brightest). The scene's alpha is the share of indirect light: low in the sun, 1 in shade and sky, above 1 on water
  for (int y = 0; y < 18; y++) for (int x = 0; x < 32; x++) {
    vec2 u = (vec2(x, y) + .5) / vec2(32., 18.); float a = fine(textureLod(scene, u, 0.).a, 1.), far = 70. / (700. - 699.9 * textureLod(depth, u, 0.).r);      // metres, for the camera's .1 to 700 m
    float s = a > 1.05 ? 0. : (1. - smoothstep(.45, .75, a)) * (1. - smoothstep(8., 25., far));      // sun on the ground round you counts, a sunlit square seen from deep in the shade does not
    float l = fine(dot(textureLod(img, u, 1.).rgb, vec3(.2126, .7152, .0722)), 1.); s *= step(l, .9);      // brighter than any sunlit stone: a lamp or a glint
    lit += s; top += s * pow(min(l, 1.), 24.);      // min: a glint to the 24th power is infinite, and 0 times that is no number at all
  }
  top = pow(top / max(lit, 1e-3), 1. / 24.); lit /= 576.;
  // widest: on the sunny square an eye stays used to the sun, whatever it looks at (.35 to 1.1); only well inside the shade of the west houses does it open to 2.2. Without it tilting the view changed the picture by two stops.
  // With sunlit stone in sight the eye must not open so far that the stone burns out (white paving near 190 of 255, as in photos 230 and 231); a few sunlit squares in a corner or a lamp do not count.
  vec2 old = textureLod(before, vec2(.5), 0.).rg; float want = min(clamp((-2.1 - sum / all) * .8, 0., widest), mix(2.2, max(log2(SUNLIT / max(top, .03)), 0.), smoothstep(SHARE.x, SHARE.y, lit)));
  want = max(want, .35) - .9 * sun;
  if (pin > -50.) want = pin;      // ?ev=1.2 in the address: fixed gain, to compare with tools/render.py --ev 1.2
  want = fine(want, .35); old = vec2(fine(old.r, want), fine(old.g, sun));
  gl_FragColor = vec4(mix(old.r, want, speed), mix(old.g, sun, min(1., speed * 6.)), top, lit);
}`;

export const FINAL_FS = /* glsl */`
uniform vec3 sunAt; uniform sampler2D eye; uniform sampler2D img; uniform sampler3D lut; uniform vec2 px; uniform float seed; varying vec2 uv_;
vec3 blur(float l) {
  vec2 s = px * exp2(l); vec3 c = vec3(0.);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += textureLod(img, uv_ + vec2(x, y) * s * .75, l).rgb * (x == 0 ? .5 : .25) * (y == 0 ? .5 : .25);
  return c;
}
float rnd(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
void main() {
  vec2 seen = textureLod(eye, vec2(.5), 0.).rg; float e = seen.r;
  vec3 c = mix(textureLod(img, uv_, 0.).rgb, (blur(2.) + blur(3.5) + blur(5.) + blur(6.5)) * .25, .035) * exp2(e);   // lens glow: 3.5 % of the light
  { vec2 d = (uv_ - sunAt.xy) * vec2(px.y / px.x, 1.); float r2 = dot(d, d), a = atan(d.y, d.x);      // sun in the lens: a burnt-out core, a wide veil, faint rays
    c += seen.g * vec3(1., .95, .86) * (6. * exp(-r2 * 900.) + 1.1 * exp(-r2 * 60.) * (1. + .25 * sin(a * 7. + 1.) * sin(a * 11.)) + .22 * exp(-sqrt(r2) * 3.2)); }
  c = texture(lut, (log2(max(c, 2.5e-4)) + 12.) / 18. * (47. / 48.) + .5 / 48.).rgb;
  gl_FragColor = vec4(c + (rnd(gl_FragCoord.xy) - rnd(gl_FragCoord.yx + 7.)) / 255., 1.);   // dither: no bands in the sky
}`;

// three hangs an unused colour picture of 4 bytes a pixel on every sun map: 268 MB for the one of Rossio. This one takes 1. half: 16 bits of depth, enough where the lamp sees no more than a few hundred metres
export function slimMap(light, half = true) {
  const s = light.shadow, { x, y } = s.mapSize, map = s.map = new WebGLRenderTarget(x, y, { format: RedFormat, minFilter: NearestFilter, magFilter: NearestFilter });
  map.depthTexture = Object.assign(new DepthTexture(x, y, half ? UnsignedShortType : UnsignedIntType), { minFilter: NearestFilter, magFilter: NearestFilter }); s.camera.updateProjectionMatrix();
}
