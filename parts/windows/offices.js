// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Office and hotel panes in a mesh that also holds other things (parts/avenida/modern.js: its shops). The rooms and the mirror of glass.js, but habits of an office: dark rooms, blinds at all heights, now and then a net curtain.
// offices(material, metres to the houses opposite). Two attributes tell where: awin = metres from the pane's lower left corner and its size, 0 elsewhere; awid = 8 to 11 (the house) + its own share 0 to 1. The metal frames stay real.
// shortcut: changes two lines of the text of glass.js; goes into winRoom() there at its next version
import { paneShader } from './glass.js';

const put = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('offices: not once in the shader: ' + a); return s.replace(a, () => b); };
export function offices(material, across = 80) {
  const was = material.onBeforeCompile, key = material.customProgramCacheKey();
  material.onBeforeCompile = (s, r) => { was.call(material, s, r); s.uniforms.winAcross = { value: across };
    s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 awin; attribute float awid; varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;'), '#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.)).xyz; vWin = awin.xy; vSize = vec3(awin.zw, awid);');
    const f = paneShader(s.fragmentShader, { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', when: 'vSize.x > 0.' }, 'varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;');
    s.fragmentShader = put(put(f, 'if (house < 3.) kind =', 'if (house > 7.5) kind = k < .46 ? 0 : k < .92 ? 3 : 1; else if (house < 3.) kind ='), 'if (kind == 0 && k2 > .35)', 'if (kind == 0 && k2 > .35 && house < 7.5)'); };
  material.customProgramCacheKey = () => key + ' offices'; return material;
}
