// THE BUILDER. Turns "props" into real things. One entry is a part or a set; a set is a list of parts and other sets.
//   at: [right, back]   turn: degrees   size: 1.5   color: "pink"   up: metres   on: "table_round" (stands on it)
//   hang: 2.4 (hangs at this height on a cord)   row: [5, .6]   circle: [8, 1.5]   grid: [3, 2, 1]   to / after / sec: it moves
// Gravity is automatic: a thing placed above a table stands on the table, a boat floats, a hanging thing gets a cord.
import * as THREE from "three";
import { SETS } from "./sets.js";
export const COLORS = { red: "#e8453c", blue: "#3f86d8", green: "#4fa864", yellow: "#ffc83a", pink: "#ff8fb8", white: "#fbf7ee", orange: "#ff8f3c", purple: "#9a6fe0", brown: "#a8693c", cream: "#f3e3c3", black: "#3a3540", teal: "#35a5a0", gold: "#f0b93a", grey: "#a9a6b0", sky: "#8fd0f5", mint: "#9fe0c0", lilac: "#cdb4f2", rose: "#d9577f" };
const RAD = Math.PI / 180, turnXZ = (x, z, a) => [x * Math.cos(a) + z * Math.sin(a), -x * Math.sin(a) + z * Math.cos(a)];
const copies = q => { if (q.row) { const [n, gap] = q.row; return Array.from({ length: n }, (_, i) => [(i - (n - 1) / 2) * gap, 0, 0]); } if (q.circle) { const [n, r] = q.circle; return Array.from({ length: n }, (_, i) => { const a = i / n * 2 * Math.PI; return [r * Math.sin(a), r * Math.cos(a), a / RAD + 180]; }); } if (q.grid) { const [c, r, gap] = q.grid, out = []; for (let j = 0; j < r; j++) for (let i = 0; i < c; i++) out.push([(i - (c - 1) / 2) * gap, (j - (r - 1) / 2) * gap, 0]); return out; } return [[0, 0, 0]]; };
// makes one flat list of single parts, with their own place, turn and size
export function unfold(list, sets = {}, at = [0, 0], turn = 0, size = 1, from = {}, deep = 0) {
  if (deep > 6) throw new Error("A set is inside itself"); const out = [];
  for (const q of list || []) for (const [cx, cz, ct] of copies(q)) {
    const own = (q.turn || 0), [rx, rz] = turnXZ(cx, cz, own * RAD), a = q.at || [0, deep ? 0 : -1], [x, z] = turnXZ((a[0] + rx) * size, (a[1] + rz) * size, turn * RAD), base = { to: q.to ?? from.to, after: q.after ?? from.after, sec: q.sec ?? from.sec }, all = { at: [at[0] + x, at[1] + z], turn: turn + own + ct, size: size * (q.size || 1), color: q.color || from.color, up: ((q.up || 0) * size) + (from.up || 0), on: q.on, hang: q.hang ?? from.hang, light: q.light ?? from.light, lock: q.lock ?? from.lock, ...base, off: from.off ? [from.off[0] + x, from.off[1] + z] : deep ? [x, z] : [0, 0] };
    const name = q.set || q.part, S = sets[name] || SETS[name];
    if (S && !(q.part && !q.set && !sets[name] && !SETS[name])) out.push(...unfold(S.parts, sets, all.at, all.turn, all.size, { ...base, up: all.up, hang: all.hang, light: all.light, off: all.off, color: q.color && S.color !== false ? q.color : undefined }, deep + 1)); else out.push({ part: name, ...all });
  }
  return out;
}
const painted = new Map(), box = new THREE.Box3(), ray = new THREE.Raycaster(), DOWN = new THREE.Vector3(0, -1, 0);
function paint(g, color) {
  const c = COLORS[color] || color, mats = new Map(); g.traverse(o => { if (!o.isMesh) return; o.geometry.computeBoundingSphere(); const s = o.geometry.boundingSphere.radius ** 2, n = o.material.name; mats.set(n, (mats.get(n) || 0) + s * o.geometry.attributes.position.count ** .3); });
  const tint = [...mats].filter(([n]) => /^(tint|coat)_/.test(n)).sort((a, b) => b[1] - a[1]), glow = [...mats].filter(([n]) => /^lantern_/.test(n)), leaf = [...mats].filter(([n]) => /^petal_/.test(n)).sort((a, b) => b[1] - a[1]), pick = (tint[0] || glow[0] || leaf[0] || [...mats].sort((a, b) => b[1] - a[1])[0])[0];
  g.traverse(o => { if (!o.isMesh || o.material.name !== pick) return; const k = pick + "|" + c; if (!painted.has(k)) { const m = o.material.clone(); m.onBeforeCompile = o.material.onBeforeCompile; m.customProgramCacheKey = o.material.customProgramCacheKey; m.color.set(c); if (/^lantern_/.test(pick)) m.emissive.set(c); m.userData.like = o.material; painted.set(k, m); } o.material = painted.get(k); });
}
// called for every picture, so coloured lanterns get brighter at night like the others
export const glowPainted = () => { for (const m of painted.values()) if (m.userData.like.emissiveIntensity !== undefined) m.emissiveIntensity = m.userData.like.emissiveIntensity; };
const cordMat = new THREE.MeshStandardMaterial({ color: "#3a3030", roughness: .9 }), cordGeo = new THREE.CylinderGeometry(.011, .011, 1, 6); cordGeo.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(cordGeo.attributes.position.count).fill(3), 1));
export const LIGHTS = /^(lantern|lamp_|candles|torch|campfire|floorlamp|starlamp|walllantern|gardenlamp|lanternpost|bulb_string|neon)/, FLOATS = /^(boat|raft|kayak|buoy|lantern_lotus|festivalboat|roofboat|lotuspads)/;
export function build(entries, { map, scene, sets, spot, yaw, ground, water, ceiling, baseY }) {
  const flat = unfold(entries, sets), made = [];
  for (const q of flat) {
    const g = map.part(q.part), [x, z] = q.at, w = spot(x, z); if (q.color) paint(g, q.color); g.scale.setScalar(q.size); g.rotation.set(0, yaw + q.turn * RAD, 0); g.position.set(w.x, 0, w.z); g.updateMatrixWorld(true); box.setFromObject(g);
    const low = box.min.y, high = box.max.y, earth = ground(w.x, baseY, w.z), wet = water !== null && (earth === null || earth < water - .02) && FLOATS.test(q.part); let y = earth ?? baseY;
    if (wet) y = water - (/^(boat|kayak)/.test(q.part) ? .09 : .03) * q.size;
    else if (q.hang) { ray.set(new THREE.Vector3(w.x, y + q.hang, w.z), new THREE.Vector3(0, 1, 0)); ray.near = 0; ray.far = 6; const own = ray.intersectObjects(made.filter(o => !o.hung).map(o => o.g), true)[0], top = y + q.hang, roof = own ? own.point.y : ceiling(w.x, top, w.z), end = roof ?? top + 6; y = top - high; const c = new THREE.Mesh(cordGeo, cordMat), L = end - top + .02; c.scale.set(1 / q.size, L / q.size, 1 / q.size); c.position.y = (high + L / 2) / q.size; g.add(c); if (roof === null) { /* under the open sky a pole carries it */ c.scale.y = .25 / q.size; c.position.y = (high + .125) / q.size; const P = (x0, y0, lx, ly) => { const m = new THREE.Mesh(cordGeo, cordMat); m.scale.set(2.6 / q.size, Math.max(lx, ly) / q.size, 2.6 / q.size); m.position.set(x0 / q.size, y0 / q.size, 0); if (lx > ly) m.rotation.z = Math.PI / 2; g.add(m); }, s = Math.max(.3, (box.max.x - box.min.x) / 2 + .12), h = high + .25, f = -(top - (earth ?? baseY)) + high; P(s / 2, h, s, 0); P(s, (h + f) / 2, 0, h - f); } }
    else if (!q.up || q.on) {      // it falls until something holds it
      const from = q.on ? 9 : y + 1.35, under = made.filter(o => !o.hung && (!q.on || o.part === q.on) && !/^(rug|mat_|floor_)/.test(q.part)); if (q.on && !under.length) throw new Error(`"on": "${q.on}" is not in this scene before "${q.part}"`);
      ray.set(new THREE.Vector3(w.x, from, w.z), DOWN); ray.near = 0; ray.far = 20; const held = under.length && high - low < 3 ? ray.intersectObjects(under.map(o => o.g), true).find(h => h.point.y > y - .01) : null; if (held && (q.on || box.max.x - box.min.x < 1.25)) y = held.point.y; y -= Math.min(0, low) < -.02 ? low : 0;
    } else y += q.up;
    g.position.y = y; g.updateMatrixWorld(true); made.push({ g, x, z, y, part: q.part, hung: !!q.hang, float: wet, off: q.off, to: q.to, from: q.after || 0, sec: q.sec, light: q.light !== false && LIGHTS.test(q.part) ? new THREE.Vector3(w.x, Math.max(y + 1.1, y + (q.hang ? low + (high - low) / 2 : high * .8)), w.z) : null });
  }
  return made;
}
