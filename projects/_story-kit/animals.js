// The animals of the village. They are alive: they walk, eat, look round, sit, sleep, swim and fly, each at its own home.
// Homes are the marks "zoo_<animal>_<number>" in village.blend. Everything is made from the time t, so every picture is always the same.
import * as THREE from "three";
import { V } from "./engine.js";
const { sin, cos, abs, floor, PI, min, max, atan2, hypot } = Math, mix = (a, b, u) => a + (b - a) * u, clamp = (x, a = 0, b = 1) => min(b, max(a, x)), ease = u => u * u * (3 - 2 * u), rnd = n => { const q = sin(n * 127.1 + 311.7) * 43758.5453; return q - floor(q); };
// r = how far from home, v = speed in metres a second, leg = length of a leg, s = size, does = what it does when it stops
const grass = ["graze", "graze", "graze", "look", "lie"], yard = ["peck", "peck", "look", "peck"];
export const ANIMALS = {
  cow: { r: 5, v: .55, leg: .92, does: grass }, calf: { as: "cow", s: .58, r: 4, v: .7, leg: .53, does: grass }, buffalo: { r: 5, v: .45, leg: .86, does: grass }, pig: { r: 2.6, v: .5, leg: .3, does: ["graze", "look", "lie"] }, piglet: { as: "pig", s: .45, r: 2.2, v: .7, leg: .14, does: ["graze", "look"] }, goat: { r: 4, v: .6, leg: .52, does: ["graze", "look", "graze"] },
  dog: { r: 4.5, v: 1, leg: .36, does: ["sit", "look", "sit", "sniff", "lie"] }, dog2: { r: 4.5, v: .95, leg: .38, does: ["sit", "sniff", "lie", "look"] }, cat: { r: 2.5, v: .6, leg: .22, does: ["sit", "sit", "lie", "look"] }, cat2: { r: 2.5, v: .6, leg: .22, does: ["sit", "lie", "sit", "look"] },
  hen: { r: 2.4, v: .5, leg: .19, does: yard, bird: 1 }, rooster: { r: 3, v: .55, leg: .26, does: ["look", "peck", "crow"], bird: 1 }, chick: { r: 1.6, v: .5, leg: .065, does: yard, bird: 1 }, duck: { r: 2.2, v: .4, leg: .115, does: ["look", "peck"], bird: 1 }, duckling: { r: 1.8, v: .4, leg: .05, does: ["look", "peck"], bird: 1 },
  duckswim: { as: "duck", r: 3, v: .35, swim: .12, does: ["look"], bird: 1 }, ducklingswim: { as: "duckling", r: 2.6, v: .35, swim: .05, does: ["look"], bird: 1 }, egret: { r: 8, v: .45, leg: .44, does: ["look", "peck", "look"], bird: 1, fly: 2.4 }, pigeon: { r: 2.6, v: .4, leg: .07, does: yard, bird: 1, fly: 3.2 }, elephant: { r: 7, v: .6, leg: 1.25, does: ["look", "graze", "look"] },
};
export const ALIASES = { chicken: "hen", ducks: "duck" };
export function makeAnimals(world, map) {
  const rigs = new Map(), homes = [], W = V(), ray = new THREE.Raycaster();
  for (const [n, o] of map.marks) {
    let q = /^rig_([a-z0-9]+)_([a-z]+)_(\d)_([pn])$/.exec(n); if (q) { if (!rigs.has(q[1])) rigs.set(q[1], []); rigs.get(q[1]).push([q[2], o.getWorldPosition(V()), q[4] === "p" ? 1 : -1, +q[3]]); continue; }
    q = /^zoo_([a-z0-9]+)_(\d+)$/.exec(n); if (q && ANIMALS[q[1]]) homes.push({ kind: q[1], p: o.getWorldPosition(V()), id: homes.length + 1 });
  }
  function make(kind) {
    const A = ANIMALS[kind], nm = A.as || kind, rig = rigs.get(nm); if (!rig) return null; const o = rig.find(q => q[0] === "body")[1], root = new THREE.Group(), torso = new THREE.Group(), P = { legs: [], wings: [], ears: [] }; root.add(torso); root.scale.setScalar(A.s || 1);
    for (const [part, at, e, i] of rig) { const g = map.part(`beast_${nm}_${part}`), h = new THREE.Group(); g.visible = true; g.removeFromParent(); h.add(g); h.position.copy(at).sub(o); h.userData.y = h.position.clone(); if (e < 0) h.scale.x = -1; h.rotation.order = "ZYX"; torso.add(h); if (/^leg/.test(part)) P.legs.push([h, part === "legf" ? 1 : 0, i]); else if (part === "wing") P.wings.push([h, e]); else if (part === "ear") P.ears.push([h, e]); else P[part] = h; }
    world.scene.add(root); root.visible = false; return { root, torso, A, k: root.scale.x, ...P };
  }
  // how the body looks at time t. mv: 0 stands, 1 walks. step: how far it went. act: what it does, on: how much (0 to 1)
  function pose(b, { t, id = 0, mv = 0, step = 0, act = "look", on = 1, fly = 0 }) {
    const { A, torso, head, tail, legs, wings, ears, trunk } = b, bird = A.bird, leg = (A.leg || .2), ph = step / leg * 1.25, q = t + id * 3.7, L = { x: 0, y: 0 }; let sink = 0, pitch = 0, hp = 0, hy = .5 * sin(q * .43) * sin(q * .19 + 1), fr = [0, 0], hipZ = 0;
    const is = n => act === n ? on * (1 - mv) : 0, sit = bird ? 0 : is("sit"), lie = is("lie"), graze = is("graze") + is("sniff") * .7, peck = is("peck"), crow = is("crow");
    if (bird) { const n = floor(q / 1.3), f = q / 1.3 - n, dip = peck * (rnd(n + id) > .3 ? 1 : .25) * clamp(1 - abs(f - .5) * 2.6) ** .6 * (.86 + .14 * sin(f * 40)); pitch = dip * (A.leg > .4 ? 1.25 : 1.0) - crow * .35; hp = dip * .35 - crow * .5; hy *= 1 - dip; torso.position.z = mv * .012 * sin(ph * 2); head.position.copy(head.userData.y); head.position.z += mv * .022 * max(0, sin(ph * 2)); }
    else { hp = graze * (A.leg > .8 && !trunk ? 1.18 : trunk ? .12 : /goat/.test(A.as || "") ? 1 : .62) + graze * .05 * sin(q * 5) + .04 * sin(q * .9) + mv * .05 * sin(ph * 2); if (A.leg === .52) hp *= 1.5; hy *= 1 - graze * .7; }
    const back = legs.find(l => !l[1])?.[0].userData.y, hip = back ? back.y : leg;
    if (sit && back) { pitch = -.64 * sit; fr = [.64 * sit, (-1.42 + .64) * sit]; hp += .48 * sit; sink = (hip - hip * .36) * sit; }
    if (lie) { sink = hip * .74 * lie; fr = [-1.45 * lie, -1.5 * lie]; hp += .25 * lie; if (trunk) fr = [0, 0], sink = 0; }
    for (const [h, front, i] of legs) { const s = bird ? sin(ph * 1.2 + (i === 1 ? 0 : PI)) : sin(ph + ((front ? 1 : 0) ^ (i === 1 ? 1 : 0) ? 0 : PI)); h.rotation.x = mix(s * .52 * mv + (front ? fr[0] : fr[1]), 1.3, fly) - (bird ? pitch : 0); h.visible = !A.swim; }
    torso.rotation.x = pitch + fly * .25; torso.rotation.z = mv * (bird ? .07 : .02) * sin(ph * (bird ? 1.2 : 1)); torso.position.y = -sink + mv * leg * .035 * abs(sin(ph)) - (A.swim || 0) + (A.swim ? .012 * sin(q * 1.7) : 0);
    if (sit && back) torso.position.set(0, hip - sink - (back.y * cos(pitch) - back.z * sin(pitch)), back.z * .6 * sit - (back.y * sin(pitch) + back.z * cos(pitch)) * sit); else if (!bird) torso.position.z = 0; if (bird && !A.swim) { const H = legs[0][0].userData.y.y; torso.position.y += H * (1 - cos(torso.rotation.x)); torso.position.z -= H * sin(torso.rotation.x) * (1 - fly); }
    head.rotation.set(hp, hy * (1 - peck), 0); const breath = 1 + .012 * sin(q * 1.6) * (1 - mv); torso.scale.set(breath, 1, 1);
    if (tail) { const dog = /^(dog)/.test(A.n || ""), w = dog ? .5 * sin(q * 9) * (.4 + .6 * clamp(sin(q * .5) * 3)) : bird ? .05 * sin(q * 2) : .45 * sin(q * 1.7) * clamp(sin(q * .37) * 2 + .6); tail.rotation.set(sit ? .9 * sit : 0, dog ? w : 0, dog || bird ? 0 : w); }
    for (const [h, e] of ears) h.rotation.y = e * (.18 + .22 * sin(q * 1.3)) ; if (trunk) { trunk.rotation.set(.10 * sin(q * .8) - graze * (.5 + .5 * sin(q * .9)) * .9, 0, .16 * sin(q * .6)); trunk.position.copy(trunk.userData.y); }
    for (const [h, e] of wings) { const f = crow * .8 * (.5 + .5 * sin(q * 13)) * (act === "crow" ? 1 : 0), s = max(fly, f); h.rotation.set(0, -e * 1.35 * s, mix(-e * 1.12, e * (.15 + .75 * sin(t * (A.leg > .3 ? 9 : 19) + id)), s)); }
    b.root.userData.act = act;
  }
  for (const [n, a] of Object.entries(ANIMALS)) a.n = a.as || n;
  // ---------- where can it walk ----------
  const close = h => { const ok = o => { const s = o.geometry?.boundingSphere || (o.geometry?.computeBoundingSphere(), o.geometry?.boundingSphere); if (!s) return true; return W.copy(s.center).applyMatrix4(o.matrixWorld).distanceTo(h.p) < s.radius + h.A.r + 2; }; h.floor = map.ground.filter(ok); h.wall = [...map.solid, ...map.soft].filter(o => !h.floor.includes(o) && ok(o)); };
  const floorY = (h, x, z) => { ray.set(V(x, h.p.y + 2.2, z), V(0, -1, 0)); ray.near = 0; ray.far = 5; return ray.intersectObjects(h.floor, true)[0]?.point.y ?? null; };
  const clear = (h, a, b, up) => { const d = b.clone().sub(a), l = d.length(); if (l < .05) return true; d.normalize(); const s = V(-d.z, 0, d.x).multiplyScalar(min(.45, up)); for (const e of [-1, 1]) { ray.set(a.clone().addScaledVector(s, e).add(V(0, up, 0)), d); ray.near = 0; ray.far = l + up * 1.3; if (ray.intersectObjects(h.wall, true).length) return false; } return true; };
  function settle(h) {
    const A = h.small ? { ...h.A, r: min(1.6, h.A.r) } : h.A, up = A.swim ? .2 : max(.12, (A.leg || .3) * .8); close(h); const P0 = h.p.clone(); h.pts = []; for (let k = 0; k < 16 && h.pts.length < 5; k++) { const a = rnd(h.id * 7.7 + k) * 2 * PI, r = k ? A.r * (.35 + .65 * rnd(h.id * 3.1 + k * 1.7)) : 0, x = P0.x + cos(a) * r, z = P0.z + sin(a) * r, y = A.swim ? P0.y : floorY(h, x, z); if (y === null || abs(y - P0.y) > 1.6) continue; const q = V(x, y, z), from = h.pts.at(-1); if (h.pts.length && (abs(y - from.y) > .5 * hypot(x - from.x, z - from.z) || !clear(h, from, q, up))) continue; if (!h.pts.length && !clear(h, q.clone().add(V(-.3, 0, 0)), q.clone().add(V(.3, 0, 0)), up)) continue; h.pts.push(q); }
    while (h.pts.length > 1 && !clear(h, h.pts.at(-1), h.pts[0], up)) h.pts.pop(); h.floor = h.wall = null;
  }
  // at: what the camera looks at, from: where the camera is, keep: places where people stand (an animal that lives on top of one stays away)
  const yawOf = (h, k) => { const n = h.pts.length, a = h.pts[((k % n) + n) % n], b = h.pts[(k + 1) % n]; return n < 2 || a.distanceTo(b) < .1 ? rnd(h.id) * 6.28 : atan2(b.x - a.x, b.z - a.z); };
  let shown = []; const home = (kind, p, n = 0) => ({ kind, p, id: 300 + n * 7, small: true });
  function draw(t, at, from = at, keep = [], night = false, guests = []) { t = max(0, t) || 0;
    for (const h of shown) if (!guests.includes(h) && h.b) h.b.root.visible = false; shown = guests;
    for (const h of [...homes, ...guests]) {
      h.A = ANIMALS[h.kind]; const d = h.p.distanceTo(at), big = h.A.leg > .8 ? 95 : h.A.leg > .3 ? 60 : 36; if (d > big) { if (h.b) h.b.root.visible = false; continue; }
      if (!h.pts) settle(h); if (!h.pts.length) continue; if (!h.b) h.b = make(h.kind); if (!h.b) continue; const A = h.A, n = h.pts.length, room = (A.leg > .8 ? 1.5 : .7);
      if (keep.length && h.pts.some((p, i) => { const q = h.pts[(i + 1) % n], dx = q.x - p.x, dz = q.z - p.z, l = dx * dx + dz * dz || 1; return keep.some(c => { const u = clamp(((c.x - p.x) * dx + (c.z - p.z) * dz) / l); return hypot(p.x + dx * u - c.x, p.z + dz * u - c.z) < room; }); })) { h.b.root.visible = false; continue; }
      const T = 9 + 5 * rnd(h.id * 2.3), q = t / T + rnd(h.id * 5.1) * 7, k = floor(q), sec = (q - k) * T, a = h.pts[k % n], b = h.pts[(k + 1) % n], D = a.distanceTo(b), still = night && !/duckswim/.test(h.kind) && rnd(h.id) > .25, flies = A.fly && !night && D > 1 && rnd(k * 3.3 + h.id) > .45, go = n < 2 || still ? 0 : flies ? max(1.6, D / 3.2) : min(T * .65, D / A.v), u = go ? clamp(sec / go) : 0, e = flies ? ease(u) : clamp(u), mv = go && u < 1 ? clamp(min(sec / .3, (go - sec) / .3)) : 0;
      let y0 = yawOf(h, k - 1 + n), y1 = yawOf(h, k), dy = ((y1 - y0 + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; const yaw = still ? y0 : y0 + dy * (go ? ease(clamp(sec / .9)) : 0), does = still ? (A.bird ? "look" : "lie") : A.does[floor(rnd(k * 1.9 + h.id * .7) * A.does.length)], on = ease(clamp((sec - go) / .8)) * ease(clamp((T - sec) / .6));
      const R = h.b.root; R.visible = true; R.position.lerpVectors(a, b, still ? 0 : e); if (flies) R.position.y += A.fly * sin(PI * u); R.rotation.y = yaw; if (from.distanceTo(R.position) < (A.leg > .8 ? 3 : 1.5)) R.visible = false;
      pose(h.b, { t, id: h.id, mv: flies ? 0 : mv, step: e * D, act: does, on: still ? 1 : go && u < 1 ? 0 : on, fly: flies ? clamp(min(u, 1 - u) * 9) : 0 });
    }
  }
  return { draw, home, make, pose, has: k => !!ANIMALS[ALIASES[k] || k], homes };
}
