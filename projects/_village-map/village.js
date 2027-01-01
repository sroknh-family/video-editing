// The village map inside the video tool. Any story can use it:
//   const village = await loadVillage(scene, { time: "day" });      // day, sunset or night
//   const p = village.spot("spot_market_center");                   // where to put a character
//   village.get("house_mae_door").rotation.y = 1;                   // move any named thing
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

export const SIGNS = {
  sign_market: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_market_back: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_coffee: ["កាហ្វេ", "#5b3424", "#fff1d0"],
  sign_school: ["សាលាបឋមសិក្សា", "#24539c", "#ffffff"], sign_pagoda: ["វត្តភូមិ", "#8f1d30", "#ffd76a"],
};
const LIGHT = {
  day:    { sky: ["#2f8fdc", "#7cc4ef", "#d9f1fa"], fog: ["#cfeaf5", .0042], hemi: ["#dcefff", "#a99a6a", 1.75], sun: ["#fff0cf", 2.5, [52, 78, 46]], cloud: "#ffffff", lamps: 0, window: .1, tint: [.98, .96, .93] },
  sunset: { sky: ["#4a5db8", "#f2937a", "#ffd592"], fog: ["#f3b48e", .0052], hemi: ["#e9b6c8", "#8a6a6a", 1.35], sun: ["#ffb066", 2.7, [-80, 30, 26]], cloud: "#ffd2b0", lamps: .5, window: .45, tint: [.97, .88, .82] },
  night:  { sky: ["#0d1040", "#232a78", "#5a4a9c"], fog: ["#2b2a66", .0062], hemi: ["#7f8cff", "#4a3c5c", 1.0], sun: ["#aebcff", 1.0, [-40, 70, 30]], cloud: "#3c3f8c", lamps: 1, window: .75, tint: [.88, .84, .88], stars: true },
};
const NO_INK = /^(grass|dirt|yard|bank|water|paddy_water|pave|hill|hill_far|lamp|window|straw|rice.*)$/;
let seed = 3; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };

// dark drawn line round things: a slightly bigger copy, seen from the inside
const ink = new THREE.MeshBasicMaterial({ color: "#2a1c26", side: THREE.BackSide });
ink.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
  float far = length((modelViewMatrix * vec4(position, 1.)).xyz); transformed += normal * clamp(.006 + far * .0011, .012, .06);`); };
const inkCache = new Map();
function inkShape(geo) {
  if (!inkCache.has(geo)) { const g = new THREE.BufferGeometry(); g.setAttribute("position", geo.attributes.position); g.setIndex(geo.index); const m = mergeVertices(g, .002); m.computeVertexNormals(); inkCache.set(geo, m); }
  return inkCache.get(geo);
}

function sky(scene, L) {
  const c = document.createElement("canvas"); c.width = 4096; c.height = 2048; const g = c.getContext("2d");
  const k = g.createLinearGradient(0, 0, 0, 1080); L.sky.forEach((s, i) => k.addColorStop([0, .62, 1][i], s)); g.fillStyle = k; g.fillRect(0, 0, 4096, 2048);
  if (L.stars) for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(255,248,225,${rnd(.3, 1)})`; g.beginPath(); g.arc(rnd(0, 4096), rnd(60, 900), rnd(.6, 2), 0, 7); g.fill(); }
  for (let i = 0; i < 17; i++) {                      // puffy clouds with a flat bottom
    const x = 120 + i * 236 + rnd(-60, 60), y = rnd(640, 930), w = rnd(60, 125); g.save(); g.beginPath(); g.rect(x - 400, 0, 800, y); g.clip();
    for (const [dy, a] of [[0, .55], [5, .95]]) { g.globalAlpha = a; g.fillStyle = dy ? L.cloud : L.sky[1]; for (let q = -3; q <= 3; q++) { g.beginPath(); g.arc(x + q * w * .42, y + dy - w * .1, w * (.52 - .1 * Math.abs(q)) + 6 * (q & 1) - dy, 0, 7); g.fill(); } }
    g.restore(); g.globalAlpha = 1;
  }
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.SphereGeometry(420, 48, 32), new THREE.MeshBasicMaterial({ map, side: THREE.BackSide, fog: false, depthWrite: false })); m.renderOrder = -10; scene.add(m); return m;
}

