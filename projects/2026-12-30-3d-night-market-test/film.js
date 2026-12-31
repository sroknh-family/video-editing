// The shot: camera path, light glow and the frame clock. Every frame depends only on t.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { buildMarket } from "./market.js";
import { makePerson, dara, mae } from "./people.js";

const W = 1080, H = 1920, DURATION = 10;

// time, camera position, point it looks at
const PATH = [
  [0,    [8.5, 15.5, 37],   [0, 4.2, 4]],
  [1.5,  [4.2, 10.4, 27.5], [0, 3.6, 3]],
  [2.8,  [0.2, 3.0, 17.5],  [0, 3.0, -2]],
  [3.8,  [-1.5, 1.9, 8.8],  [-.3, 2.3, -6]],
  [5.1,  [-2.1, 1.7, 0.2],  [-.4, 2.0, -12]],
  [6.4,  [-2.4, 1.6, -6.4], [0, 1.6, -12]],
  [7.9,  [0.4, 1.4, -7.1],  [0, 1.55, -12]],
  [10,   [1.6, 1.3, -7.6],  [.02, 1.5, -12]],
];

// Smooth curve through the points above, with no stop at each one
function along(t, part) {
  const n = PATH.length;
  let i = 0;
  while (i < n - 2 && t > PATH[i + 1][0]) i++;
  const slope = (k, a) => {
    const p = PATH[Math.max(0, k - 1)], q = PATH[Math.min(n - 1, k + 1)];
    return (k === 0 || k === n - 1 ? .35 : 1) * (q[part][a] - p[part][a]) / (q[0] - p[0]);
  };
  const d = PATH[i + 1][0] - PATH[i][0], u = Math.min(1, Math.max(0, (t - PATH[i][0]) / d));
  return [0, 1, 2].map(a =>
    (2*u**3 - 3*u**2 + 1) * PATH[i][part][a] + (u**3 - 2*u**2 + u) * d * slope(i, a) +
    (3*u**2 - 2*u**3) * PATH[i + 1][part][a] + (u**3 - u**2) * d * slope(i + 1, a));
}

async function build() {
  await Promise.all([document.fonts.load('60px KKoulen', "ផ្សារ"), document.fonts.load('700 60px KBat', "ផ្សារ")]);
  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("scene"), antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, W / H, .1, 400);
  const market = buildMarket(scene);
  const people = [
    makePerson(scene, dara, { x: -.78, z: -12, height: 2.6 }),
    makePerson(scene, mae, { x: .8, z: -12.15, height: 2.6 }),
  ];

  const target = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  const composer = new EffectComposer(renderer, target);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(W, H), .34, .5, 1.0));
  composer.addPass(new OutputPass());

  return t => {
    t = Math.min(DURATION, Math.max(0, t));
    const pos = along(t, 1), look = along(t, 2);
    const e = .05, side = (along(Math.min(DURATION, t + e), 1)[0] - along(Math.max(0, t - e), 1)[0]) / (2 * e);
    camera.position.set(...pos);
    camera.lookAt(...look);
    camera.rotateZ(-.022 * side);          // lean into the turn, like a drone
    market.update(t, camera);
    people.forEach(p => p.update(t, camera));
    composer.render();
  };
}

let last = window.__hfThreeTime ?? 0;
const ready = build();
window.addEventListener("hf-seek", e => {
  const t = Number(e.detail?.time) || 0;
  last = t;
  const work = ready.then(draw => { if (last === t) draw(t); });
  e.detail?.waitUntil?.(work);
});
const draw = await ready;
draw(last);
window.__draw = draw;
window.__timelines = window.__timelines || {};
window.__timelines.main = gsap.timeline({ paused: true }).to({}, { duration: DURATION });
