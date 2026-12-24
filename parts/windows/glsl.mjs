// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/windows/glsl.mjs [glass file]      compiles the window shader as C++ and runs it over some thousand windows: no browser, no pictures, a few seconds. Finds wrong names and types, numbers that run away and rooms that never turn up
import assert from 'node:assert/strict'; import { execFileSync } from 'node:child_process'; import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const file = process.argv[2] ?? './glass.js', { paneShader } = await import(new URL(file, import.meta.url)), next = /next/.test(file), dir = mkdtempSync(join(tmpdir(), 'glsl-'));
const HEAD = `
#include <cmath>
#include <cstdio>
#include <algorithm>
typedef float vec2 __attribute__((ext_vector_type(2))); typedef float vec3 __attribute__((ext_vector_type(3))); typedef float vec4 __attribute__((ext_vector_type(4))); typedef unsigned int uint;
static vec2 mk2(float a) { vec2 r = {a, a}; return r; } static vec2 mk2(float a, float b) { vec2 r = {a, b}; return r; }
static vec3 mk3(float a) { vec3 r = {a, a, a}; return r; } static vec3 mk3(float a, float b, float c) { vec3 r = {a, b, c}; return r; } static vec3 mk3(vec2 a, float b) { vec3 r = {a.x, a.y, b}; return r; }
static vec4 mk4(float a) { vec4 r = {a, a, a, a}; return r; } static vec4 mk4(vec3 a, float b) { vec4 r = {a.x, a.y, a.z, b}; return r; } static vec4 mk4(float a, float b, float c, float d) { vec4 r = {a, b, c, d}; return r; }
#define vec2(...) mk2(__VA_ARGS__)
#define vec3(...) mk3(__VA_ARGS__)
#define vec4(...) mk4(__VA_ARGS__)
#define N_(T) (int)(sizeof(T) / 4 == 4 ? 4 : sizeof(T) / 4 == 2 ? 2 : 3)
#define EACH(V, N, F1) static V F1(V a) { V r; for (int i = 0; i < N; i++) r[i] = F1(a[i]); return r; }
#define ONE(NAME, EXPR) static float NAME(float a) { return EXPR; } EACH(vec2, 2, NAME) EACH(vec3, 3, NAME) EACH(vec4, 4, NAME)
namespace g {
ONE(floor, ::floorf(a)) ONE(fract, a - ::floorf(a)) ONE(abs, ::fabsf(a)) ONE(sin, ::sinf(a)) ONE(cos, ::cosf(a)) ONE(exp, ::expf(a)) ONE(sqrt, ::sqrtf(a))
static float pow(float a, float b) { return ::powf(a, b); } static float mod(float a, float b) { return a - b * floor(a / b); } static float step(float e, float x) { return x < e ? 0.f : 1.f; }
static float min(float a, float b) { return a < b ? a : b; } static float max(float a, float b) { return a > b ? a : b; } static float clamp(float x, float a, float b) { return min(max(x, a), b); }
#define TWO(V, N) static V min(V a, V b) { V r; for (int i = 0; i < N; i++) r[i] = min(a[i], b[i]); return r; } static V max(V a, V b) { V r; for (int i = 0; i < N; i++) r[i] = max(a[i], b[i]); return r; } static float dot(V a, V b) { float s = 0; for (int i = 0; i < N; i++) s += a[i] * b[i]; return s; } static float length(V a) { return ::sqrtf(dot(a, a)); } static V normalize(V a) { return a / length(a); } static float distance(V a, V b) { return length(a - b); } static V mix(V a, V b, float t) { return a * (1.f - t) + b * t; }
TWO(vec2, 2) TWO(vec3, 3) TWO(vec4, 4)
static float mix(float a, float b, float t) { return a * (1.f - t) + b * t; } static float smoothstep(float a, float b, float x) { float t = clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3.f - 2.f * t); }
static vec3 cross(vec3 a, vec3 b) { return vec3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); } static vec3 reflect(vec3 i, vec3 n) { return i - 2.f * dot(n, i) * n; }
struct mat4 {}; static vec4 operator*(vec4 a, mat4) { return a; }
static float PX; static vec2 fwidth(vec2) { return vec2(PX, PX); }
struct Light { vec3 direction, color; }; static Light directionalLights[1]; static mat4 viewMatrix; static vec3 cameraPosition, normal; static struct { vec4 rgba; vec3 rgb; float a; } diffuseColor; static vec3 totalEmissiveRadiance; static struct { vec3 directDiffuse, indirectDiffuse, indirectSpecular; } reflectedLight;
const float RECIPROCAL_PI = .3183f;
#define uniform static
#define varying static
#define flat
#define discard return
#define NUM_DIR_LIGHTS 1
#define STANDARD
`;
const TAIL = `
}
int main() { using namespace g; winAcross = 11.f; directionalLights[0].direction = normalize(vec3(.5f, .6f, .62f)); directionalLights[0].color = vec3(3.f, 2.8f, 2.4f); int bad = 0, n = 0;
  for (int mode = 0; mode < 4; mode++) { double sum = 0, top = 0; int dark = 0, bright = 0, wins = 0; for (int w = 0; w < 400; w++) { vec2 s = mode ? vec2(1.4f + .013f * w, 2.2f + .006f * w) : vec2(.8f + .003f * w, 1.f + .005f * w); float id = (w % 8) + ((w * 37) % 997 + .5f) / 1000.f + 64.f * (mode + BASE) + 8.f * (w % 5); double own = 0;
      for (int k = 0; k < 120; k++) { vec2 q = vec2(fract(k * .618f + .01f) * s.x, fract(k * .383f + .02f) * s.y); float far = 1.5f + 28.f * fract(k * .27f + w * .11f), side = (fract(k * .77f) - .5f) * 2.f * far; PX = .0011f * far;
        vSize = vec4(s.x, s.y, FLAT ? id : id - 8.f * (w % 5), id); vWin = q; vW = vec3(q.x, q.y + .8f, 0.f); normal = vec3(0.f, 0.f, 1.f); cameraPosition = vec3(q.x + side, 1.6f, far); diffuseColor.rgb = vec3(0.f); totalEmissiveRadiance = vec3(0.f); reflectedLight.directDiffuse = reflectedLight.indirectDiffuse = reflectedLight.indirectSpecular = vec3(.1f); shade();
        vec3 all = diffuseColor.rgb + totalEmissiveRadiance + reflectedLight.indirectSpecular; float l = dot(diffuseColor.rgb * .9f + totalEmissiveRadiance, vec3(.3f, .5f, .2f)); n++; for (int i = 0; i < 3; i++) if (!(all[i] >= 0.f && all[i] < 8.f)) bad++; if (BASE2 && !(diffuseColor.a > .1f && diffuseColor.a <= 1.f)) bad++; own += l; if (l > top) top = l; } own /= 120; sum += own; wins++; dark += own < .02; bright += own > .12; }
    std::printf("%d %d %.4f %.3f %d %d\\n", mode, wins, sum / wins, top, dark, bright); }
  std::printf("bad %d of %d\\n", bad, n); return 0; }`;
