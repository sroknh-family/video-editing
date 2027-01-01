// The cast, style "3d": rounded cartoon people with real volume. Same looks, faces and poses as people2d.js.
// makeRound() has the same show(state) as the flat people, so a story can use either style.
// Inside a person: 1 unit = about 1 cm, feet at y = 0, front is +z.
import * as THREE from "three";
import { LOOKS, POSE, PROPS, PAT, INK, face, dress, height, clamp, mix } from "./people2d.js";
import { V, surface } from "./engine.js";
const { sin, cos, PI, abs, min, max, hypot, atan2, floor } = Math;

const mats = new Map();
export const M = (color, kind = "plain", o = {}) => { const k = color + kind + JSON.stringify(o); if (!mats.has(k)) mats.set(k, surface(kind, { color, rim: .42, ...o })); return mats.get(k); };
const skinM = c => M(c, "skin", { rough: .62 }), hairM = c => M(c, "hair", { rough: .36, rim: .55 }), clothM = c => M(c, "cloth", { sss: .25, rough: .88 });
let PID = 90000;
const tag = (g, id) => { g.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(id), 1)); return g; };
const mesh = (g, m, id = ++PID) => { const o = new THREE.Mesh(tag(g.index ? g.clone() : g, id), m); o.castShadow = o.receiveShadow = true; return o; };
const sph = (r, a = 22, b = 16) => new THREE.SphereGeometry(r, a, b), cyl = (a, b, h, n = 20) => new THREE.CylinderGeometry(a, b, h, n);
const at = (o, x, y, z, s, r) => { o.position.set(x, y, z); if (s) o.scale.set(...(typeof s === "number" ? [s, s, s] : s)); if (r) o.rotation.set(...r); return o; };
const picture = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.lineCap = g.lineJoin = "round"; draw(g); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.ctx = g; return t; };

// Turned body: outline = [[radius, y]...] top to bottom. The front and back have their own half of the picture.
function turned(outline, depth = .76, n = 18) {
  const P = [], UV = [], I = [], y0 = outline[0][1], y1 = outline[outline.length - 1][1], R = max(...outline.map(o => o[0])) * 1.02;
  for (const s of [1, -1]) { const base = P.length / 3; for (const [r, y] of outline) for (let i = 0; i <= n; i++) { const a = -PI / 2 + PI * i / n, x = r * sin(a), z = s * r * depth * cos(a); P.push(x, y, z); UV.push((s > 0 ? .25 : .75) + x / R * .249, (y - y1) / (y0 - y1)); }
    for (let j = 0; j < outline.length - 1; j++) for (let i = 0; i < n; i++) { const a = base + j * (n + 1) + i, b = a + n + 1; s > 0 ? I.push(a, b, a + 1, b, b + 1, a + 1) : I.push(a, a + 1, b, b, a + 1, b + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(UV, 2)); g.setIndex(I); g.computeVertexNormals();
  // join the two halves smoothly at the sides
  const N = g.attributes.normal, half = outline.length * (n + 1); for (let j = 0; j < outline.length; j++) for (const i of [0, n]) { const a = j * (n + 1) + i, b = half + a, x = N.getX(a) + N.getX(b), y = N.getY(a) + N.getY(b), l = hypot(x, y) || 1; N.setXYZ(a, x / l, y / l, 0); N.setXYZ(b, x / l, y / l, 0); }
  g.userData.R = R; return g;
}
const smooth = (pts, n = 14) => new THREE.SplineCurve(pts.map(p => new THREE.Vector2(...p))).getPoints(n).map(p => [max(.01, p.x), p.y]);
// Hair: a ball that is bigger than the head above the hair line and hidden inside the head below it
function cap(a, b, d, line, { grow = 1.10, wave = 0, seg = 64 } = {}) {
  const g = new THREE.SphereGeometry(1, seg, 44), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), az = atan2(x, z), e = THREE.MathUtils.smoothstep(y, line(az) - .035, line(az) + .035), k = mix(.90, grow + wave * sin(az * 9) * (1 - abs(y)), e); p.setXYZ(i, x * a * k, y * b * k, z * d * k); }
  g.computeVertexNormals(); return g;
}
const lerpLine = (front, side, back) => az => { const q = abs(az) / PI; return q < .30 ? front : q < .46 ? mix(front, side, (q - .30) / .16) : q < .62 ? side : mix(side, back, (q - .62) / .38); };

