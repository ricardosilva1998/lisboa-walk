// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Road wear in three.js: tyre-polished tracks and dirty gutters. Only for a viewer without ROUGH_WEAR in its shaders; harmless to call otherwise.
// Colour wear needs nothing (COLOR_0). Roughness wear is the vertex attribute _ROUGH, which three names `_rough`.
export function applyRoadWear(root, maxAnisotropy) {
  root.traverse(o => {
    if (!o.isMesh || !o.geometry.attributes._rough || o.material.defines?.ROUGH_WEAR !== undefined) return   // app/shaders.js now does this itself (ROUGH_WEAR): patching twice would declare _rough twice
    const m = o.material
    for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) { t.anisotropy = maxAnisotropy; t.needsUpdate = true }
    m.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float _rough;\nvarying float vRough;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRough = _rough;')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vRough;')
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor *= vRough;')
    }
    m.needsUpdate = true
  })
}
