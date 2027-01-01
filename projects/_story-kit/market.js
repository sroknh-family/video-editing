// The big night market is alive: the wheel and the carousel turn, smoke goes up from the grills, sellers stand behind their stalls and people walk past.
// Everything is made from the time t, so every picture is always the same. The places come from marks in the map (crowd_*, smoke_*, ride_*).
import * as THREE from "three";
import { V } from "./engine.js";
import { LOOKS, POSE, blend, height, clamp, ease, makeFlat } from "./people2d.js";
import { DOING } from "./world.js";
const { sin, cos, PI, sqrt, floor, min, max, abs, atan2 } = Math, CENTER = V(275, 0, 30), R = n => { const q = sin(n * 127.1 + 9) * 43758.5; return q - floor(q); };
const NAMES = Object.keys(LOOKS).filter(n => /^c\d+$/.test(n)), LANES = [[256.6, 15.5, 43.6], [259.4, 15.5, 43.6], [258, 15.5, 52], [269.4, 16, 43.5], [271.8, 16, 43.5], [246.6, 16, 43.2], [291.6, 13, 54], [292.8, 13, 54]];      // x, from z, to z
const ROADS = [...Array(13)].map((_, i) => [-176 + i * 21, -158 + i * 21, 294.6 - (i % 3) * .5]);      // the country road: from x, to x, z
const WALKERS = 26;
export function makeMarket(world, map) {
  const list = k => [...map.marks.entries()].filter(([n]) => n.startsWith(k) && /^\w+?_\d+$/.test(n) && !/_\d+_\d+$/.test(n)).sort((a, b) => a[0].localeCompare(b[0])), wheel = map.marks.get("ride_wheel");
  if (!wheel) return { draw() {}, taken: [] };
  const cabins = list("ride_cabin_").map(q => q[1]), horses = list("ride_horse_").map(q => q[1]), hub = wheel.position.clone(), mid = horses.reduce((s, h) => s.add(h.position), V()).divideScalar(horses.length || 1), far = horses[0] ? horses[0].position.clone().sub(mid).setY(0).length() : 0;
  const at = o => ({ p: o.getWorldPosition(V()), q: V(0, 0, 1).applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion())) }), stand = [];
  for (const [kind, does] of [["sell", ["sell", "cook", "sell", "serve"]], ["eat", ["eat", "drink", "phone"]], ["look", ["phone", "photo", "drink", "wait", "carry"]]]) list(`crowd_${kind}_`).forEach(([, o], i) => { const { p, q } = at(o); stand.push({ kind, p, yaw: atan2(q.x, q.z), does: does[i % does.length], id: stand.length }); });
  const walkers = [...Array(WALKERS)].map((_, i) => { const L = LANES[i % LANES.length]; return { kind: "walk", id: 200 + i, x: L[0] + .5 * (R(i) - .5), a: L[1], b: L[2], v: .75 + .5 * R(i + 30), late: R(i + 60) * 90, go: i % 2 ? 1 : -1, p: V(), does: ["phone", "drink", "rest", "carry"][i % 4] }; }); ROADS.forEach(([a, b, z], i) => walkers.push({ kind: "walk", road: true, id: 260 + i, x: z, a, b, v: .8 + .5 * R(i + 90), late: R(i + 120) * 60, p: V(), does: ["carry", "phone", "rest", "drink"][i % 4] })); const all = [...stand, ...walkers], country = stand.filter(q => q.p.z > 200);
  const dot = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), q = x.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, "rgba(255,255,255,1)"); q.addColorStop(.4, "rgba(255,255,255,.42)"); q.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = q; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const fires = list("smoke_").map(([, o]) => o.getWorldPosition(V())), puffs = fires.flatMap((p, i) => [...Array(5)].map((_, k) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: "#e9dfda", transparent: true, depthWrite: false, opacity: 0 })); s.layers.set(1); s.visible = false; world.scene.add(s); return { s, p, n: i * 7 + k * 3.3, k }; }));
  const pool = new Map(), made = (q, name) => { const k = q.id + name; if (!pool.has(k)) pool.set(k, makeFlat(world, name, { res: 2, tall: height(LOOKS[name]) * .0117 })); return pool.get(k); }, shown = new Map();
  // near = the middle of the scene. o.keep = [{ p, r }]: nobody of the crowd stands here. o.avoid = looks that are already in the picture
  return { taken: stand, draw(t, near, o = {}) {
    const inMarket = near.distanceTo(CENTER) < 130, on = inMarket || country.some(q => q.p.distanceTo(near) < 60); if (!on) { for (const a of shown.values()) a.hide(); shown.clear(); puffs.forEach(q => { q.s.visible = false; }); return; }
    const w = t * .16; wheel.rotation.set(0, 0, w); cabins.forEach((c, k) => { const a = w + k * 2 * PI / cabins.length; c.position.set(hub.x + 5.9 * cos(a), hub.y + 5.9 * sin(a), hub.z); c.rotation.set(0, 0, .05 * sin(t * 1.3 + k)); });
    horses.forEach((h, k) => { const a = -t * .42 + k * 2 * PI / horses.length; h.position.set(mid.x + far * cos(a), mid.y + .2 * sin(t * 2.1 + k * 2.2), mid.z + far * sin(a)); h.rotation.set(0, -a + PI / 2 + PI, 0); });
    const open = !/rain/.test(o.time || "") && o.crowd !== false, day = o.time === "day";
    puffs.forEach(q => { q.s.visible = open && !day; if (!q.s.visible) return; const k = ((t + q.n + q.k * .8) % 4) / 4; q.s.position.copy(q.p).add(V(.35 * k * sin(t * .6 + q.n) + .3 * k, 1.9 * k, .1 * k)); q.s.scale.setScalar(.25 + 1.1 * k); q.s.material.opacity = .30 * sin(PI * Math.pow(k, .6)); });
    for (const q of walkers) { if (q.road) { const L = q.b - q.a, s = (t * q.v + q.late) % (2 * L), d = s < L ? s : 2 * L - s; q.p.set(q.a + d, .05, q.x); q.yaw = s < L ? PI / 2 : -PI / 2; q.step = s / .42 * PI; continue; } const L = q.b - q.a, s = (t * q.v + q.late) % (2 * L), d = s < L ? s : 2 * L - s, go = s < L ? 1 : -1; q.p.set(q.x + .18 * sin(t * .5 + q.id), stand[0]?.p.y ?? .12, q.a + d); q.yaw = go > 0 ? 0 : PI; q.step = s / .42 * PI; }
    const cam = world.camera, right = V(1, 0, 0).applyQuaternion(cam.quaternion), want = open ? all.filter(q => !(day && q.id % 3) && q.p.distanceTo(near) < (o.far || 34) && !(o.keep || []).some(k => k.p.clone().setY(0).distanceTo(q.p.clone().setY(0)) < k.r)).sort((a, b) => a.p.distanceToSquared(near) - b.p.distanceToSquared(near)).slice(0, o.most || 30) : [], now = new Set(want);
    for (const [q, a] of shown) if (!now.has(q)) { a.hide(); shown.delete(q); }
    const avoid = o.avoid || [];
    for (const q of want) {
      let k = (q.id * 7) % NAMES.length; for (let i = 0; i < NAMES.length && avoid.includes(NAMES[k]); i++) k = (k + 1) % NAMES.length; const a = made(q, NAMES[k]), fresh = shown.get(q) !== a; if (fresh) { shown.get(q)?.hide(); shown.set(q, a); }
      if (o.step && !fresh && (o.step + q.id) % 3) continue;      // on the walk page everyone is drawn again every third picture
      const walk = q.kind === "walk", A = DOING[q.does] || DOING.rest, u = .5 + .5 * sin(t * A.speed + q.id), yaw = walk ? q.yaw : q.yaw + .25 * sin(t * .35 + q.id), look = V(sin(yaw), 0, cos(yaw)), c = look.dot(right), sit = q.kind === "eat" ? 1 : 0;
      a.show({ t, id: 300 + q.id, x: q.p.x, y: q.p.y + (sit ? -.1 : 0), z: q.p.z, yaw, turn: clamp(c * (walk ? 1.25 : 1), -1, 1), dir: walk ? c : 0, back: look.dot(cam.position.clone().sub(q.p).setY(0).normalize()) < -.25, step: walk ? q.step : 0, move: walk ? 1 : 0, sit, face: ["happy", "calm", "grin", "soft"][q.id % 4], talk: A.talk ? max(0, .45 * sin(t * 11 + q.id)) * (sin(t * .5 + q.id * 2) > 0 ? 1 : 0) : 0, blink: (t + q.id) % 3.3 < .1, hands: A.hold ? { R: A.hold } : {}, pose: blend(POSE[A.pose[0]], POSE[A.pose[1]], ease(u)) });
    }
  } };
}