const DEF = 'varying vec3 vW; varying vec2 vWin; flat varying vec4 vSize;';
try { for (const [name, flat, defs, clear] of [['panes', false, ''], ['flat', true, ''], ['small panes', true, '#define GRID vec2(4., 7.)\n#define SASH 1.\n#define STONE .15\n'], ['Ajuda', true, '#define GRID vec2(4., .65)\n#define SASH 1.\n#define DEPTH .03\n#define RAIL 1\n'], ['clear', false, '', true]]) {
  let s = paneShader('#include <lights_physical_pars_fragment>\nvoid shade() {\n#include <normal_fragment_maps>\n#include <aomap_fragment>\n}', { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', pane: 'vSize.w', flat, clear }, DEF).replace(/#include <.*?>/g, '').replace(/precision .*;/g, '');
  { const bare = s.replace(/\/\/.*$/gm, '').replace(/^#.*$/gm, '').replace(/\bint \w+ = \d+/g, '').replace(/\b(kind|i) *(==|>=|<) *\d+/g, '').replace(/\bkind = [^;]*;/g, '').replace(/directionalLights\[0\]/g, ''), whole = [...bare.matchAll(/.{0,25}(?<![\w.]|\de-)\d+(?![\w.]|e-\d).{0,15}/g)].map(m => m[0]); assert.deepEqual(whole, [], 'a whole number among decimals: the browser refuses it, C++ does not'); }
  s = s.replace(/(?<![\w.])(\d+\.\d*|\.\d+)(e-?\d+)?(?![\w.])/g, (m, a, b) => (/\.$/.test(a) ? a + '0' : a) + (b ?? '') + 'f').replace(/(?<![\w.])(\d+e-\d+)(?!\w)/g, '$1f'); s = s.replace(/\bbool lamp/g, 'bool lamp');
  const src = join(dir, 'a.cpp'), bin = join(dir, 'a'); writeFileSync(src, HEAD + defs.replace(/(\d+)\./g, '$1.0f').replace(/ \.15/, ' .15f') + s + TAIL.replace('FLAT ?', flat ? 'true ?' : 'false ?').replace('BASE2', clear ? '1' : '0').replace('BASE', clear ? '4' : '0')); execFileSync('clang++', ['-std=c++17', '-O1', '-w', src, '-o', bin], { stdio: ['ignore', 'inherit', 'inherit'] });
  const out = execFileSync(bin, { encoding: 'utf8' }).trim().split('\n'); console.log(name); for (const [i, l] of out.slice(0, 4).entries()) { const [, n, mean, top, dark, bright] = l.split(' '); console.log(`  ${(clear ? ['white', 'green', '-', '-'] : ['home', 'shop', 'restaurant', 'hall'])[i]}: mean light ${mean}, brightest ${top}, of ${n} windows ${dark} dark, ${bright} bright`); } console.log('  ' + out[4]); assert(out[4].startsWith('bad 0 '), name + ': numbers below 0, above 8 or none at all'); } }
finally { rmSync(dir, { recursive: true }); }