const HAIR3 = {
  quiff(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.42, -.05, -.55)), k)); const id = ++PID; for (const [x, y, z, s] of [[-7, 1.00, .50, [13, 9, 12]], [5, 1.10, .58, [15, 11, 13]], [16, 1.03, .46, [11, 9, 11]], [-16, .88, .42, [10, 8, 11]]]) G.add(at(mesh(sph(1), k, id), x, B * y, D * z, s, [0, 0, -.25])); },
  bowl(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.30, -.16, -.55), { grow: 1.13 }), k)); },
  spiky(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.40, -.02, -.5)), k)); const id = ++PID; for (let i = 0; i < 11; i++) { const a = i * 2.4, r = .18 + .07 * i, x = sin(a) * r, z = cos(a) * r + .05; G.add(at(mesh(new THREE.ConeGeometry(7.5, 19, 8), k, id), x * A, B * (1.16 - r * r * .55), z * D, null, [z * .9, 0, -x * .9])); } },
  messy(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.33, -.12, -.55), { grow: 1.12, wave: .05 }), k)); const id = ++PID; for (let i = 0; i < 12; i++) { const a = i * 2.4, r = .2 + .065 * i; G.add(at(mesh(sph(1), k, id), sin(a) * r * A, B * (1.1 - r * r * .5), cos(a) * r * D, [9, 6, 9], [cos(a) * .6, a, 0])); } },
  side(G, A, B, D, k) { G.add(mesh(cap(A, B, D, az => lerpLine(.40, -.02, -.5)(az) + (abs(az) < 1 ? .16 * sin(az * 1.5 + .2) : 0), { grow: 1.12 }), k)); G.add(at(mesh(sph(1), k), -3, B * 1.02, D * .45, [19, 7, 13], [0, 0, .16])); },
  steav(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.38, -.05, -.55), { grow: 1.06 }), hairM("#241c30"))); const id = ++PID; for (const [x, y, z, s] of [[-8, .96, .52, [14, 9, 13]], [6, 1.06, .62, [17, 10, 14]], [18, .90, .54, [13, 8, 12]]]) G.add(at(mesh(sph(1), k, id), x, B * y, D * z, s, [0, 0, -.22])); },
  bald(G, A, B, D, k) { const g = new THREE.TorusGeometry(1, .17, 10, 40, PI * 1.25); G.add(at(mesh(g, k), 0, B * .02, 0, [A * .97, D * .97, 34], [PI / 2, 0, -PI * 1.125])); },
  long(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.32, -.50, -.9), { grow: 1.12 }), k)); const s = smooth([[A * 1.02, B * .35], [A * 1.14, -B * .3], [A * 1.14, -B * 1.1], [A * .95, -B * 1.75], [A * .30, -B * 1.95]]), g = turned(s, .62), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getZ(i) > -2) p.setZ(i, -2 - p.getZ(i) * .05); g.computeVertexNormals(); G.add(at(mesh(g, k), 0, 0, -D * .30)); },
  linaHair(G, A, B, D, k) { HAIR3.long(G, A, B, D, k); const id = ++PID; for (let i = 0; i < 5; i++) G.add(at(mesh(sph(3.4), M("#ff8ab8"), id), A * .72 + 4.4 * cos(i * 1.257), B * .84 + 4.4 * sin(i * 1.257), D * .66, [1, 1, .6])); G.add(at(mesh(sph(2.8), M("#ffe066")), A * .72, B * .84, D * .72)); },
  bun(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.44, .05, -.6), { grow: 1.07 }), k)); G.add(at(mesh(sph(12.5), k), 0, B * 1.34, -D * .22, [1, .86, 1])); },
  perm(G, A, B, D, k) { G.add(mesh(cap(A, B, D, lerpLine(.42, -.2, -.6), { grow: 1.06 }), k)); const id = ++PID; for (let i = 0; i < 46; i++) { const y = 1 - i / 46 * 1.5, a = i * 2.4, r = Math.sqrt(max(0, 1 - y * y)), x = r * sin(a), z = r * cos(a); if (z > .25 && y < .52) continue; G.add(at(mesh(sph(1, 12, 9), k, id), x * A * 1.06, y * B * 1.10, z * D * 1.06, 8.4)); } },
  tails(G, A, B, D, k) { HAIR3.bowl(G, A, B, D, k); for (const q of [-1, 1]) { G.add(at(mesh(sph(1), k), q * (A + 13), -2, -4, [9, 17, 9], [0, 0, q * .38])); G.add(at(mesh(sph(4.4), M("#ff5a8a")), q * (A + 4), 9, -3)); } },
  crown(G, A, B, D, k) { HAIR3.bun(G, A, B, D, k); const g = M("#f4bd3c", "metal", { metal: .6, rough: .25 }), id = ++PID; G.add(at(mesh(cyl(1, 1, 8, 32), g, id), 0, B * .62, 0, [A * .93, 1, D * .93])); [[0, 30], [-.5, 19], [.5, 19], [-1, 13], [1, 13]].forEach(([a, h]) => G.add(at(mesh(new THREE.ConeGeometry(6.5, h, 10), g, id), sin(a) * A * .78, B * .66 + h / 2 + 3, cos(a) * D * .78))); for (let i = -2; i < 3; i++) G.add(at(mesh(sph(2), M("#e2374a")), sin(i * .35) * A * .97, B * .62, cos(i * .35) * D * .97)); },
};
const checks = (bg, fg) => picture(256, 256, c => { c.fillStyle = bg; c.fillRect(0, 0, 256, 256); c.fillStyle = fg; c.globalAlpha = .72; for (let i = 0; i < 8; i++) { c.fillRect(0, i * 32, 256, 13); c.fillRect(i * 32, 0, 13, 256); } });
let kramaM; const krama = () => kramaM ||= surface("cloth", { map: (() => { const t = checks("#f8f2ea", "#d8343c"); t.wrapS = t.wrapT = 1000; t.repeat.set(3, 1); return t; })(), rim: .35 });
const HATS3 = {
  phones(G, A, B, D) { const b = M("#2f7fe0", "plain", { rough: .3 }); G.add(at(mesh(new THREE.TorusGeometry(1, .07, 10, 40, PI), b), 0, 2, 0, [A * 1.16, B * 1.30, 26])); for (const q of [-1, 1]) { G.add(at(mesh(cyl(10, 10, 9), b), q * (A + 3), 0, 0, null, [0, 0, PI / 2])); G.add(at(mesh(cyl(7, 7, 4), M("#9cc8ff")), q * (A + 8.5), 0, 0, null, [0, 0, PI / 2])); } },
  bucket(G, A, B, D) { G.add(at(mesh(turned(smooth([[.1, B * 1.42], [A * .72, B * 1.38], [A * .96, B * .95], [A * 1.05, B * .50]]), .95), M("#ffd23f", "cloth")), 0, 0, 0)); G.add(at(mesh(turned([[A * 1.03, B * .56], [A * 1.42, B * .34], [A * 1.40, B * .28], [A * 1.0, B * .46]], .96), M("#f2b01f", "cloth", { two: true })), 0, 0, 0)); },
  krama(G, A, B, D) { G.add(mesh(cap(A, B, D, () => .34, { grow: 1.19 }), krama())); G.add(at(mesh(new THREE.TorusGeometry(1, .12, 10, 36), krama()), 0, B * .42, 0, [A * 1.03, D * 1.03, 42], [PI / 2, 0, 0])); G.add(at(mesh(sph(6), krama()), A * 1.02, B * .40, 4)); G.add(at(mesh(sph(1), krama()), A * 1.12, B * .02, 2, [5, 12, 3], [0, 0, .3])); },
  cap(G, A, B, D) { G.add(mesh(cap(A, B, D, () => .36, { grow: 1.15 }), M("#2d62c9", "cloth"))); G.add(at(mesh(sph(1), M("#1c4597", "cloth")), 0, B * .46, D * 1.0, [A * .72, 2.6, 18], [.16, 0, 0])); },
  party(G, A, B) { const t = picture(128, 128, c => { c.fillStyle = "#ff5f8f"; c.fillRect(0, 0, 128, 128); c.fillStyle = "#ffe15a"; for (let i = 0; i < 4; i++) c.fillRect(0, i * 32, 128, 13); }); G.add(at(mesh(new THREE.ConeGeometry(14, 38, 24), surface("plain", { map: t })), 4, B + 20, 0, null, [0, 0, -.1])); G.add(at(mesh(sph(5), M("#fff2a8")), 6, B + 40, 0)); },
  straw(G, A, B, D) { const k = M("#efcd82", "roof", { two: true }); G.add(mesh(turned(smooth([[.1, B * 1.72], [A * .66, B * 1.64], [A * .82, B * .78]]), .96), k)); G.add(mesh(turned([[A * .8, B * .84], [A * 1.62, B * .62], [A * 1.62, B * .57], [A * .8, B * .76]], .96), k)); G.add(at(mesh(cyl(1, 1, 6, 30), M("#c03a34", "cloth")), 0, B * .94, 0, [A * .84, 1, D * .84])); },
  nonla(G, A, B) { G.add(at(mesh(new THREE.ConeGeometry(A * 1.72, B * 1.25, 36, 1), M("#eed293", "roof", { two: true })), 0, B * 1.08, 0)); },
  helmet(G, A, B, D) { G.add(mesh(cap(A, B, D, lerpLine(.38, -.25, -.45), { grow: 1.22 }), M("#e8443f", "plain", { rough: .22 }))); G.add(at(mesh(sph(1), M("#8fd0f0", "metal", { rough: .1 })), 0, B * .50, D * .98, [A * .80, 7, 8])); },
  guardcap(G, A, B, D) { const k = M("#24406f", "cloth"); G.add(at(mesh(turned(smooth([[.1, B * 1.42], [A * 1.10, B * 1.36], [A * 1.14, B * 1.1], [A * 1.0, B * .74], [A * 1.03, B * .46]]), .95), k), 0, 0, 0)); G.add(at(mesh(sph(1), M("#141a2c", "plain", { rough: .2 })), 0, B * .46, D * .98, [A * .74, 2.2, 13], [.3, 0, 0])); G.add(at(mesh(sph(4), M("#ffd34d", "metal")), 0, B * .98, D * 1.05)); },
  nursecap(G, A, B, D) { G.add(at(mesh(turned([[17, 15], [15, 2]], .7), M("#ffffff", "cloth", { two: true })), 0, B * .92, D * .2)); const g = M("#1fa090"); G.add(at(mesh(new THREE.BoxGeometry(3.4, 9, 2), g), 0, B * .92 + 9, D * .2 + 11.5)); G.add(at(mesh(new THREE.BoxGeometry(9, 3.4, 2), g), 0, B * .92 + 9, D * .2 + 11.5)); },
  chef(G, A, B) { const w = M("#ffffff", "cloth"), id = ++PID; G.add(at(mesh(cyl(19, 18, 16, 28), w, id), 0, B * 1.05, 0)); for (let i = 0; i < 7; i++) G.add(at(mesh(sph(12), w, id), i ? 12 * cos(i * 1.047) : 0, B * 1.05 + (i ? 14 : 18), i ? 12 * sin(i * 1.047) : 0)); },
  bandana(G, A, B, D) { G.add(at(mesh(new THREE.TorusGeometry(1, .11, 10, 36), M("#d82b3f", "cloth")), 0, B * .58, 0, [A * 1.04, D * 1.04, 46], [PI / 2, 0, 0])); G.add(at(mesh(sph(4.5), M("#ffe066", "metal")), 0, B * .58, D * 1.06)); },
};
// Things to hold. The hand is at 0,0,0.
const P3 = {
  phone(G) { G.add(at(mesh(new THREE.BoxGeometry(10, 19, 1.8), M("#232033", "plain", { rough: .2 })), 0, 7, 3)); G.add(at(mesh(new THREE.BoxGeometry(8.6, 16.5, .6), M("#8fd4ff", "plain", { emissive: "#5db8ff", glow: .7 })), 0, 7, 2)); },
  mic(G) { G.add(at(mesh(cyl(2.4, 1.8, 20), M("#3b3650")), 0, 2, 2)); G.add(at(mesh(sph(5.6), M("#c9c6da", "metal")), 0, 15, 2)); },
  drinkCan(G) { G.add(at(mesh(cyl(5.4, 5.4, 19), M("#1ca68a", "metal")), 0, 5, 3)); G.add(at(mesh(cyl(5.5, 5.5, 5), M("#ffd64a")), 0, 5, 3)); },
  icedCup(G) { G.add(at(mesh(cyl(6.6, 5, 18), M("#b9733c", "plain", { rough: .2 })), 0, 5, 4)); G.add(at(mesh(cyl(7, 6.7, 2.6), M("#fff6eb")), 0, 15, 4)); G.add(at(mesh(cyl(.9, .9, 15), M("#24a87c")), 2, 21, 4, null, [0, 0, -.2])); },
  twoTeas(G) { for (const x of [-7, 7]) { const H = new THREE.Group(); P3.icedCup(H); H.position.set(x, 0, 0); G.add(H); } },
  teacup(G) { G.add(at(mesh(cyl(8, 5, 9), M("#fffaf0", "plain", { rough: .25 })), 0, 3, 5)); G.add(at(mesh(cyl(7, 7, .6), M("#b5651f")), 0, 7.4, 5)); G.add(at(mesh(cyl(11, 9, 1.6), M("#d8dfea")), 0, -2, 5)); },
  bowl(G) { G.add(at(mesh(turned(smooth([[13, 8], [11, 1], [6, -4], [.1, -5]]), 1), M("#fffaf0", "plain", { rough: .25, two: true })), 0, 2, 7)); G.add(at(mesh(cyl(12, 12, .8), M("#e8a04a")), 0, 8, 7)); for (const q of [0, 3]) G.add(at(mesh(cyl(.7, .7, 24), M("#8a4a20")), 8 + q, 17, 7, null, [0, 0, -.6])); },
  ladle(G) { G.add(at(mesh(cyl(1.5, 1.5, 36), M("#c8cede", "metal")), 0, 14, 2)); G.add(at(mesh(sph(9), M("#dfe3ef", "metal")), 0, 34, 2, [1, .7, 1])); },
  book(G) { G.add(at(mesh(new THREE.BoxGeometry(19, 24, 5), M("#2f6fd6")), 0, 4, 5)); G.add(at(mesh(new THREE.BoxGeometry(18, 22.5, 4), M("#fffaf0")), 1.2, 4, 5)); G.add(at(mesh(new THREE.BoxGeometry(12, 5, .6), M("#fff")), 0, 8, 7.8)); },
  flower(G) { G.add(at(mesh(cyl(.9, .9, 24), M("#2f8f4a")), 0, 4, 3)); const id = ++PID; for (let i = 0; i < 6; i++) G.add(at(mesh(sph(4.4), M("#ff8fb8"), id), 6 * cos(i * 1.05), 18 + 6 * sin(i * 1.05), 3, [1, 1, .6])); G.add(at(mesh(sph(4), M("#ffd34d")), 0, 18, 5)); },
  money(G) { [0, 1, 2].forEach(i => G.add(at(mesh(new THREE.BoxGeometry(24, 11, .7), M(["#7cc793", "#9ad8ac", "#b7e6c3"][i])), i * 3 - 3, 6 + i * 2.4, 4 + i, null, [-.2, 0, -.25 + i * .18]))); },
  bag(G) { G.add(at(mesh(new THREE.BoxGeometry(27, 28, 11), M("#f2a0b8")), 0, -21, 0)); G.add(at(mesh(new THREE.TorusGeometry(7, 1, 8, 20, PI), M("#8a4a60")), 0, -7, 0)); },
  suitcase(G) { G.add(at(mesh(new THREE.BoxGeometry(40, 29, 14), M("#c9783a", "wood")), 0, -21, 0)); for (const x of [-11, 11]) G.add(at(mesh(new THREE.BoxGeometry(4, 29.6, 14.6), M("#8f4c20")), x, -21, 0)); G.add(at(mesh(new THREE.TorusGeometry(5, 1.4, 8, 18, PI), M("#5a3016")), 0, -6, 0)); },
  box(G) { G.add(at(mesh(new THREE.BoxGeometry(34, 26, 26), M("#d9a566")), 0, 6, 12)); G.add(at(mesh(new THREE.BoxGeometry(7, 26.5, 26.5), M("#f0d9a8")), 0, 6, 12)); },
  laptopOpen(G) { G.add(at(mesh(new THREE.BoxGeometry(34, 2, 23), M("#cfd4e2", "metal")), 0, 0, 13)); G.add(at(mesh(new THREE.BoxGeometry(34, 23, 1.6), M("#282c42")), 0, 12, 25, null, [.2, 0, 0])); },
  angpao(G) { G.add(at(mesh(new THREE.BoxGeometry(14, 21, 1.4), M("#e0222e")), 0, 7, 3)); G.add(at(mesh(sph(3.6), M("#ffd54a", "metal")), 0, 9, 4, [1, 1, .4])); },
  tissues(G) { G.add(at(mesh(new THREE.BoxGeometry(25, 13, 15), M("#ff7fa8")), 0, 2, 7)); G.add(at(mesh(new THREE.ConeGeometry(7, 14, 9), M("#fff", "cloth")), 0, 14, 7, null, [PI, 0, 0])); },
  stool(G, c = "#2f8be0") { const k = M(c, "plain", { rough: .35 }); G.add(at(mesh(new THREE.BoxGeometry(31, 4, 31), k), 0, 0, 0)); for (const x of [-12, 12]) for (const z of [-12, 12]) G.add(at(mesh(cyl(2, 2.4, 26), k), x, -14, z)); },
  stoolRed(G) { P3.stool(G, "#e2476f"); },
  corn(G) { G.add(at(mesh(sph(1), M("#ffcf33")), 0, 12, 3, [6, 14, 6])); G.add(at(mesh(cyl(1, 1, 16), M("#c99554")), 0, -2, 3)); },
  skewer(G) { G.add(at(mesh(cyl(.8, .8, 32), M("#d4a464")), 0, 10, 3)); [14, 20, 26].forEach(y => G.add(at(mesh(sph(5), M("#b0481e")), 0, y - 4, 3, [1, .7, 1]))); },
  coco(G) { G.add(at(mesh(sph(11), M("#7db845")), 0, 6, 8)); G.add(at(mesh(cyl(6, 6, 2), M("#fff6dc")), 0, 16, 8)); G.add(at(mesh(cyl(.9, .9, 16), M("#ff4a5c")), 2, 22, 8, null, [0, 0, -.25])); },
  broom(G) { G.add(at(mesh(cyl(1.4, 1.4, 70), M("#c99554", "wood")), 0, 2, 3)); G.add(at(mesh(new THREE.ConeGeometry(12, 26, 14), M("#e6bd6a", "roof")), 0, -40, 3)); },
  clipboard(G) { G.add(at(mesh(new THREE.BoxGeometry(21, 28, 1.6), M("#a8683a", "wood")), 0, 6, 5)); G.add(at(mesh(new THREE.BoxGeometry(17, 22, .8), M("#fff")), 0, 5, 6)); },
  keys(G) { const k = M("#ffd34d", "metal"); G.add(at(mesh(new THREE.TorusGeometry(5, 1, 8, 20), k), 0, -5, 2)); for (const q of [-.3, .3]) G.add(at(mesh(new THREE.BoxGeometry(2.4, 13, 1.4), k), q * 14, -15, 2, null, [0, 0, q])); },
  tray(G) { G.add(at(mesh(cyl(20, 20, 1.6, 30), M("#c6ccd8", "metal")), 0, 2, 12)); const H = new THREE.Group(); P3.icedCup(H); H.position.set(-7, 2, 8); G.add(H); const K = new THREE.Group(); P3.drinkCan(K); K.position.set(8, 6, 8); G.add(K); },
  umbrella(G) { G.add(at(mesh(cyl(1.2, 1.2, 130), M("#c98d4a", "wood")), 0, 52, 2)); const g = new THREE.SphereGeometry(80, 32, 8, 0, 2 * PI, 0, .95); G.add(at(mesh(g, M("#d0303a", "cloth", { two: true, sss: .9 })), 0, 47, 2, [1, .88, 1])); G.add(at(mesh(new THREE.TorusGeometry(64.5, 1.3, 6, 48), M("#ffcf4a", "metal")), 0, 89, 2, null, [PI / 2, 0, 0])); G.add(at(mesh(sph(3.4), M("#ffcf4a", "metal")), 0, 119, 2)); },
  wok(G) { G.add(at(mesh(cyl(1.8, 1.6, 16), M("#b56a30", "wood")), 0, 2, 6, null, [PI / 2, 0, 0])); G.add(at(mesh(turned(smooth([[19, 6], [17, 0], [10, -5], [.1, -6]]), 1), M("#2a2736", "metal", { two: true })), 0, 4, 24)); for (const [x, y, z] of [[-5, 5, 22], [3, 6, 25], [7, 5, 21], [-2, 6, 27]]) G.add(at(mesh(new THREE.BoxGeometry(5, 4, 5), M("#8f3219")), x, y, z)); G.add(at(mesh(new THREE.ConeGeometry(7, 14, 7), M("#ff7020", "plain", { emissive: "#ff7020", glow: .8 })), 0, 13, 24)); },
  wokEmpty(G) { G.add(at(mesh(cyl(1.8, 1.6, 16), M("#b56a30", "wood")), 0, 2, 6, null, [PI / 2, 0, 0])); G.add(at(mesh(turned(smooth([[19, 6], [17, 0], [10, -5], [.1, -6]]), 1), M("#2a2736", "metal", { two: true })), 0, 4, 24)); },
  spatula(G) { G.add(at(mesh(cyl(1.2, 1.2, 28), M("#d4dce8", "metal")), 0, 12, 2)); G.add(at(mesh(new THREE.BoxGeometry(12, 12, 1.2), M("#e4eaf4", "metal")), 0, 28, 2)); },
};
P3.livephone = P3.phoneCam = P3.phone;
export function makeProp(name) { const G = new THREE.Group(); if (P3[name]) P3[name](G); return G; }