// The map file keeps points as small whole numbers (see shrink() in build_village.py). This makes them metres again.
export function unpackMap(root) { const done = new Set(); root.traverse(o => { const g = o.geometry, q = g?.userData.q; if (!q || done.has(g)) return; done.add(g); const a = g.attributes.position, d = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) for (let k = 0; k < 3; k++) d[i * 3 + k] = a.array[i * 3 + k] * q[k] + q[k + 3]; g.setAttribute("position", new THREE.BufferAttribute(d, 3)); g.computeBoundingBox(); g.computeBoundingSphere(); }); return root; }
export async function loadVillage(scene, { time = "day", signs = {}, url = "assets/village.glb" } = {}) {
  await Promise.all([document.fonts.load("60px KKoulen", "ផ្សារ"), document.fonts.load("700 60px KBat", "ផ្សារ")]);
  const L = LIGHT[time], root = unpackMap((await new GLTFLoader().loadAsync(url)).scene); scene.add(root);
  scene.fog = new THREE.FogExp2(...L.fog); const dome = sky(scene, L);
  scene.add(new THREE.HemisphereLight(...L.hemi)); const sun = new THREE.DirectionalLight(L.sun[0], L.sun[1]); sun.position.set(...L.sun[2]); sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -96, right: 96, top: 96, bottom: -96, near: 1, far: 260 }); sun.shadow.mapSize.set(8192, 8192); sun.shadow.bias = -.0005; sun.shadow.normalBias = .05; scene.add(sun, sun.target);

  const mats = new Map(), water = [], meshes = []; root.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const o of meshes) {
    const old = o.material, name = old.name;
    if (!mats.has(old)) {
      const m = new THREE.MeshLambertMaterial({ name, color: old.color, map: old.map, side: old.side }); if (m.map) { m.color.set("#fff"); m.map.anisotropy = 16; }
      if (name === "window") { m.emissive.set("#ffc76b"); m.emissiveIntensity = L.window; }
      if (name === "lamp") { m.emissive.set("#ffd28a"); m.emissiveIntensity = .25 + 1.7 * L.lamps; }
      if (/water/.test(name)) { m.emissive.set(name === "water" ? "#2b88b5" : "#5fa8a0"); m.emissiveIntensity = time === "night" ? .05 : .22; if (m.map) water.push(m.map); }
      if (/^(rice|leaf|palm)/.test(name)) { m.emissive.copy(old.color); m.emissiveIntensity = time === "night" ? .03 : .16; }
      mats.set(old, m);
    }
    o.material = mats.get(old); o.castShadow = !/^(grass|dirt|yard|bank|water|paddy_water|pave|hill.*)$/.test(name); o.receiveShadow = true;
    if (old.side !== THREE.DoubleSide && !NO_INK.test(name) && !/power_lines/.test(o.name + o.parent.name)) { const k = new THREE.Mesh(inkShape(o.geometry), ink); k.name = "ink"; o.add(k); }
  }
  for (const [n, d] of Object.entries({ ...SIGNS, ...signs })) {       // Khmer words on the signs
    const board = root.getObjectByName(n); if (!board) { console.warn("No sign called " + n); continue; }
    const [text, bg, fg] = d, p = new THREE.Box3().setFromBufferAttribute(board.geometry.attributes.position).getSize(new THREE.Vector3()), W = 1200, H = Math.round(W * p.y / Math.max(p.x, p.z));
    const c = document.createElement("canvas"); c.width = W; c.height = H; const g = c.getContext("2d"); g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = fg; g.lineWidth = 9; g.strokeRect(14, 14, W - 28, H - 28);
    let s = H * .56; g.textAlign = "center"; g.fillStyle = fg; do { g.font = `${s}px KKoulen`; s -= 3; } while (g.measureText(text).width > W * .84);
    const q = g.measureText(text); g.fillText(text, W / 2, H / 2 + (q.actualBoundingBoxAscent - q.actualBoundingBoxDescent) / 2);
    const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.flipY = false; map.anisotropy = 16;
    board.material = new THREE.MeshLambertMaterial({ map, emissive: "#fff", emissiveMap: map, emissiveIntensity: time === "day" ? .15 : .4 }); board.children.filter(k => k.name === "ink").forEach(k => board.remove(k));
  }
  root.updateMatrixWorld(true);
  const get = n => { const o = root.getObjectByName(n); if (!o) throw new Error("The village has nothing called " + n); return o; };
  const lamps = [], pool = []; root.traverse(o => { if (/^lamp_\d+$/.test(o.name)) lamps.push(o.getWorldPosition(new THREE.Vector3())); });
  if (L.lamps) for (let i = 0; i < 12; i++) { const l = new THREE.PointLight("#ffb765", 0, 15, 1.5); scene.add(l); pool.push(l); }
  const trees = root.children.filter(o => /^(palm|tree|banana|big_tree)/.test(o.name)).map((o, i) => ({ o, i, x: o.rotation.x, z: o.rotation.z })), flag = root.getObjectByName("flag");
  return {
    root, get, tint: L.tint, spot: n => get(n).getWorldPosition(new THREE.Vector3()),
    update(t, camera) {
      dome.position.copy(camera.position).setY(0); water.forEach(m => m.offset.set(t * .012, t * .02));
      trees.forEach(({ o, i, x, z }) => { o.rotation.x = x + .012 * Math.sin(t * 1.3 + i * 1.7); o.rotation.z = z + .014 * Math.sin(t * 1.1 + i); }); if (flag) flag.rotation.y = .18 * Math.sin(t * 2.2);
      if (pool.length) {                              // only the closest lamps shine, fading in and out softly
        const near = lamps.map(p => [p.distanceTo(camera.position), p]).sort((a, b) => a[0] - b[0]), end = near[Math.min(12, near.length - 1)][0];
        pool.forEach((l, i) => { const [d, p] = near[i]; l.position.copy(p); l.intensity = 13 * L.lamps * Math.min(1, Math.max(0, (end - d) / (end * .3))); });
      }
    },
  };
}

