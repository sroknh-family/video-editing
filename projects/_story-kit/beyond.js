// The land behind the country road. The Blender map stops at x -240, so the camera saw an empty field there.
// This adds, before the map is built: the red road going on round a bend, palms, houses on legs, rice fields, trees and long hills on three sides.
// Everything is a copy of a thing that is already on the map, so light, leaves, shadows and "is something in the way?" work by themselves.
import * as THREE from "three";
import { rng } from "./engine.js";
const { sin, cos, PI, abs, max, hypot } = Math;
export const roadZ = x => x > -192 ? 300 : 300 + 30 * (1 - cos(Math.min(1, (-192 - x) / 230) * PI * .8));      // the middle of the road
export function addBeyond(root) {
  const R = rng(2027), U = (a, b) => a + (b - a) * R(), one = new Map(), mats = new Map(); let n = 9000;
  for (const o of root.children) { const k = /^decor_(.+)_\d+$/.exec(o.name)?.[1]; if (k && !one.has(k)) one.set(k, o); }
  root.traverse(o => { if (o.isMesh && !mats.has(o.material.name)) mats.set(o.material.name, o.material); }); if (!mats.has("dirt_red") || !one.has("palm_khmer")) return;
  for (const o of [...root.children]) if (/^decor_/.test(o.name) && o.position.x < -196 && o.position.x > -430 && abs(o.position.z - roadZ(o.position.x)) < 7.5) root.remove(o);      // nothing stands on the new road
  const put = (k, x, z, turn = U(0, 6.28), s = 1, y = 0) => { const a = one.get(k); if (!a) return; const o = a.clone(); o.name = `decor_${k}_${++n}`; o.position.set(x, y, z); o.rotation.set(0, turn, 0); o.scale.setScalar(s); root.add(o); };
  const mesh = (name, mat, pos, idx) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); g.setAttribute("uv", new THREE.Float32BufferAttribute(pos.flatMap((_, i) => i % 3 ? [] : [pos[i] * .1, pos[i + 2] * .1]), 2)); const o = new THREE.Mesh(g, mats.get(mat)); o.name = name; root.add(o); };
  const grid = (nu, nv, at) => { const p = [], q = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) p.push(...at(i / nu, j / nv)); for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; q.push(a, a + 1, b, b, a + 1, b + 1); } return [p, q]; };
  // ground and the road
  mesh("ground_beyond", "grass_gold", ...grid(14, 18, (u, v) => [-490 + 250 * u, -.01, 130 + 330 * v]));
  const strip = (name, mat, w, off, y, soft) => mesh(name, mat, ...grid(80, 1, (u, v) => { const x = -422 + 236 * u; return [x, y, roadZ(x) + off + (v - .5) * 2 * w + (soft ? soft * sin(x * .85 + v * 2) + U(-soft, soft) * .4 : 0)]; }));
  strip("country_dirt_2", "dirt_red", 5.2, 0, .03, .4); for (const o of [-2.5, -1, 1, 2.5]) strip("country_dirt_" + (4 + o), "dirt_red1", .42, o, .035, .06);
  // rice fields beside the road
  for (const [x, z, w, d, m] of [[-262, 270, 34, 26, "terrace_a"], [-300, 266, 36, 24, "terrace_b"], [-262, 340, 34, 28, "terrace_b"], [-305, 352, 38, 24, "terrace_a"], [-345, 282, 40, 26, "terrace_a"]]) if (mats.has(m)) mesh("ground_rice_" + ++n, m, ...grid(6, 4, (u, v) => [x + (u - .5) * w + .5 * sin(v * 9), .02, z + (v - .5) * d + .4 * sin(u * 11)]));
  // houses, trees, palms
  const used = [], free = (x, z, r) => abs(z - roadZ(x)) > r + 5.6 && used.every(q => hypot(q[0] - x, q[1] - z) > q[2] + r);
  for (const [k, x, e] of [["stilt_thatch", -222, 1], ["stilt_red", -246, -1], ["stilt_green", -282, 1], ["stilt_thatch", -318, -1], ["stilt_red", -350, 1]]) { const z = roadZ(x) + e * 16; used.push([x, z, 5.5]); put(k, x, z, e > 0 ? PI : 0); put("haystack", x + 8, z + e * 2, 0, U(.85, 1.1)); put("bamboo_clump", x - 7, z + e * 2); put("jars", x + 3.8, z - e * 2.8, 0); used.push([x + 8, z, 2], [x - 7, z, 2]); }
  for (let x = -198; x > -400; x -= 8.5) for (const e of [-1, 1]) { const a = x + U(-2, 2), z = roadZ(a) + e * U(7, 8.4); if (R() > .2 && free(a, z, .9)) { used.push([a, z, 1]); put("palm_khmer", a, z, undefined, U(.85, 1.25)); } }
  for (let i = 0; i < 520 && used.length < 190; i++) { const x = U(-425, -198), z = U(205, 410); if (!free(x, z, 3.4)) continue; const near = abs(z - roadZ(x)) < 30; used.push([x, z, near ? 4 : 4.6]); put(["palm_lite", "tree_shade", "tree_tall", "palm_lite", "tree_big", "bush_green", near ? "palm_coco" : "palm_lite"][Math.floor(R() * 7)], x, z, undefined, U(.85, 1.35)); }
  // long hills: behind the west end, along the south side and behind the east end
  const wave = (a, s) => .5 * sin(a * 3.1 + s) + .3 * sin(a * 7.3 + s * 2.3) + .2 * sin(a * 15.1 + s * 4.1), hills = (name, mat, A, B, wide, high, s) => mesh(name, mat, ...grid(170, 18, (u, v) => { const dx = B[0] - A[0], dz = B[1] - A[1], l = hypot(dx, dz), a = u * l / 90, c = v * 2 - 1, k = Math.pow(cos(c * PI / 2), 1.25) * Math.pow(sin(PI * Math.min(1, Math.max(0, u))), .35), h = high * (.60 + .40 * wave(a * .8, s)) * k * (1 + .07 * sin(a * 6.5 + c * 4) + .04 * sin(a * 11 - c * 7)), off = c * wide + 9 * sin(a * 2.3 + s); return [A[0] + dx * u - dz / l * off, max(-.5, h) - .4, A[1] + dz * u + dx / l * off]; }));
  hills("hills_west", "hill", [-455, 120], [-440, 560], 46, 26, 1); hills("hills_west_far", "hill_far", [-560, 60], [-540, 640], 80, 50, 4);
  hills("hills_south", "hill", [-470, 462], [640, 470], 46, 22, 2.2); hills("hills_south_far", "hill_far", [-560, 575], [760, 585], 80, 46, 5.5);
  hills("hills_east", "hill", [500, 130], [505, 500], 44, 24, 3.1); hills("hills_east_far", "hill_far", [600, 80], [610, 600], 80, 48, 6.7);
}
