// Water drops, splashes, mist and smoke. They follow real rules: what is thrown falls back with 9.8 m/s2, warm smoke goes up
// and drifts with the wind. Everything is made from the time t, so every picture is always the same.
import * as THREE from "three";
import { V, surface } from "./engine.js";
const { sin, cos, PI, sqrt, floor } = Math, G = 9.8, WIND = V(.55, 0, .15);
export function makeLife(world) {
  const g = new THREE.Group(), white = surface("plain", { color: "#f2fbff", rough: .35 }), ball = new THREE.SphereGeometry(1, 8, 6), soft = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), q = x.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, "rgba(255,255,255,1)"); q.addColorStop(.4, "rgba(255,255,255,.45)"); q.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = q; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const r = n => { const q = sin(n * 127.1 + 3) * 43758.5; return q - floor(q); }, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = V(0, 1, 0), many = n => { const m = new THREE.InstancedMesh(ball, white, n); m.frustumCulled = false; m.castShadow = false; g.add(m); return m; };
  const drops = many(150), splash = many(170), puffs = [...Array(34)].map((_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: i < 22 ? "#f4fbff" : "#d8d2cc", transparent: true, depthWrite: false, opacity: 0 })); s.layers.set(1); g.add(s); return s; }); world.scene.add(g);
  const TOP = 27.4, POOL = 4.18, TALL = sqrt(2 * (TOP - POOL) / G), FIRE = V(-95.2, 6.9, -168.9);
  return { draw(t, at) {
    g.visible = Math.hypot(at.x + 75, at.z + 165) < 120; if (!g.visible) return;
    for (let i = 0; i < 150; i++) { const late = r(i) * TALL, k = (t + late) % TALL, n = floor((t + late) / TALL), out = 2.5 + 1.2 * r(i * 3 + n), x = -55 + (r(i * 7 + n * 13) - .5) * 5.9 + (r(i + n * 5) - .5) * .5 * k, y = TOP - G * k * k / 2, z = -(188.9 - out * k), s = .025 + .04 * r(i + 40); M.compose(V(x, y, z), Q, V(s, s * (1 + .9 * k), s)); drops.setMatrixAt(i, M); } drops.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < 170; i++) { const up = 1.6 + 3.2 * r(i + 200), air = 2 * up / G, late = r(i + 9) * air, k = (t + late) % air, n = floor((t + late) / air), a = r(i * 5 + n * 3) * 2 * PI, v = .4 + 1.5 * r(i * 2 + n), s = .025 + .05 * r(i + 77); M.compose(V(-55 + (r(i * 11 + n * 7) - .5) * 6 + cos(a) * v * k, POOL + up * k - G * k * k / 2, -183.1 + .5 * (r(i + n) - .5) + sin(a) * v * k), Q, V(s, s, s)); splash.setMatrixAt(i, M); } splash.instanceMatrix.needsUpdate = true;
    puffs.forEach((s, i) => { const mist = i < 22, len = mist ? 5 : 4, late = r(i + 31) * len, k = ((t + late) % len) / len, sec = k * len, n = floor((t + late) / len); if (mist) { s.position.set(-55 + (r(i * 3 + n) - .5) * 7, POOL + .3 + .42 * sec, -182.6 + 1.2 * (r(i + n * 2) - .3)).addScaledVector(WIND, sec * .6); s.scale.setScalar(1.6 + 3 * k); s.material.opacity = .30 * sin(PI * k); } else { s.position.copy(FIRE).add(V(.12 * sin(sec * 3 + i), .2 + 1.05 * sec, 0)).addScaledVector(WIND, .12 * sec * sec); s.scale.setScalar(.35 + 1.5 * k); s.material.opacity = .34 * sin(PI * Math.pow(k, .6)); } });
  } };
}