// Camera path. keys: [seconds, [x, y, z], [look x, y, z]]
export function flyPath(keys) {
  const n = keys.length, at = (t, part) => {
    let i = 0; while (i < n - 2 && t > keys[i + 1][0]) i++;
    const slope = (k, a) => { const p = keys[Math.max(0, k - 1)], q = keys[Math.min(n - 1, k + 1)]; return (k === 0 || k === n - 1 ? .35 : 1) * (q[part][a] - p[part][a]) / (q[0] - p[0]); };
    const d = keys[i + 1][0] - keys[i][0], u = Math.min(1, Math.max(0, (t - keys[i][0]) / d));
    return [0, 1, 2].map(a => (2*u**3 - 3*u**2 + 1) * keys[i][part][a] + (u**3 - 2*u**2 + u) * d * slope(i, a) + (3*u**2 - 2*u**3) * keys[i + 1][part][a] + (u**3 - u**2) * d * slope(i + 1, a));
  };
  return (t, camera) => {
    camera.position.set(...at(t, 1)); camera.lookAt(...at(t, 2));
    const e = .08, a = at(t - e, 1), b = at(t + e, 1), right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
    camera.rotateZ(-Math.max(-.09, Math.min(.09, .006 * ((b[0] - a[0]) * right.x + (b[2] - a[2]) * right.z) / (2 * e))));
  };
}

// Canvas, camera and glow, ready for one picture per video frame
export function studio(canvas, { width = 1080, height = 1920, fov = 58, glow = .3 } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer: true }); renderer.setPixelRatio(1); renderer.setSize(width, height, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, width / height, .25, 700);
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType, samples: 4 }));
  composer.addPass(new RenderPass(scene, camera)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(width, height), glow, .5, 1.02)); composer.addPass(new OutputPass());
  return { scene, camera, render: () => composer.render() };
}
// Connects a draw(t) function to the video tool
export async function play(duration, build) {
  let last = window.__hfThreeTime ?? 0; const ready = build();
  addEventListener("hf-seek", e => { const t = last = Number(e.detail?.time) || 0; e.detail?.waitUntil?.(ready.then(d => { if (last === t) d(Math.min(duration, t)); })); });
  (await ready)(last); window.__timelines = window.__timelines || {}; window.__timelines.main = gsap.timeline({ paused: true }).to({}, { duration });
}
