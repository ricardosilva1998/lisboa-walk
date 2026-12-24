// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A moving car in the detailed walk, which blends each picture with the ones before (TAA_FS in app/shaders.js) and takes everything as standing still.
// follow() is the change that shader needs: pixels of the car (alpha about 2) look for their past where the car was, and ground the car has just uncovered starts anew.
// The page must also keep drawing while the car moves in front of a still camera. The page sets, before drawing TAA_FS: carMoves = the car's matrix changed since the last picture; `same` = false and `moving` = true while it does;
// toPrevCar = lastVP * carBefore * inverse(carNow) * inverse(VP), with drive.matrix as carNow.
export const follow = (src) => {
  const put = (a, b) => {
    if (src.split(a).length !== 2) throw new Error('TAA_FS has changed: ' + a);
    src = src.replace(a, b);
  };
  put('uniform mat4 toPrev;', 'uniform mat4 toPrev, toPrevCar; uniform bool carMoves;');
  put('float before = textureLod(hist, uv_, 0.).a', 'float before = abs(textureLod(hist, uv_, 0.).a)');
  put('float mixIn = wet', 'bool car = wet > 1.05 && wet < 3.5; if (car) wet = 0.;\n  float mixIn = wet');
  put('vec4 q = toPrev *', 'vec4 q = (car && carMoves ? toPrevCar : toPrev) *');
  put(
    'gl_FragColor = vec4(unsquash(mix(clamp(squash(sharp(u))',
    `if (carMoves && !car) { vec2 v = px * vec2(1., -1.); if (min(min(textureLod(hist, u + px, 0.).a, textureLod(hist, u - px, 0.).a), min(textureLod(hist, u + v, 0.).a, textureLod(hist, u - v, 0.).a)) < 0.) { gl_FragColor = vec4(c, 1.); return; } }
  if (car) { gl_FragColor = vec4(unsquash(mix(clamp(squash(sharp(u)), lo, hi), squash(c), alpha)), -alpha); return; }      // below 0: the car was here
  gl_FragColor = vec4(unsquash(mix(clamp(squash(sharp(u))`,
  );
  return src;
};

// Test: the car passes a still camera on Rossio's west road, then is followed; first as the page is, then with follow(). Each time the picture is held for the screenshot. Run:
// python3 tools/slot.py --web timeout 90 node drive/look.mjs --page / --query "parts=road,calcada,buildings" --ready "!!window.rossio?.ready" --do "return (await import('/drive/smear.js')).default()"
export default async function () {
  const [{ addDrive }, THREE] = await Promise.all([import('./drive.js'), import('three')]),
    w = window.rossio,
    L = await (await fetch('/layout.json')).json(),
    X = -28,
    near = w.camera.near,
    drive = await addDrive({ scene: w.scene, camera: w.camera, renderer: w.renderer, toSun: L.sun.to_sun_xyz, ground: () => ({ z: 0, sx: 0, sy: 0, kind: 'asphalt', rail: 0 }), solid: () => [], sight: () => 1, inSun: () => 1, walker: { at: () => null, stand() {} } }),
    lens = Object.getPrototypeOf(w.camera).updateProjectionMatrix,
    render = w.renderer.render,
    [VP, last, now, before, k] = Array.from({ length: 5 }, () => new THREE.Matrix4());
  let still = true,
    held = false,
    fixed = false,
    time = 0;
  w.camera.updateProjectionMatrix = function () {
    const t = document.timeline.currentTime;
    if (!held && t !== time) {
      // the page calls this three times in each picture, the first time before everything else
      time = t;
      last.copy(VP);
      before.copy(drive.matrix);
      drive.each(t);
      now.copy(drive.matrix);
    }
    if (still) {
      this.position.set(X + 9, 1.6, 45);
      this.lookAt(X, 0.7, 45);
      Object.assign(this, { near, fov: 42 + (time % 7) * 1e-5 }); // the page stops drawing when nothing about the camera changes
    }
    lens.call(this);
    if (!this.view?.enabled) {
      this.updateMatrixWorld();
      VP.multiplyMatrices(this.projectionMatrix, this.matrixWorldInverse);
    }
  };
  w.renderer.render = function (scene, camera) {
    if (held) return;
    const m = scene.material;
    if (fixed && m?.uniforms?.toPrev) {
      const u = m.uniforms;
      if (!u.toPrevCar) {
        Object.assign(u, { toPrevCar: { value: k }, carMoves: { value: false } });
        m.fragmentShader = follow(m.fragmentShader);
        m.needsUpdate = true;
      }
      u.carMoves.value = !now.equals(before);
      if (u.carMoves.value) Object.assign(u.same, { value: false }) && Object.assign(u.moving, { value: true });
      k.copy(last).multiply(before).multiply(new THREE.Matrix4().copy(now).invert()).multiply(new THREE.Matrix4().copy(VP).invert());
    }
    return render.call(this, scene, camera);
  };
  const frame = () => new Promise(requestAnimationFrame),
    hold = async (name) => {
      held = true;
      await wait(0.2);
      await shot(name);
      held = false;
      time = document.timeline.currentTime;
      drive.each(time); // the wait does not count
    },
    pass = async (name) => {
      still = true;
      drive.place(X, -75, Math.PI / 2);
      drive.enter();
      await wait(0.5);
      press('KeyW', true);
      for (let i = 0; i < 600 && drive.car.p[1] < -45; i++) await frame();
      await hold(`smear-${name}-still`);
      still = false;
      for (let i = 0; i < 25; i++) await frame();
      await hold(`smear-${name}-chase`);
      drive.view = 'seat';
      for (let i = 0; i < 25; i++) await frame();
      await hold(`smear-${name}-seat`);
      drive.view = 'chase';
      press('KeyW', false);
      return `${name}: ${(drive.car.view.speed * 3.6).toFixed(0)} km/h, y ${drive.car.p[1].toFixed(1)}`;
    },
    out = [await pass('marked')];
  fixed = true;
  return [...out, await pass('follow')].join('\n');
}