const UP = V(0, 1, 0), tmp = V();
function link(m, a, b, r0 = 1) { tmp.copy(b).sub(a); const l = tmp.length() || .01; m.position.copy(a).addScaledVector(tmp, .5); m.quaternion.setFromUnitVectors(UP, tmp.divideScalar(l)); m.scale.set(r0, l, r0); }

export function makeRound(world, look, { tall, res = 1 } = {}) {
  const L = LOOKS[look], k = .01 * (tall ? tall / (height(L) * .01) : 1), root = new THREE.Group(), body = new THREE.Group(), trunk = new THREE.Group(), head = new THREE.Group(); root.add(body); body.add(trunk); trunk.add(head); root.visible = false; world.scene.add(root);
  const w = L.w, hip = L.leg, sh = L.leg + L.n - 8, H = sh - hip, A = L.a * .98, B = L.b * 1.13, D = L.a * .93, skin = skinM(L.tan), top = L.coat || L.vest && L.top || L.top;
  // body with its clothes painted on
  const s2 = smooth([[.1, H + 5], [w * .34, H + 4], [w * .74, H - 2], [w * 1.0, H * .62], [w * 1.10, H * .28], [w * .98, -2], [w * .80, -8]], 20), tg = turned(s2, .78), R = tg.userData.R, px = 512 / (2 * R), yT = H + 5, yB = -8, py = 512 / (yT - yB);
  const cloth = picture(1024, 512, c => {
    c.fillStyle = L.top; c.fillRect(0, 0, 1024, 512);
    for (const back of [0, 1]) { c.save(); c.beginPath(); c.rect(back * 512, 0, 512, 512); c.clip(); c.translate(256 + back * 512, 0); c.scale(px, py); c.translate(0, yT + hip);        // y now runs like the flat drawing: up is negative
      if (L.pat && L.pat !== "none") { c.save(); c.translate(0, -hip + 48); PAT[L.pat[0]](c, L.pat[1]); c.restore(); }
      const S = -sh, P = -hip, oval = (x, y, a, b, f, l) => { c.beginPath(); c.ellipse(x, y, a, b, 0, 0, 7); c.fillStyle = f; c.fill(); if (l) { c.lineWidth = l; c.strokeStyle = INK; c.stroke(); } }, poly = (pts, f, l = 1.8) => { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fillStyle = f; c.fill(); if (l) { c.lineWidth = l; c.strokeStyle = INK; c.stroke(); } };
      if (!back) {
        if (L.polo) { poly([[-9, S - 3], [0, S + 12], [9, S - 3], [15, S + 3], [5, S + 17], [0, S + 12], [-5, S + 17], [-15, S + 3]], "#fff3e0"); c.fillStyle = INK; c.fillRect(-.7, S + 15, 1.4, 11); }
        if (L.collar) { poly([[-10, S - 3], [0, S + 9], [10, S - 3], [14, S + 7], [0, S + 17], [-14, S + 7]], "#fff"); c.fillStyle = "#a89a80"; c.fillRect(-.6, S + 16, 1.2, H - 18); }
        dress(c, L, w, S, P); if (L.apron) poly([[-w * .62, S + 17], [w * .62, S + 17], [w * .98, P + 12], [-w * .98, P + 12]], L.apron, 2);
        if (L.pearls) for (let i = -4; i < 5; i++) oval(i * 3.3, S + 5 + 6 * (1 - i * i / 16), 1.9, 1.9, "#fff", .8);
        if (L.bow) poly([[0, S + 8], [-13, S + 1], [-13, S + 16], [0, S + 8], [13, S + 1], [13, S + 16]], L.bow);
        if (L.badge) { c.fillStyle = "#0c2a86"; c.fillRect(4, S + 20, 15, 19); c.fillStyle = "#f2702a"; c.fillRect(5.5, S + 21.5, 12, 5); oval(11.5, S + 32, 3.6, 3.6, "#fff"); }
      } else if (L.coat || L.vest) { c.fillStyle = L.coat || L.vest; c.fillRect(-90, -200, 180, 220); }
      if (L.sash || L.sashG) poly(back ? [[w * 1.2, S - 3], [w * .5, S - 8], [-w * 1.2, P - 12], [-w * 1.1, P + 2]] : [[-w * 1.2, S + 2], [-w * .5, S - 8], [w * 1.2, P - 12], [w * 1.1, P + 2]], L.sash || "#d8283f");
      if (L.bag) { c.lineWidth = 3.4; c.strokeStyle = "#3a2540"; c.beginPath(); c.moveTo((back ? w : -w) * .8, S - 4); c.lineTo((back ? -w : w) * 1.05, P - 4); c.stroke(); }
      c.restore(); }
  });
  trunk.add(at(mesh(tg, surface("cloth", { map: cloth, sss: .2, rim: .36 })), 0, 0, 0));
  if (L.bag) trunk.add(at(mesh(new THREE.BoxGeometry(17, 15, 8), M(L.bag, "plain")), w * .98, 1, w * .38, null, [0, .5, 0]));
  if (L.scarf) { const t = checks("#f4f6ff", L.scarf), q = surface("cloth", { map: t }); t.wrapS = t.wrapT = 1000; t.repeat.set(3, 1); trunk.add(at(mesh(new THREE.TorusGeometry(1, .30, 12, 30), q), 0, H + 1, 0, [17, 14, 15], [PI / 2 + .12, 0, 0])); trunk.add(at(mesh(new THREE.BoxGeometry(11, 27, 3), q), -10, H - 17, w * .74, null, [-.10, 0, -.06])); }
  // trousers, shorts or skirt
  const pm = L.lowP ? surface("cloth", { map: picture(512, 512, c => { c.fillStyle = L.lowC; c.fillRect(0, 0, 512, 512); c.scale(5, 5); c.translate(51, 110); PAT[L.lowP[0]](c, L.lowP[1]); }), rim: .36, sss: .15 }) : clothM(L.lowC), hips = mesh(turned(smooth([[w * .84, 7], [w * 1.0, 1], [w * .98, -8], [w * .55, -14], [.1, -15]], 12), .80), pm); trunk.add(hips);
  const len = { skirt: 20, sampot: L.leg * .66, gown: L.leg - 5 }[L.low], skirt = len && mesh(turned(smooth([[w * .88, 8], [w * 1.02, 0], [w * (L.low === "skirt" ? 1.30 : L.low === "gown" ? 1.45 : .96), -len], [w * (L.low === "skirt" ? 1.24 : L.low === "gown" ? 1.38 : .90), -len - 1]], 14), .82), L.lowP ? surface("cloth", { map: pm.map, two: true }) : M(L.lowC, "cloth", { two: true })); if (skirt) trunk.add(skirt);
  const unit = cyl(1, 1, 1, 16), taper = cyl(1.0, .84, 1, 16), limb = (m, id, r) => ({ a: mesh(unit, m, id), b: mesh(unit, m, id), j: at(mesh(sph(1), m, id), 0, 0, 0, r), r });
  const legs = [-1, 1].map(q => { const id = ++PID, g = limb(skin, id, 5.1), c = ++PID, th = mesh(taper, pm, c), sn = mesh(taper, pm, c), kn = at(mesh(sph(1), pm, c), 0, 0, 0, w * .36), shoe = new THREE.Group(), sc = M(L.shoe || "#6f6880", "plain", { rough: .4 }); shoe.add(at(mesh(sph(1), sc), 0, 2.6, 4, [6.4, 4.6, 11])); shoe.add(at(mesh(sph(1), M("#f4f0ff")), 0, .8, 4, [6.8, 1.9, 11.5])); body.add(g.a, g.b, g.j, th, sn, kn, shoe); return { q, ...g, th, sn, kn, shoe }; });
  const arms = [-1, 1].map(q => { const id = ++PID, g = limb(skin, id, 4.1), c = ++PID, sm = clothM(top), sl = mesh(taper, sm, c), sb = at(mesh(sph(1), sm, c), 0, 0, 0, 7.6), full = !!(L.coat || L.zip || L.chain || L.steavTop), s2 = full && mesh(taper, sm, c), sj = full && at(mesh(sph(1), sm, c), 0, 0, 0, 6), hand = new THREE.Group(); hand.add(at(mesh(sph(1), skin, id), 0, 0, 0, [6, 6.2, 5.4])); hand.add(at(mesh(sph(1), skin, id), q * -4.2, 2, 2.4, [2.4, 4, 2.4], [0, 0, q * .5])); trunk.add(g.a, g.b, g.j, sl, sb, hand); if (full) trunk.add(s2, sj); return { q, ...g, sl, sb, s2, sj, hand, held: null, name: null }; });
  // head
  trunk.add(at(mesh(cyl(6.5, 7.5, 14), skin), 0, H + 4, 0));
  const hg = sph(1, 40, 30), hp = hg.attributes.position; for (let i = 0; i < hp.count; i++) { const y = hp.getY(i), c = y < 0 ? 1 - .10 * y * y : 1; hp.setX(i, hp.getX(i) * c); } hg.computeVertexNormals(); const skull = at(mesh(hg, skin.clone(), ++PID), 0, 0, 0, [A, B, D]); skull.material.onBeforeCompile = skin.onBeforeCompile; skull.material.customProgramCacheKey = skin.customProgramCacheKey; head.add(skull);
  if (L.ears || !/long|lina/i.test(L.hair)) for (const q of [-1, 1]) head.add(at(mesh(sph(1), skin), q * A * .98, -2, 0, [4.6, 7, 4]));
  head.add(at(mesh(sph(1), skin), 0, -5.5, D * .985, [3.1, 2.5, 3.2]));
  const F = 512 * res, span = 2 * max(A, B) * 1.02, ft = picture(F, F, () => {}), fg = new THREE.SphereGeometry(1, 44, 34, PI * .5 - 1.22, 2.44, .42, 2.20), fp = fg.attributes.position, fu = fg.attributes.uv;
  for (let i = 0; i < fp.count; i++) { const y = fp.getY(i), c = y < 0 ? 1 - .10 * y * y : 1, x = fp.getX(i) * c * A * 1.008, Y = y * B * 1.008; fu.setXY(i, .5 + x / span, .5 + Y / span); fp.setXYZ(i, x, Y, fp.getZ(i) * D * 1.008); } fg.computeVertexNormals();
  const fm = new THREE.MeshStandardMaterial({ map: ft, transparent: true, depthWrite: false, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2 }), fc = new THREE.Mesh(fg, fm); fc.layers.set(1); fc.receiveShadow = true; fc.renderOrder = 2; head.add(fc);
  HAIR3[L.hair]?.(head, A, B, D, hairM(L.hairC)); const hat = new THREE.Group(); if (L.hat) HATS3[L.hat]?.(hat, A, B, D); head.add(hat); if (L.earring) for (const q of [-1, 1]) head.add(at(mesh(sph(2.8), M("#ffd34d", "metal")), q * A * .99, -11, 4));
  if (L.coat) for (const q of [-1, 1]) trunk.add(at(mesh(new THREE.BoxGeometry(w * .95, 15, 2.4), clothM(L.coat)), q * w * .56, -13, w * .80, null, [-.05, q * .32, 0]));
  root.scale.setScalar(k); const FL = { ...L, skin: L.tan, hat: null, browC: L.browC || "#2a1a1e" }, p = V(), e = V(), a = V(), m2 = V();
  // small drawn signs of feeling float beside the head
  const fxT = picture(256, 256, () => {}), fx = new THREE.Sprite(new THREE.SpriteMaterial({ map: fxT, transparent: true, depthWrite: false })); fx.layers.set(1); fx.scale.set(110, 110, 1); fx.position.set(0, B + 4, 0); head.add(fx);
  return {
    look, L, k, top: height(L) * k, root,
    hide() { root.visible = false; },
    show(s) {
      const t = s.t || 0, step = s.step ?? 0, mv = s.move || 0, bob = abs(sin(step)) * 3.6 * mv + (s.beat || 0) * 2.2, br = sin(t * 1.9 + (s.id || 0)) * .5, pose = s.pose || POSE.rest, hx = s.hands || {}, sq = s.squash || 0, sit = s.sit ? 1 : 0, z = s.scale || 1;
      root.visible = true; root.position.set(s.x, (s.y || 0) + (s.jump || 0), s.z); root.scale.set(k * z * (1 + sq * .5), k * z * (1 - sq), k * z * (1 + sq * .5));
      const cam = atan2(world.camera.position.x - s.x, world.camera.position.z - s.z), yaw = s.yaw !== undefined ? s.yaw : s.back ? cam + PI : cam + (s.turn || 0) * .75 + (mv > .02 ? (s.dir || 0) * 1.15 * mv : 0); root.rotation.set(0, yaw, s.rot || 0);
      const seat = .45 / (k * z), hy = sit ? seat + 6 : mix(hip, 17, s.crouch || 0) + bob; trunk.position.set(0, hy, sit ? -4 : 0); trunk.rotation.set(sit ? .04 : .10 * mv + (s.nod || 0), 0, -(s.lean || 0)); trunk.scale.set(1, 1 + br * .004, 1);
      for (const g of legs) {
        const { q } = g, ph = step + (q > 0 ? PI : 0), kick = mv * sin(ph), lift = mv * max(0, cos(ph)) * 11; a.set(q * w * .46, hy - 4, sit ? -2 : 0);
        if (sit) { p.set(q * (w * .5 + 1), 4, seat * .62); e.set(q * (w * .5 + 2), seat + 4, seat * .60); } else { p.set(q * w * .44 + (s.stance || 0) * q * 9 + (s.crouch || 0) * q * 12, 4 + lift, kick * 21); e.copy(a).add(p).multiplyScalar(.5); e.z += 3 + lift * .9 + (s.crouch || 0) * 22; e.x += q * (s.crouch || 0) * 12; }
        link(g.a, a, e, g.r); link(g.b, e, p, g.r * .9); g.j.position.copy(e); g.shoe.position.set(p.x, p.y - 4, p.z); g.shoe.rotation.set(-kick * .5 - lift * .02, q * .14, 0);
        const long = L.low === "pants", shorts = /shorts|sampotman/.test(L.low) || long, show = shorts || sit; g.th.visible = !!show; g.sn.visible = !!long; g.kn.visible = !!(long || sit); if (show) { m2.lerpVectors(a, e, shorts && !long && !sit ? .78 : 1.0); link(g.th, a, m2, w * .46); g.kn.position.copy(e); g.kn.scale.setScalar(w * .40); } if (long) { m2.lerpVectors(e, p, .86); link(g.sn, e, m2, w * .42); }
      }
      if (skirt) { skirt.visible = !sit; skirt.rotation.x = .05 * mv * sin(step); skirt.scale.set(1, sit ? .5 : 1, 1 + .16 * mv * abs(sin(step))); } hips.visible = true;
      for (const g of arms) {
        const { q } = g, P = q < 0 ? pose.L : pose.R; a.set(q * w * .86, H - 7, 0); const x = a.x + P[0] * 1.02, y = a.y - P[1], inw = clamp((w * 1.25 - abs(x)) / (w * .7)), up = clamp(-P[1] / 30), low = clamp((P[1] - 30) / 8);
        const swing = mv * sin(step + (q > 0 ? 0 : PI)) * 20 * low; p.set(x, y + abs(swing) * .15, mix(5, w * .95 + 8 + (y > H ? 10 : 0), inw) * (1 - low * .75) + 7 * (1 - low) + swing - (sit && low ? -18 : 0)); if (sit && low > .5) p.y += 12;
        m2.subVectors(p, a); const l = hypot(m2.x, m2.y) || 1; let nx = m2.y / l, ny = -m2.x / l; if (nx * q < 0) { nx = -nx; ny = -ny; } e.copy(a).add(p).multiplyScalar(.5); e.x += nx * P[2] * .95; e.y += ny * P[2] * .95 - 2 * up; e.z -= 5 - 3 * up;
        link(g.a, a, e, g.r); link(g.b, e, p, g.r * .9); g.j.position.copy(e); g.sb.position.copy(a); m2.lerpVectors(a, e, g.s2 ? 1 : .74); link(g.sl, a, m2, 7.2); if (g.s2) { g.sj.position.copy(e); m2.lerpVectors(e, p, .84); link(g.s2, e, m2, 6.1); }
        g.hand.position.copy(p); g.hand.rotation.set(0, 0, 0); const n = q < 0 ? hx.L : hx.R; if (n !== g.name) { if (g.held) g.hand.remove(g.held); g.held = null; g.name = n; if (n && P3[n]) { g.held = new THREE.Group(); P3[n](g.held); g.hand.add(g.held); } } if (g.held) g.held.rotation.z = (hx.rot || 0) * -q;
      }
      head.position.set((s.headX || 0), H + B * .84 - (s.headY || 0) + br * .8, 1 + (s.headZ || 0)); head.rotation.set((s.lookY || 0) * .16 + (s.headY || 0) * .012, (s.look || 0) * .20 + (s.headTurn || 0), -(s.tilt || 0) - mv * sin(step) * .035, "YXZ"); hat.visible = !s.nohat; hat.position.y = s.hatUp || 0;
      const r = s.red || 0; skull.material.color.set(L.tan).lerp(new THREE.Color("#ff6a50"), r * .6);
      const c = ft.ctx, u = F / span; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, F, F); c.setTransform(u, 0, 0, u, F / 2, F / 2); c.translate(0, -1); c.scale(1.08, 1.08); face(c, FL, { ...s, turn: 0 }, { a: L.a, b: L.b }); ft.needsUpdate = true;
      const g = fxT.ctx, any = s.sweat || s.steam || s.stars || s.heart || s.notes || s.huh || s.idea; fx.visible = !!any; if (any) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 256, 256); g.setTransform(256 / 110, 0, 0, 256 / 110, 128, 128); signs(g, s, t, A, B); fxT.needsUpdate = true; }
    },
  };
}
// sweat, steam, stars, hearts, music notes, question mark
function signs(c, s, t, A, B) {
  const dot = (x, y, a, b, f) => { c.beginPath(); c.ellipse(x, y, a, b, 0, 0, 7); c.fillStyle = f; c.fill(); c.lineWidth = 1.6; c.strokeStyle = INK; c.stroke(); }; c.lineCap = c.lineJoin = "round";
  if (s.sweat) for (const [q, p] of [[-1, 0], [1, .5]]) { const u = (t * 1.3 + p) % 1; c.globalAlpha = s.sweat * (1 - u); dot(q * (A + 8), -4 + u * 22, 3.2, 5.2, "#8fd8ff"); }
  if (s.steam) for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const u = (t * 1.6 + i / 3) % 1; c.globalAlpha = s.steam * (1 - u); dot(q * (A + 5 + u * 18), 4 - u * 14, 3 + u * 6, 3 + u * 5, "#fff"); }
  if (s.stars) for (let i = 0; i < 4; i++) { const a = t * 5 + i * PI / 2; c.globalAlpha = 1; c.beginPath(); for (let j = 0; j < 10; j++) { const z = j * PI / 5 - PI / 2, k = j % 2 ? 2.6 : 6; c.lineTo(30 * cos(a) + k * cos(z), -20 + 7 * sin(a) + k * sin(z)); } c.closePath(); c.fillStyle = "#ffd83c"; c.fill(); c.lineWidth = 1.5; c.strokeStyle = INK; c.stroke(); }
  if (s.heart) for (let i = 0; i < 3; i++) { const u = (t * .7 + i / 3) % 1, x = (i - 1) * 20 + 3 * sin(t * 3 + i), y = -14 - u * 30; c.globalAlpha = sin(u * PI); c.beginPath(); c.moveTo(x, y + 6); c.bezierCurveTo(x - 14, y - 4, x - 7, y - 14, x, y - 5); c.bezierCurveTo(x + 7, y - 14, x + 14, y - 4, x, y + 6); c.fillStyle = "#ff5f96"; c.fill(); c.lineWidth = 1.5; c.strokeStyle = INK; c.stroke(); }
  if (s.notes) for (let i = 0; i < 4; i++) { const q = i % 2 ? 1 : -1, u = (t * .38 + i / 4) % 1, x = q * (A + 6 + u * 10), y = -2 - u * 36; c.globalAlpha = sin(u * PI); dot(x, y, 4, 3.2, "#ffe27a"); c.lineWidth = 2.4; c.strokeStyle = "#ffe27a"; c.beginPath(); c.moveTo(x + 3, y); c.lineTo(x + 3, y - 13); c.lineTo(x + 9, y - 10); c.stroke(); }
  for (const [on, w, f] of [[s.huh, "?", "#ffe27a"], [s.idea, "!", "#ff6a5a"]]) if (on) { c.globalAlpha = 1; c.font = "700 34px Latin"; c.textAlign = "center"; c.lineWidth = 7; c.strokeStyle = INK; c.strokeText(w, A * .9, -14 + 2 * sin(t * 6)); c.fillStyle = f; c.fillText(w, A * .9, -14 + 2 * sin(t * 6)); } c.globalAlpha = 1;
}
