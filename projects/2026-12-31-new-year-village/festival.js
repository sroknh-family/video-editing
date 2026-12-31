// Everything the New Year festival adds to the village. x = east, y = up, z = south, in metres.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { rng, FLOOR, WATER } from "./world.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const C = { mast: V(20.5, FLOOR, 16.5), stage: V(30.6, FLOOR, 16.5), stageTop: 1.12, pots: V(15.6, FLOOR, 21.6), raft: V(56, WATER, 13) };

// collects shapes by colour, then makes one mesh per colour
class Kit {
  constructor() { this.parts = new Map(); }
  add(geo, color, pos = [0, 0, 0], rot = [0, 0, 0], k = [1, 1, 1], opt = "") {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); g.applyMatrix4(new THREE.Matrix4().compose(V(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)), V(...(typeof k === "number" ? [k, k, k] : k))));
    for (const n of Object.keys(g.attributes)) if (!/position|normal|uv$/.test(n)) g.deleteAttribute(n);
    const key = color + "|" + opt; if (!this.parts.has(key)) this.parts.set(key, []); this.parts.get(key).push(g); return this;
  }
  box(color, pos, size, rot, opt) { return this.add(new THREE.BoxGeometry(...size), color, pos, rot, 1, opt); }
  cyl(color, pos, r1, r2, h, rot, opt, n = 16) { return this.add(new THREE.CylinderGeometry(r1, r2, h, n), color, pos, rot, 1, opt); }
  ball(color, pos, r, k = 1, opt) { return this.add(new THREE.SphereGeometry(r, 18, 12), color, pos, undefined, k, opt); }
  build(parent) {
    const out = new THREE.Group();
    for (const [key, list] of this.parts) {
      const [color, opt] = key.split("|"), m = new THREE.MeshStandardMaterial({ color, roughness: /gold/.test(opt) ? .28 : /gloss/.test(opt) ? .3 : .68, metalness: /gold/.test(opt) ? .55 : 0, side: /two/.test(opt) ? 2 : 0 });
      if (/glow/.test(opt)) { m.emissive.set(color); m.emissiveIntensity = +(/glow([\d.]+)/.exec(opt)?.[1] ?? 1); }
      const mesh = new THREE.Mesh(mergeGeometries(list), m); mesh.castShadow = !/glow/.test(opt); mesh.receiveShadow = true; out.add(mesh);
    }
    parent.add(out); return out;
  }
}
export function panel(w, h, draw, { px = 200, glow = .5, x = 0, y = 0, z = 0, ry = 0, rx = 0, double = false, clear = false } = {}) {     // a flat picture in the world
  const c = document.createElement("canvas"); c.width = Math.round(w * px); c.height = Math.round(h * px); const g = c.getContext("2d"); draw(g, c.width, c.height);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 16;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map, emissive: "#fff", emissiveMap: map, emissiveIntensity: glow, roughness: .6, side: double ? 2 : 0, transparent: clear, alphaTest: clear ? .4 : 0 })); m.position.set(x, y, z); m.rotation.set(rx, ry, 0, "YXZ");
  m.redraw = f => { g.clearRect(0, 0, c.width, c.height); f(g, c.width, c.height); map.needsUpdate = true; }; return m;
}
export function words(g, text, x, y, size, max, fill, font = "KKoulen", stroke) {
  let s = size; g.textAlign = "center"; do { g.font = `${s}px ${font}`; s -= 2; } while (g.measureText(text).width > max); const q = g.measureText(text), yy = y + (q.actualBoundingBoxAscent - q.actualBoundingBoxDescent) / 2;
  if (stroke) { g.lineJoin = "round"; g.lineWidth = size * .16; g.strokeStyle = stroke; g.strokeText(text, x, yy); } g.fillStyle = fill; g.fillText(text, x, yy);
}
function kbach(g, W, H, color, n) {                    // repeating Khmer flame leaf border
  g.fillStyle = color; const s = W / n; for (let i = 0; i < n; i++) { const x = (i + .5) * s; g.beginPath(); g.moveTo(x - s * .46, H); g.bezierCurveTo(x - s * .5, H * .45, x - s * .08, H * .5, x, 0); g.bezierCurveTo(x + s * .08, H * .5, x + s * .5, H * .45, x + s * .46, H); g.fill(); g.save(); g.globalCompositeOperation = "destination-out"; g.beginPath(); g.ellipse(x, H * .74, s * .13, H * .15, 0, 0, 7); g.fill(); g.restore(); }
}
const roofShape = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.quadraticCurveTo(-w * .2, h * .22, 0, h); s.quadraticCurveTo(w * .2, h * .22, w / 2, 0); s.lineTo(w / 2 - .16, -.02); s.quadraticCurveTo(w * .17, h * .12, 0, h - .3); s.quadraticCurveTo(-w * .17, h * .12, -w / 2 + .16, -.02); s.closePath(); return s; };
const fill = (w, h) => { const s = new THREE.Shape(); s.moveTo(-w / 2 + .1, 0); s.quadraticCurveTo(-w * .18, h * .16, 0, h - .16); s.quadraticCurveTo(w * .18, h * .16, w / 2 - .1, 0); s.closePath(); return s; };
function khmerRoof(k, x, y, z, w, d, h, turn = 0, color = "#e2702a") {         // ridge along local z
  const M = (g, c, p, o, r = [0, 0, 0]) => { const q = V(...p).applyEuler(new THREE.Euler(0, turn, 0)); g = g.clone(); g.rotateX(r[0]); g.rotateZ(r[2]); k.add(g, c, [x + q.x, y + q.y, z + q.z], [0, turn, 0], 1, o); };
  const g = new THREE.ExtrudeGeometry(roofShape(w, h), { depth: d, bevelEnabled: false, curveSegments: 14 }); g.translate(0, 0, -d / 2); M(g, color, [0, 0, 0], "gloss");
  for (const e of [-1, 1]) {
    const f = new THREE.ExtrudeGeometry(fill(w, h), { depth: .08, bevelEnabled: false, curveSegments: 14 }); f.translate(0, 0, e * (d / 2 - .22) - .04); M(f, "#8f1d30", [0, 0, 0], "");
    for (const s of [-1, 1]) { const pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12, a = (1 - u) ** 2 * (s * w / 2) + 2 * u * (1 - u) * (s * w * .2), b = 2 * u * (1 - u) * h * .22 + u * u * h; pts.push(V(a, b + .05, e * d / 2)); } pts.unshift(V(s * (w / 2 + .34), .42, e * d / 2)); M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, .075, 8), "#f6b93a", [0, 0, 0], "gold"); }
    M(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, h - .1, e * d / 2), V(0, h + .35, e * (d / 2 + .16)), V(0, h + .8, e * (d / 2 + .02)), V(0, h + 1.25, e * (d / 2 + .3))]), 16, .065, 8), "#f6b93a", [0, 0, 0], "gold");
  }
}

export function makeFestival(world) {
  const { scene } = world, all = new THREE.Group(); scene.add(all); const R = rng(17), night = new THREE.Group(); all.add(night);
  // clear the plaza
  for (const n of ["table_01", "table_02", "table_03", "ice_cart", "basket_04", "basket_05", "basket_06"]) world.get(n).visible = false;
  for (const t of [1, 2, 3]) for (const s of [1, 2, 3, 4]) world.get(`table_0${t}_stool_${s}`).visible = false;

  // ---------- strings of lights and flags ----------
  const bulbs = [], colors = ["#ffd27a", "#ffd27a", "#ff8fb0", "#ffd27a", "#8fd0ff", "#ffb35c"], wires = [], flags = [];
  const string = (a, b, sag, gap, what) => {
    const n = Math.max(3, Math.round(a.distanceTo(b) / gap)), at = u => V(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u - sag * 4 * u * (1 - u), a.z + (b.z - a.z) * u);
    wires.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 13 }, (_, i) => at(i / 12))), 24, .012, 4));
    for (let i = 1; i < n; i++) { const p = at(i / n); if (what === "flag") flags.push([p, Math.atan2(b.x - a.x, b.z - a.z) + PI / 2, i]); else bulbs.push([p.setY(p.y - .1), colors[(i + bulbs.length) % 6], what || .075]); }
  };
  const M = C.mast, top = V(M.x, 7.4, M.z), ring = [];
  for (let i = 0; i < 12; i++) { const a = i * PI / 6 + .26, x = Math.max(10.8, Math.min(33, M.x + 13 * Math.cos(a))), z = Math.max(8.3, Math.min(24.9, M.z + 12 * Math.sin(a))); ring.push(V(x, 3.5 + (x > 29 ? 1.9 : 0), z)); }
  ring.forEach((p, i) => { string(top, p, .9, .62); string(p, ring[(i + 1) % 12], .35, .55, "flag"); });
  for (let i = 0; i < 6; i++) string(V(-3.2, 5.2, -14 + i * 9), V(3.4, 5.5, -10 + i * 9), .8, .55); string(V(3.5, 5.6, 8), V(9.6, 4.9, 13.6), .5, .5); string(V(3.5, 5.6, 26), V(9.6, 4.9, 19.4), .5, .5);
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const x = i => 47.4 + i * 4.4, y = i => .75 + 1.25 * Math.sin(PI * i / 5) + 1.4; string(V(x(i), y(i), s * 2.1), V(x(i + 1), y(i + 1), s * 2.1), .3, .4); }
  const wire = new THREE.Mesh(mergeGeometries(wires), new THREE.MeshStandardMaterial({ color: "#1b1424" })); all.add(wire);
  const tmp = new THREE.Color();
  const tri = new THREE.BufferGeometry(); tri.setAttribute("position", new THREE.Float32BufferAttribute([-.17, 0, 0, .17, 0, 0, 0, -.42, 0], 3)); tri.computeVertexNormals();
  const flag = new THREE.InstancedMesh(tri, new THREE.MeshStandardMaterial({ side: 2, roughness: .9, emissive: "#fff", emissiveIntensity: .05 }), flags.length), fc = ["#e8443f", "#f6b32f", "#2f9e6a", "#3a78d8", "#f07aa8"].map(c => new THREE.Color(c)); flags.forEach((f, i) => flag.setColorAt(i, fc[i % 5])); flag.frustumCulled = false; all.add(flag);

  // ---------- mast with a flower table: the ramvong goes round it ----------
  const k = new Kit(); k.cyl("#a9793f", [M.x, 3.8, M.z], .06, .1, 7.4, undefined, "", 10); for (let i = 0; i < 9; i++) k.cyl("#6b4526", [M.x, .9 + i * .75, M.z], .1, .1, .05, undefined, "", 10);
  k.cyl("#b3282d", [M.x, .55, M.z], .95, 1.05, .85); k.cyl("#f6b93a", [M.x, .99, M.z], 1.02, 1.02, .07, undefined, "gold"); for (let i = 0; i < 16; i++) { const a = i * PI / 8; k.add(new THREE.ConeGeometry(.15, .42, 5), "#f3c14b", [M.x + 1.03 * Math.cos(a), .72, M.z + 1.03 * Math.sin(a)], [PI, 0, 0], [1, 1, .4], "gold"); }
  for (let j = 0; j < 4; j++) for (let i = 0; i < 14 - j * 3; i++) { const n = 14 - j * 3, a = i * 2 * PI / n + j; k.ball(["#ff8fb8", "#ffd34d", "#ffffff", "#ff6b5e"][(i + j) % 4], [M.x + (.72 - j * .17) * Math.cos(a), 1.12 + j * .2, M.z + (.72 - j * .17) * Math.sin(a)], .12, [1, .8, 1]); }
  const star = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = PI / 2 + i * PI / 5, r = i % 2 ? .26 : .62; star[i ? "lineTo" : "moveTo"](r * Math.cos(a), r * Math.sin(a)); } for (const ry of [0, PI / 2]) k.add(new THREE.ExtrudeGeometry(star, { depth: .1, bevelEnabled: false }), "#ffc93f", [M.x - (ry ? .05 : 0), 7.95, M.z - (ry ? 0 : .05)], [0, ry, 0], 1, "glow.9");

  // ---------- stage ----------
  const S = C.stage, T = C.stageTop, W = 9.6; k.box("#7a2430", [S.x + .2, T / 2, S.z], [4.6, T, W]); k.box("#a55a34", [S.x + .2, T + .02, S.z], [4.7, .08, W + .1], undefined, "gloss"); k.box("#f6b93a", [S.x - 2.14, T - .05, S.z], [.08, .16, W + .14], undefined, "gold");
  for (let i = 0; i < 17; i++) k.add(new THREE.SphereGeometry(.31, 12, 8, 0, 7, 0, 1.7), i % 2 ? "#e2437c" : "#ff7fa6", [S.x - 2.2, .42, S.z - W / 2 + .3 + i * .5625], [0, 0, PI / 2 + .2], [1.35, .5, .8], "gloss");
  for (let i = 0; i < 3; i++) k.box("#8a3c2c", [S.x - 2.5 - i * .32, .86 - i * .3, S.z + 3.4], [.36, .14, 1.5]);
  for (const z of [-W / 2 + .3, W / 2 - .3]) for (const x of [-1.8, 2.1]) { k.cyl("#b52a34", [S.x + x, T + 2, S.z + z], .13, .15, 3.9, undefined, "gloss"); k.cyl("#f6b93a", [S.x + x, T + .16, S.z + z], .2, .24, .28, undefined, "gold"); k.cyl("#f6b93a", [S.x + x, T + 3.85, S.z + z], .26, .15, .3, undefined, "gold"); }
  khmerRoof(k, S.x + .15, T + 4, S.z, W + 1.5, 5.2, 2.0, PI / 2); khmerRoof(k, S.x + .15, T + 5.1, S.z, W * .62, 5.7, 2.1, PI / 2, "#eb8a2c"); k.cyl("#f6b93a", [S.x + .1, T + 7.9, S.z], .02, .3, 1.7, undefined, "gold");
  for (const z of [-W / 2 - .85, W / 2 + .85]) { for (let i = 0; i < 3; i++) { k.box("#1d1a24", [S.x - 1.3, .55 + i * .98, S.z + z], [.85, .92, .95]); for (const r of [.33, .2]) k.cyl(r > .3 ? "#3a3644" : "#0c0a10", [S.x - 1.75, .55 + i * .98, S.z + z], r, r, .06 + (r < .3 ? .03 : 0), [0, 0, PI / 2]); } }
  k.build(all);
  all.add(panel(W - .5, 3.9, (g, w, h) => {              // painted back cloth
    const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, "#5a1230"); q.addColorStop(1, "#c4303d"); g.fillStyle = q; g.fillRect(0, 0, w, h); for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(${i % 2 ? "255,150,120" : "30,0,20"},.13)`; g.fillRect(i * w / 26, 0, w / 52, h); }
    const L = document.createElement("canvas"); L.width = w; L.height = h * .16; kbach(L.getContext("2d"), w, L.height, "#ffc94d", 22); g.drawImage(L, 0, h * .84); g.save(); g.scale(1, -1); g.drawImage(L, 0, -h * .16); g.restore();
    g.fillStyle = "rgba(255,196,80,.9)"; for (let a = 0; a < 5; a++) { const x = w * (.5 + (a - 2) * .062), hh = h * [.3, .4, .54, .4, .3][a]; g.beginPath(); g.moveTo(x - w * .036, h * .8); g.bezierCurveTo(x - w * .045, h * .8 - hh * .5, x - w * .012, h * .8 - hh * .8, x, h * .8 - hh); g.bezierCurveTo(x + w * .012, h * .8 - hh * .8, x + w * .045, h * .8 - hh * .5, x + w * .036, h * .8); g.fill(); } g.fillRect(w * .32, h * .76, w * .36, h * .06);
  }, { px: 110, glow: .12, x: S.x + 2.32, y: T + 2, z: S.z, ry: -PI / 2 }));
  all.add(panel(6.4, 1.15, (g, w, h) => { g.fillStyle = "#b11f2f"; g.fillRect(0, 0, w, h); g.strokeStyle = "#ffd768"; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20); words(g, "សួស្តីឆ្នាំថ្មី ២០២៧", w / 2, h / 2, h * .62, w * .88, "#ffe58c"); }, { px: 180, glow: .42, x: S.x - 2.55, y: T + 3.62, z: S.z, ry: -PI / 2 }));
  for (const s of [-1, 1]) string(V(S.x - 2.65, T + 4.0, S.z + s * 5.4), V(S.x - 2.7, T + 6.1, S.z), .55, .3); 
  const clock = panel(2.5, 1.15, () => {}, { px: 200, glow: 1.5, x: S.x + 2.25, y: T + 3.05, z: S.z, ry: -PI / 2 }); all.add(clock);
  // Khmer roof over the market gate
  const g2 = new Kit(); khmerRoof(g2, 9.6, 4.3, 16.5, 8.6, 1.5, 2.0, PI / 2); khmerRoof(g2, 9.6, 5.3, 16.5, 5.2, 1.8, 1.9, PI / 2, "#eb8a2c"); g2.cyl("#f6b93a", [9.6, 7.7, 16.5], .02, .2, 1.3, undefined, "gold"); for (const s of [-1, 1]) { g2.box("#b52a34", [9.6, 2.15, 16.5 + s * 3], [.44, 4.2, .44], undefined, "gloss"); g2.box("#f6b93a", [9.6, .35, 16.5 + s * 3], [.62, .5, .62], undefined, "gold"); g2.box("#f6b93a", [9.6, 4.05, 16.5 + s * 3], [.62, .2, .62], undefined, "gold"); } g2.build(all);
  all.add(panel(5.0, 1.15, (g, w, h) => { g.fillStyle = "#b11f2f"; g.fillRect(0, 0, w, h); g.strokeStyle = "#ffd768"; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20); words(g, "បុណ្យឆ្លងឆ្នាំភូមិយើង", w / 2, h / 2, h * .6, w * .88, "#ffe58c"); }, { px: 200, glow: .42, x: 9.2, y: 3.62, z: 16.5, ry: -PI / 2 }));
  for (const n of ["sign_market", "sign_market_back", "sign_market_frame", "sign_market_back_frame"]) { const o = world.root.getObjectByName(n); if (o) o.visible = false; }

  // ---------- paper lanterns ----------
  const lan = new Kit(); const lanterns = []; for (let i = 0; i < 9; i++) { lanterns.push(V(12 + i * 2.35, 3.25 + .15 * (i % 2), 11.2)); lanterns.push(V(12 + i * 2.35, 3.25 + .15 * (i % 2), 22)); }
  lanterns.forEach((p, i) => { const c = ["#ff5b3d", "#ffb52e", "#ff6f9c"][i % 3]; lan.ball(c, p.toArray(), .3, [1, .82, 1], "glow.55"); lan.cyl("#3a1c1c", [p.x, p.y + .27, p.z], .1, .1, .05); lan.cyl("#3a1c1c", [p.x, p.y - .27, p.z], .1, .1, .05); lan.box("#ffcf4a", [p.x, p.y - .45, p.z], [.03, .32, .03]); }); lan.build(all);
  string(V(10.8, 3.6, 11.2), V(33, 3.6, 11.2), .02, 90); string(V(10.8, 3.6, 22), V(33, 3.6, 22), .02, 90); wire.geometry = mergeGeometries(wires);

  // ---------- pot game ----------
  const P = C.pots, pk = new Kit(); for (const s of [-1, 1]) { pk.cyl("#8a5a34", [P.x + s * 2.3, 1.6, P.z], .07, .09, 3.1, [0, 0, 0], "", 10); pk.cyl("#e2403a", [P.x + s * 2.3, 2.95, P.z], .1, .1, .22, undefined, "", 10); } pk.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-2.3, 0, 0), V(0, -.16, 0), V(2.3, 0, 0)]), 20, .022, 6), "#d9b77a", [P.x, 3.0, P.z]); pk.build(all);
  const pots = [-1.45, -.5, .5, 1.45].map((x, i) => { const g = new THREE.Group(), q = new Kit(); q.cyl("#d9b77a", [0, -.2, 0], .012, .012, .42, undefined, "", 5); const pts = [[.0, -.92], [.2, -.9], [.33, -.72], [.3, -.55], [.17, -.45], [.2, -.4]].map(a => new THREE.Vector2(...a)); q.add(new THREE.LatheGeometry(pts, 22), ["#c5633a", "#b7552f", "#cf6f43", "#b9572f"][i], [0, 0, 0], undefined, 1, "two"); q.build(g);
    const face = panel(.42, .3, (c, w, h) => { c.lineCap = "round"; c.strokeStyle = c.fillStyle = "#fff3da"; c.lineWidth = w * .06; for (const s of [-1, 1]) { c.beginPath(); c.arc(w / 2 + s * w * .22, h * .34, w * .07, 0, 7); c.fill(); } c.beginPath(); c.arc(w / 2, h * .45, w * .2, .3, PI - .3); c.stroke(); }, { px: 400, glow: .2, clear: true, z: -.335, y: -.7, ry: PI }); g.add(face); g.position.set(P.x + x, 3 - .14 * (1 - (x / 2.3) ** 2), P.z); all.add(g); return g; });

  // ---------- river: lotus lights and the dance raft ----------
  const petal = new THREE.SphereGeometry(.16, 8, 6), lotus = []; petal.scale(.55, 1.25, .28); for (let j = 0; j < 2; j++) for (let i = 0; i < 8; i++) { const g = petal.clone(); g.translate(0, .16, 0); g.rotateX(j ? .45 : .95); g.translate(0, 0, .1); g.rotateY(i * PI / 4 + j * .4); lotus.push(g); }
  const LG = mergeGeometries(lotus), leaf = new THREE.CylinderGeometry(.36, .33, .03, 18), flame = new THREE.SphereGeometry(.05, 8, 6); flame.scale(1, 2, 1); flame.translate(0, .32, 0); const spots = []; for (let i = 0; i < 74; i++) spots.push([R(48.5, 64.5), R(1.5, 34), R(.75, 1.35), R(0, 6)]);
  const inst = (g, m) => { const o = new THREE.InstancedMesh(g, m, spots.length); o.frustumCulled = false; all.add(o); return o; }; const lm = [inst(LG, new THREE.MeshStandardMaterial({ color: "#ff5f9b", emissive: "#ff3f7c", emissiveIntensity: .55, roughness: .5 })), inst(leaf, new THREE.MeshStandardMaterial({ color: "#2f9455", roughness: .5 })), inst(flame, new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffbe55").multiplyScalar(5) }))];
  const raft = new THREE.Group(); raft.position.copy(C.raft); all.add(raft); const rk = new Kit(); rk.box("#7a2430", [0, .28, 0], [2.8, .5, 6.4]); rk.box("#a55a34", [0, .55, 0], [2.9, .06, 6.5], undefined, "gloss"); for (let i = 0; i < 15; i++) for (const s of [-1, 1]) rk.add(new THREE.SphereGeometry(.26, 10, 7), i % 2 ? "#e2437c" : "#ff7fa6", [s * 1.48, .34, -3 + i * .43], [0, 0, s * .35], [.45, 1.25, .8], "glow.25"); for (let i = 0; i < 7; i++) for (const s of [-1, 1]) rk.add(new THREE.SphereGeometry(.26, 10, 7), i % 2 ? "#e2437c" : "#ff7fa6", [-1.26 + i * .42, .34, s * 3.28], [s * -.35, 0, 0], [.8, 1.25, .45], "glow.25");
  for (const x of [-1.2, 1.2]) for (const z of [-2.95, 2.95]) { rk.cyl("#b52a34", [x, 2.0, z], .06, .07, 2.9, undefined, "gloss", 10); } khmerRoof(rk, 0, 3.4, 0, 3.6, 7.2, 1.3); for (let i = 0; i < 7; i++) rk.cyl("#fff0c8", [-1.36, .74, -2.7 + i * .9], .03, .04, .3, undefined, "", 8).ball("#ffb74a", [-1.36, .96, -2.7 + i * .9], .045, [1, 1.9, 1], "glow6"); rk.build(raft);
  for (const s of [-1, 1]) string(V(C.raft.x + s * 1.85, 2.85, C.raft.z - 3.6), V(C.raft.x + s * 1.85, 2.85, C.raft.z + 3.6), .12, .28);
  const raftLight = new THREE.PointLight("#ffb060", 0, 12, 1.4); raftLight.position.set(C.raft.x - 1.5, 2.6, C.raft.z); scene.add(raftLight);

  // ---------- kites ----------
  const kites = [["#e8443f", "#ffd34d"], ["#2f78d8", "#fff3da"], ["#2f9e6a", "#ffb52e"]].map(([a, b], i) => { const m = panel(3, 4.4, (g, w, h) => { g.translate(w / 2, h * .34); g.fillStyle = a; g.strokeStyle = "#3a2430"; g.lineWidth = 7; const wing = (r, y, hh) => { g.beginPath(); g.moveTo(-r, y); g.quadraticCurveTo(0, y - hh, r, y); g.quadraticCurveTo(0, y + hh * .7, -r, y); g.fill(); g.stroke(); }; wing(w * .46, 0, h * .2); g.fillStyle = b; wing(w * .3, h * .24, h * .12); g.beginPath(); g.ellipse(0, 0, w * .1, h * .15, 0, 0, 7); g.fill(); g.stroke(); g.strokeStyle = b; g.lineWidth = 12; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 14, h * .28); g.bezierCurveTo(s * 60, h * .42, s * -30, h * .48, s * 40, h * .63); g.stroke(); } }, { px: 90, glow: .55, double: true, clear: true }); all.add(m); return m; });

  // ---------- moving light: warm key over the dance, coloured stage lamps ----------
  const key = new THREE.SpotLight("#ffb56a", 0, 34, .98, .7, 1.1); key.position.set(M.x - 3, 11.5, M.z + 1.5); key.target.position.set(M.x, 0, M.z); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0006; key.shadow.normalBias = .03; key.shadow.radius = 5; scene.add(key, key.target);
  const beams = [["#ff5fa2", -3.6], ["#59b8ff", 3.6], ["#ffd36b", 0]].map(([c, z]) => { const l = new THREE.SpotLight(c, 0, 26, .42, .6, 1); l.position.set(S.x - 1.9, T + 3.9, S.z + z); scene.add(l, l.target);
    const cone = new THREE.Mesh(new THREE.CylinderGeometry(.08, 2.4, 9, 28, 1, true).translate(0, -4.5, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(c) }, a: { value: 0 } }, vertexShader: "varying float v;varying vec3 n,e;void main(){v=uv.y;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);e=normalize(-p.xyz);gl_Position=projectionMatrix*p;}", fragmentShader: "varying float v;varying vec3 n,e;uniform vec3 c;uniform float a;void main(){float k=pow(abs(dot(normalize(n),normalize(e))),2.);gl_FragColor=vec4(c*a*v*v*k,1.);}" })); cone.position.copy(l.position); scene.add(cone); return { l, cone }; });
  const stageFill = new THREE.PointLight("#ffc487", 0, 11, 1.2); stageFill.position.set(S.x - 1.4, T + 3.3, S.z); scene.add(stageFill);
  const stallFill = [14.5, 24.5].flatMap(x => [9.6, 23.4].map(z => { const l = new THREE.PointLight("#ff9c50", 0, 9, 1.4); l.position.set(x, 2.5, z); scene.add(l); return l; }));

  // ---------- fireworks: every spark is worked out from the time, so frames can be made in any order ----------
  const N = 170, TR = 6, bursts = []; let fire = null;
  const setBursts = list => {                            // [time, x, y, z, colour, size]
    const n = list.length * N * TR, p = new Float32Array(n * 3), d = new Float32Array(n * 3), col = new Float32Array(n * 3), b = new Float32Array(n * 2), r = rng(5); let i = 0;
    for (const [t, x, y, z, c, s] of list) { bursts.push([t, new THREE.Color(c)]); const q = new THREE.Color(c); for (let j = 0; j < N; j++) { const u = 1 - 2 * (j + .5) / N, a = j * 2.39996, w = Math.sqrt(1 - u * u), v = s * r(.82, 1.08); for (let k = 0; k < TR; k++, i++) { p.set([x, y, z], i * 3); d.set([v * w * Math.cos(a), v * u, v * w * Math.sin(a)], i * 3); const e = tmp.copy(q).lerp(new THREE.Color("#fff"), j % 7 === 0 ? .7 : .08); col.set([e.r, e.g, e.b], i * 3); b.set([t, k], i * 2); } } }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("d", new THREE.BufferAttribute(d, 3)); g.setAttribute("col", new THREE.BufferAttribute(col, 3)); g.setAttribute("b", new THREE.BufferAttribute(b, 2));
    fire = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { T: { value: 0 } }, vertexShader: "attribute vec3 d,col;attribute vec2 b;uniform float T;varying vec3 c;void main(){float t=T-b.x-b.y*.045;float on=step(0.,t)*step(t,2.6);float k=(1.-exp(-t*2.1))/2.1*2.1;vec3 p=position+d*k-vec3(0.,1.7*t*t,0.);float f=pow(max(0.,1.-t/2.5),1.4)*(1.-b.y/6.5);float tw=.65+.35*sin(t*34.+d.x*9.+d.y*5.);c=col*f*on*3.4*mix(1.,tw,smoothstep(.7,1.4,t));vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=on>0.?projectionMatrix*q:vec4(2.,2.,2.,1.);gl_PointSize=clamp(560./-q.z*(1.-b.y*.09),1.5,15.);}", fragmentShader: "varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*smoothstep(1.,.1,r),1.);}" })); fire.frustumCulled = false; scene.add(fire);
  };
  // the bulbs of every string above
  const bulb = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({ color: "#fff", toneMapped: true }), bulbs.length), m4 = new THREE.Matrix4(); bulb.frustumCulled = false; all.add(bulb);
  bulbs.forEach(([p, , r], i) => bulb.setMatrixAt(i, m4.makeScale(r, r * 1.2, r).setPosition(p)));
  const bulbColor = bulbs.map(b => new THREE.Color(b[1]));
  // drifting sparks and steam
  const dust = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(Array.from({ length: 260 * 3 }, (_, i) => i % 3 === 0 ? R(8, 36) : i % 3 === 1 ? R(.5, 7) : R(5, 29)), 3)), new THREE.PointsMaterial({ color: new THREE.Color("#ffcf8a").multiplyScalar(1.5), size: .035, transparent: true, opacity: .55, depthWrite: false })); all.add(dust);
  // confetti
  const CN = 420, conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(.1, .065), new THREE.MeshBasicMaterial({ side: 2 }), CN), cs = Array.from({ length: CN }, (_, i) => { conf.setColorAt(i, fc[i % 5]); return [R(17, 31), R(10.5, 22.5), R(0, 3.2), R(.8, 1.5), R(0, 7), R(5, 8.4)]; }), e4 = new THREE.Euler(); conf.frustumCulled = false; all.add(conf); let confAt = 1e9;

  return {
    all, clock, pots, raft, setBursts, key, setConfetti: t => confAt = t,
    // act: { festive: true at night, energy: 0 to 1 }
    update(t, { energy = .6, beat = 0, aim = null } = {}) {
      const L = world.L, on = world.mode === "night" ? 1 : world.mode === "sunset" ? .8 : .06, nt = world.mode === "night" ? 1 : 0;
      bulbs.forEach((b, i) => bulb.setColorAt(i, tmp.copy(bulbColor[i]).multiplyScalar(on * (1.75 + .6 * Math.sin(t * 3 + i * 1.7)) + .12))); bulb.instanceColor.needsUpdate = true;
      flags.forEach(([p, r, n], i) => { m4.makeRotationFromEuler(e4.set(.32 * Math.sin(t * 2.1 + n * .7 + p.x), r, 0, "YXZ")).setPosition(p); flag.setMatrixAt(i, m4); }); flag.instanceMatrix.needsUpdate = true;
      spots.forEach(([x, z, s, a], i) => { m4.makeRotationY(a + t * .06).scale(V(s, s, s)).setPosition(x + .25 * Math.sin(t * .3 + a), WATER + .03 + .025 * Math.sin(t * 1.4 + a * 3), z + .35 * Math.sin(t * .22 + a * 2)); lm.forEach(o => o.setMatrixAt(i, m4)); }); lm.forEach(o => o.instanceMatrix.needsUpdate = true); lm[0].material.emissiveIntensity = .1 + .6 * nt;
      raft.position.y = WATER + .05 + .035 * Math.sin(t * 1.1); raft.rotation.z = .012 * Math.sin(t * .9); raftLight.intensity = 9 * nt;
      kites.forEach((m, i) => { m.visible = !nt; const a = t * .5 + i * 2.1; m.position.set([-12, 14, -2][i] + 2 * Math.sin(a), [19, 23, 27][i] + 1.3 * Math.sin(a * 1.7), [-38, -44, -60][i]); m.rotation.set(-.2, .3 * Math.sin(a), .22 * Math.sin(a * 1.3)); });
      pots.forEach((p, i) => { p.rotation.x = .07 * Math.sin(t * 2 + i * 1.3); p.rotation.z = .06 * Math.sin(t * 1.6 + i); });
      key.intensity = 42 * nt; stageFill.intensity = 7 * nt; stallFill.forEach((l, i) => l.intensity = (6.5 + .4 * Math.sin(t * 7 + i * 2)) * nt);
      beams.forEach(({ l, cone }, i) => { const a = t * .9 + i * 2.1, p = aim ? aim : V(M.x + 3 + 3.6 * Math.cos(a), 0, M.z + 5 * Math.sin(a * 1.2)); l.target.position.copy(p); l.intensity = 9 * nt * energy; cone.visible = nt > 0; cone.quaternion.setFromUnitVectors(V(0, -1, 0), p.clone().sub(l.position).normalize()); cone.material.uniforms.a.value = .17 * energy; });
      dust.position.set(.6 * Math.sin(t * .2), .3 * Math.sin(t * .31), .5 * Math.cos(t * .17)); dust.visible = nt > 0;
      let fl = 0; world.flashColor.set("#fff"); bursts.forEach(([b, c]) => { const q = t - b; if (q > 0 && q < 1.2) { const v = Math.exp(-q * 3.6); fl += v; world.flashColor.lerp(c, v * .7); } }); world.flash = Math.min(1, fl * .55); if (fire) { fire.visible = nt > 0; fire.material.uniforms.T.value = t; }
      conf.visible = t > confAt && t < confAt + 11; if (conf.visible) { cs.forEach(([x, z, w, v, a, h], i) => { const q = t - confAt - w * .8; m4.makeRotationFromEuler(e4.set(q * 5 + a, q * 3 + a, a)).setPosition(x + .5 * Math.sin(q * 1.8 + a), q < 0 ? -9 : Math.max(FLOOR + .02, h - q * v), z + .4 * Math.cos(q * 1.5 + a)); conf.setMatrixAt(i, m4); }); conf.instanceMatrix.needsUpdate = true; }
    },
  };
}
