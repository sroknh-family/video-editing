// The 3D Khmer night market. Street runs along z: gate at z = 13, pavilion at z = -31.
import * as THREE from "three";

const INK = "#1b1226", GOLD = "#f5b83d", RED = "#a92536";
const V = (x, y, z) => new THREE.Vector3(x, y, z);
let seed = 7;
const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };
const pick = list => list[Math.floor(rnd(0, list.length))];

/* ---------- drawn surfaces ---------- */
function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 16;
  return t;
}
const shade = (hex, k) => "#" + new THREE.Color(hex).offsetHSL(0, 0, k).getHexString();
const lam = (color, map) => new THREE.MeshLambertMaterial({ color, map: map || null });
const glow = (color, k) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k) });

const planks = (base, n = 6) => tex(512, 512, (g, w, h) => {
  for (let i = 0; i < n; i++) {
    const x = i * w / n;
    g.fillStyle = shade(base, rnd(-.045, .045)); g.fillRect(x, 0, w / n, h);
    g.strokeStyle = shade(base, -.09); g.lineWidth = 3;
    for (let k = 0; k < 4; k++) { const y = rnd(0, h), px = x + rnd(12, w / n - 12); g.beginPath(); g.moveTo(px, y); g.lineTo(px + rnd(-4, 4), y + rnd(40, 150)); g.stroke(); }
    g.fillStyle = INK; g.fillRect(x - 3, 0, 6, h);
  }
});
const bricks = (rx, ry) => tex(1024, 1024, (g, w, h) => {
  g.fillStyle = "#4a2436"; g.fillRect(0, 0, w, h);
  const rows = 16, cols = 8, bh = h / rows, bw = w / cols;
  for (let r = 0; r < rows; r++) for (let k = 0; k <= cols; k++) {
    const x = (k - (r % 2) * .5) * bw, wrapSeed = pick(["#b5603f", "#a9553b", "#c06d47", "#9d4c3a", "#b86643"]);
    if (k === cols && !(r % 2)) continue;
    g.fillStyle = r % 2 && (k === 0 || k === cols) ? "#b05a3d" : wrapSeed;
    g.beginPath(); g.roundRect(x + 4, r * bh + 4, bw - 8, bh - 8, 7); g.fill();
    g.fillStyle = "rgba(255,210,160,.13)"; g.fillRect(x + 10, r * bh + 8, bw - 20, 6);
  }
}, rx, ry);
const roofTiles = (rx, ry, base = "#e0702b") => tex(512, 512, (g, w, h) => {
  g.fillStyle = shade(base, -.25); g.fillRect(0, 0, w, h);
  const n = 8, s = w / n;
  for (let r = n; r >= -1; r--) for (let k = -1; k <= n; k++) {
    const x = (k + (((r % 2) + 2) % 2) * .5) * s;
    g.fillStyle = shade(base, ((k * 7 + r * 5 + 40) % 5 - 2) * .022);
    g.beginPath(); g.moveTo(x + 2, r * s); g.lineTo(x + 2, r * s + s * .75); g.quadraticCurveTo(x + s / 2, r * s + s * 1.35, x + s - 2, r * s + s * .75); g.lineTo(x + s - 2, r * s); g.closePath(); g.fill();
    g.strokeStyle = "#7c2f18"; g.lineWidth = 5; g.stroke();
  }
}, rx, ry);

function sign(text, w, h, bg, fg, size) {
  return tex(w, h, g => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = GOLD; g.lineWidth = 12; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = fg; g.font = `${size}px KKoulen`; g.textAlign = "center"; g.textBaseline = "alphabetic";
    const m = g.measureText(text);
    g.fillText(text, w / 2, h / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
  });
}

/* ---------- small building blocks ---------- */
const inkMat = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
function box(parent, w, h, d, mat, x, y, z, o = .025) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m);
  if (o) m.add(new THREE.Mesh(new THREE.BoxGeometry(w + 2 * o, h + 2 * o, d + 2 * o), inkMat));   // drawn outline
  return m;
}
function round(parent, geo, mat, x, y, z, o = .05) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; parent.add(m);
  if (o) { const k = new THREE.Mesh(geo, inkMat); k.scale.setScalar(1 + o); m.add(k); }
  return m;
}
const cyl = (r1, r2, h, n = 18) => new THREE.CylinderGeometry(r1, r2, h, n);
const ball = new THREE.SphereGeometry(1, 16, 12);
function horn(parent, pts, r, mat) {      // curved golden roof tip, thin at the end
  const curve = new THREE.CatmullRomCurve3(pts), geo = new THREE.TubeGeometry(curve, 24, r, 8), p = geo.attributes.position;
  for (let i = 0; i <= 24; i++) { const c = curve.getPointAt(i / 24), k = 1 - .9 * (i / 24) ** 1.4; for (let j = 0; j <= 8; j++) { const n = i * 9 + j; p.setXYZ(n, c.x + (p.getX(n) - c.x) * k, c.y + (p.getY(n) - c.y) * k, c.z + (p.getZ(n) - c.z) * k); } }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, mat); m.castShadow = true; parent.add(m);
}

/* ---------- Khmer roof: curved slopes, red gable, golden tips. Ridge runs along z. ---------- */
const goldMat = lam("#ffc04a"); goldMat.emissive = new THREE.Color("#7a4300");
function khmerRoof(parent, w, h, d, y, tiles) {
  const g = new THREE.Group(); g.position.y = y; parent.add(g);
  const prof = u => [w / 2 * u, h * Math.pow(1 - u, 1.35)];
  const mat = lam("#ffffff", tiles); mat.side = THREE.FrontSide; mat.emissive = new THREE.Color("#fff"); mat.emissiveMap = tiles; mat.emissiveIntensity = .3;
  const under = lam("#6b3a2c"); under.side = THREE.BackSide;
  [-1, 1].forEach(s => {
    const geo = new THREE.PlaneGeometry(1, 1, 1, 14), p = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) { const u = 1 - uv.getY(i), [px, py] = prof(u); p.setXYZ(i, s * px, py, (uv.getX(i) - .5) * d); }
    geo.computeVertexNormals(); const nm = geo.attributes.normal; for (let i = 0; i < nm.count; i++) nm.setXYZ(i, s * Math.abs(nm.getX(i)), Math.abs(nm.getY(i)), 0);
    if (s > 0) { const ix = geo.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; }
    const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; g.add(m); g.add(new THREE.Mesh(geo, under));
    box(g, .16, .16, d + .1, goldMat, s * w / 2, 0, 0, .02);
  });
  box(g, .2, .22, d + .1, goldMat, 0, h, 0, .02);
  [-1, 1].forEach(e => {
    const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0);
    for (let i = 14; i >= 0; i--) { const [a, b] = prof(i / 14); sh.lineTo(-a, b); }
    for (let i = 0; i <= 14; i++) { const [a, b] = prof(i / 14); sh.lineTo(a, b); }
    const gable = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshLambertMaterial({ color: RED, side: THREE.DoubleSide, emissive: "#3a0812" }));
    gable.position.z = e * (d / 2 - .12); g.add(gable);
    const z = e * d / 2;
    [-1, 1].forEach(s => {
      const pts = []; for (let i = 0; i <= 14; i++) { const [a, b] = prof(i / 14); pts.push(V(s * a, b + .04, z)); }
      const rim = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, .1, 8), goldMat); g.add(rim);
      horn(g, [V(s * w / 2, 0, z), V(s * (w / 2 + .22), .0, z), V(s * (w / 2 + .46), .16, z), V(s * (w / 2 + .5), .5, z)], .11, goldMat);
    });
    horn(g, [V(0, h, z), V(0, h + .3, z + e * .28), V(0, h + .85, z + e * .22), V(0, h + 1.5, z + e * .5)], .13, goldMat);
    const carve = tex(512, 512, (c, W, H) => {     // gold leaf pattern on dark red
      c.fillStyle = "#8c2230"; c.fillRect(0, 0, W, H); c.strokeStyle = "#f3b63f"; c.lineCap = "round";
      for (let q = 0; q < 5; q++) for (let v = 0; v < 5; v++) { const x = q * 102 + 51, y = v * 102 + 51; c.lineWidth = 9; [-1, 1].forEach(m => { c.beginPath(); c.arc(x + m * 21, y, 21, 0, m > 0 ? 4.6 : -4.6, m < 0); c.stroke(); }); c.fillStyle = "#ffd36b"; c.beginPath(); c.moveTo(x, y - 46); c.quadraticCurveTo(x + 17, y - 16, x, y); c.quadraticCurveTo(x - 17, y - 16, x, y - 46); c.fill(); }
    }, .55, .55);
    gable.material.color.set("#fff"); gable.material.map = carve; gable.material.emissive.set("#fff"); gable.material.emissiveMap = carve; gable.material.emissiveIntensity = .22;
  });
  return g;
}

/* ---------- stalls ---------- */
const STALLS = [   // Khmer name, goods, sign colour, awning colour, wall colour
  ["ផ្លែឈើ", "fruit", "#1f6b4a", "#2f9e5f", "#7a4a55"], ["គុយទាវ", "noodle", "#b3282d", "#e2483d", "#74465e"],
  ["ខោអាវ", "clothes", "#27508f", "#3f7fd0", "#80504a"], ["កាហ្វេ", "drinks", "#5b3424", "#e8952e", "#6b4668"],
  ["សាច់អាំង", "grill", "#a8331f", "#f0a63a", "#744a4a"], ["មួក", "hats", "#6a3490", "#a452c8", "#7d5048"],
];
function stall(scene, side, z, spec, lamps) {
  const [name, goods, signBg, awn, wall] = spec, g = new THREE.Group();
  g.position.set(side * 4.9, 0, z); g.rotation.y = -side * Math.PI / 2; scene.add(g);   // front faces the street
  const W = 3.7, D = 2.4, wood = lam("#fff", planks(wall)), post = lam("#5d3040");
  box(g, W + .2, .14, D + .3, lam("#6e4552"), 0, .07, 0);
  box(g, W, 2.9, .1, wood, 0, 1.5, -D / 2);
  [-1, 1].forEach(s => { box(g, .1, 2.9, D, wood, s * W / 2, 1.5, 0); box(g, .15, 3.15, .15, post, s * W / 2, 1.6, D / 2); });
  box(g, W + .3, .1, D + .3, lam("#4c3c66"), 0, 3.08, -.05);
  const counter = box(g, W - .3, .85, .7, lam("#fff", planks(shade(awn, -.06), 8)), 0, .56, .72);
  box(g, W - .15, .09, .86, lam("#e6a765"), 0, 1.03, .72);
  // striped cloth awning with a wavy edge
  const cloth = tex(1024, 512, (c, w, h) => {
    for (let i = 0; i < 10; i++) { c.fillStyle = i % 2 ? "#fff0d6" : awn; const x = i * w / 10; c.fillRect(x, 0, w / 10 + 1, h * .82); c.beginPath(); c.arc(x + w / 20, h * .82, w / 20, 0, Math.PI); c.fill(); }
    c.fillStyle = "rgba(27,18,38,.28)"; c.fillRect(0, h * .72, w, 7);
  });
  const am = new THREE.MeshLambertMaterial({ map: cloth, alphaTest: .5, side: THREE.DoubleSide, emissive: "#ffffff", emissiveMap: cloth, emissiveIntensity: .14 });
  const ag = new THREE.PlaneGeometry(W + .3, 1, 1, 10), ap = ag.attributes.position;
  for (let i = 0; i < ap.count; i++) { const u = .5 - ap.getY(i); const v = Math.min(u / .74, 1); ap.setXYZ(i, ap.getX(i), 2.98 - .42 * v - .1 * Math.sin(v * 3.14) - Math.max(0, u - .74) * 1.15, D / 2 - .05 + v * .95); }
  ag.computeVertexNormals(); const aw = new THREE.Mesh(ag, am); aw.castShadow = true; g.add(aw);
  // name board
  const board = lam("#fff", sign(name, 1024, 256, signBg, "#fff6dc", 150)); board.emissive = new THREE.Color("#fff"); board.emissiveMap = board.map; board.emissiveIntensity = .5;
  box(g, 2.7, .68, .1, [post, post, post, post, board, post], 0, 3.52, D / 2 - .1, .035);

  const top = 1.08;
  if (goods === "fruit") {
    [["#ff9a2e", .1], ["#e8344a", .1], ["#8fd13f", .12], ["#ffd23f", .1]].forEach(([col, r], i) => {
      const x = -1.2 + i * .8; round(g, cyl(.36, .27, .2), lam("#c98d4e"), x, top + .1, .72);
      const m = lam(col); [[0, 0], [.17, 0], [-.17, 0], [.08, .15], [-.08, .15], [.08, -.15], [-.08, -.15]].forEach(([a, b]) => round(g, ball, m, x + a, top + .24, .72 + b, .14).scale.setScalar(r));
      [[0, .05], [.08, -.06], [-.08, -.06]].forEach(([a, b]) => round(g, ball, m, x + a, top + .39, .72 + b, .14).scale.setScalar(r));
    });
    for (let i = 0; i < 5; i++) for (let k = 0; k < 5; k++) { const b = round(g, ball, lam("#ffdf4d"), -1.2 + i * .6 + .05 * (k - 2), 2.05 - .07 * Math.abs(k - 2), .5, .12); b.scale.set(.035, .17, .035); b.rotation.z = (k - 2) * .22; }
  } else if (goods === "noodle") {
    [-.95, .1].forEach(x => { round(g, cyl(.36, .33, .46), lam("#aeb9cc"), x, top + .23, .7); round(g, cyl(.32, .32, .04), lam("#ffb35c"), x, top + .47, .7, 0); });
    for (let i = 0; i < 4; i++) round(g, cyl(.17, .09, .12), lam(i % 2 ? "#f7f2e6" : "#4f9ad8"), .85 + (i % 2) * .4, top + .07 + Math.floor(i / 2) * .12, .74, .08);
  } else if (goods === "drinks") {
    ["#ff8a3d", "#6fd36a", "#ff5f8f", "#8a5636", "#ffd447", "#58c5e8"].forEach((col, i) => { const x = -1.3 + i * .5; round(g, cyl(.13, .1, .34), lam(col), x, top + .17, .72, .1); round(g, cyl(.14, .14, .04), lam("#fff"), x, top + .36, .72, .08); const st = box(g, .02, .24, .02, lam("#fff"), x + .03, top + .48, .72, 0); st.rotation.z = -.2; });
  } else if (goods === "grill") {
    box(g, 2.6, .24, .52, lam("#3a3346"), 0, top + .12, .72); const ember = new THREE.Mesh(new THREE.PlaneGeometry(2.45, .4), glow("#ff5a1c", 1.5)); ember.rotation.x = -Math.PI / 2; ember.position.set(0, top + .25, .72); g.add(ember);
    for (let i = 0; i < 9; i++) { const x = -1.1 + i * .275; box(g, .02, .02, .95, lam("#f0cf95"), x, top + .3, .84, 0); for (let k = 0; k < 3; k++) box(g, .13, .1, .13, lam("#b0522b"), x, top + .32, .6 + k * .16, .014); }
  } else if (goods === "clothes" || goods === "hats") {
    const rail = round(g, cyl(.03, .03, W - .3), post, 0, 2.3, .15, 0); rail.rotation.z = Math.PI / 2;
    for (let i = 0; i < 6; i++) {
      const x = -1.4 + i * .56, col = pick(["#ff6f61", "#ffd447", "#53c0e0", "#7bd389", "#ff9fd0", "#fff2dd"]);
      if (goods === "clothes") {
        const s = new THREE.Shape(); [[-.1, .3], [-.26, .22], [-.34, 0], [-.22, -.06], [-.18, .02], [-.18, -.42], [.18, -.42], [.18, .02], [.22, -.06], [.34, 0], [.26, .22], [.1, .3], [0, .22]].forEach(([a, b], n) => n ? s.lineTo(a, b) : s.moveTo(a, b));
        const m = lam(col); m.side = THREE.DoubleSide; const shirt = new THREE.Mesh(new THREE.ShapeGeometry(s), m); shirt.position.set(x, 1.95, .16); g.add(shirt);
        const k = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: INK })); k.position.set(x, 1.94, .145); k.scale.set(1.12, 1.08, 1); g.add(k);
      }
    }
    for (let i = 0; i < 5; i++) { const x = -1.3 + i * .65, m = lam(pick(["#e6b96a", "#ff8a5c", "#79b8ff", "#f2dfae", "#c78bea"])); if (goods === "hats") { round(g, cyl(.3, .3, .03), m, x, top + .03, .74, .06); round(g, cyl(.13, .17, .2), m, x, top + .13, .74, .08); round(g, cyl(.02, .34, .24), lam("#eccb84"), x, 1.95, .2, .06); } else box(g, .46, .1 + .05 * (i % 3), .4, m, x, top + .08, .74, .015); }
  }
  // hanging bulbs and one real light
  [-.95, .95].forEach(x => { box(g, .015, .35, .015, inkSolid, x, 2.85, .55, 0); const b = new THREE.Mesh(ball, glow("#ffd08a", 2.4)); b.scale.setScalar(.085); b.position.set(x, 2.64, .55); g.add(b); });
  const L = new THREE.PointLight("#ffb266", 11, 9, 1.6); L.position.set(side * 3.5, 2.55, z); scene.add(L); lamps.push(L);
}
const inkSolid = new THREE.MeshBasicMaterial({ color: INK });

/* ---------- everything together ---------- */
export function buildMarket(scene) {
  const moves = [], lamps = [];
  scene.fog = new THREE.FogExp2("#33205f", .011);
  scene.add(new THREE.HemisphereLight("#7d7bff", "#7a3b52", 1.15));
  const moon = new THREE.DirectionalLight("#b9c0ff", 1.1);
  moon.position.set(-14, 26, 10); moon.target.position.set(0, 0, -8); moon.castShadow = true;
  Object.assign(moon.shadow.camera, { left: -26, right: 26, top: 34, bottom: -34, near: 1, far: 90 });
  moon.shadow.mapSize.set(4096, 4096); moon.shadow.bias = -.0006; moon.shadow.normalBias = .04; moon.shadow.radius = 3;
  scene.add(moon, moon.target);

  // sky
  const sky = new THREE.Mesh(new THREE.SphereGeometry(180, 32, 24), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: tex(2048, 1024, (g, w, h) => {
    const k = g.createLinearGradient(0, 0, 0, h * .56); k.addColorStop(0, "#0e0c3a"); k.addColorStop(.5, "#22196b"); k.addColorStop(.8, "#5a3391"); k.addColorStop(1, "#c0587f");
    g.fillStyle = k; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 420; i++) { g.fillStyle = `rgba(255,246,220,${rnd(.25, .95)})`; g.beginPath(); g.arc(rnd(0, w), rnd(40, h * .43), rnd(.5, 1.7), 0, 7); g.fill(); }
  }) })); sky.position.y = -4; scene.add(sky);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(4.6, 48), new THREE.MeshBasicMaterial({ color: new THREE.Color(.98, .93, .76), fog: false })); disc.position.set(-26, 62, -140); disc.lookAt(0, 4, 0); scene.add(disc);

  // ground
  const flat = (w, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), mat); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; scene.add(m); };
  flat(260, 260, lam("#2c3a4a"), 0, -.06, -20);
  flat(7.4, 124, lam("#fff", bricks(2.4, 40)), 0, 0, 14);
  [-1, 1].forEach(s => { flat(26, 124, lam("#7a6590", bricks(8.4, 40)), s * 16.7, -.01, 14); box(scene, .22, .1, 100, lam("#c9a0a0"), s * 3.62, .02, 16, 0); });

  // stalls on both sides
  const zs = [8.4, 4.2, 0, -4.2, -8.4, -12.6, -16.8, -21];
  zs.forEach((z, i) => { stall(scene, -1, z, STALLS[i % 6], lamps); stall(scene, 1, z, STALLS[(i + 3) % 6], lamps); });
  // one light per pair in the middle keeps the street warm but cheap
  lamps.forEach((l, i) => { l.userData.base = 11; l.userData.i = i; });
  const face = new THREE.PointLight("#ffc48a", 10, 9, 1.6); face.position.set(0, 3.6, -10.2); scene.add(face);

  // entrance gate
  const gate = new THREE.Group(); gate.position.z = 13; scene.add(gate);
  const redMat = lam("#fff", planks("#d9a441", 4));
  [-1, 1].forEach(s => { box(gate, .95, .5, .95, lam("#d9b38c"), s * 3.5, .25, 0); box(gate, .62, 4.6, .62, redMat, s * 3.5, 2.8, 0); [1.1, 2.9, 4.7].forEach(y => box(gate, .74, .15, .74, goldMat, s * 3.5, y, 0)); });
  box(gate, 8.2, .4, .8, redMat, 0, 5.1, 0);
  const gm = lam("#fff", sign("ផ្សាររាត្រី", 1400, 320, "#8f1d30", "#ffe08a", 178)); gm.emissive = new THREE.Color("#fff"); gm.emissiveMap = gm.map; gm.emissiveIntensity = .3;
  box(gate, 4.9, 1.12, .16, [redMat, redMat, redMat, redMat, gm, redMat], 0, 5.05, .52, .04);
  khmerRoof(gate, 9, 2.7, 2.2, 5.4, roofTiles(1.2, 2)); khmerRoof(gate, 5.4, 3, 2.6, 6.4, roofTiles(1.3, 1.8));
  const gl = new THREE.PointLight("#ffb45e", 11, 14, 1.4); gl.position.set(0, 3.4, 17.4); scene.add(gl);

  // pavilion at the end of the street
  const pav = new THREE.Group(); pav.position.z = -31; scene.add(pav);
  [[15, .4, 11], [13.6, .4, 9.8], [12.2, .4, 8.6]].forEach(([w, h, d], i) => box(pav, w, h, d, lam("#e0b58c"), 0, .2 + i * .4, 0));
  [-5, -3, -1, 1, 3, 5].forEach(x => [-3.4, 3.4].forEach(z => { round(pav, cyl(.24, .28, 4), lam("#fff0cf"), x, 3.2, z, .08); round(pav, cyl(.36, .3, .25), goldMat, x, 5.15, z, .05); }));
  box(pav, 10.6, 3.6, 4.6, lam("#ffe0a0", planks("#e3b25a", 8)), 0, 3, -.6);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(2, 2.9), glow("#ffc266", 1.5)); door.position.set(0, 2.65, 1.74); pav.add(door);
  khmerRoof(pav, 14.5, 4.4, 8.4, 5.3, roofTiles(3, 3)); khmerRoof(pav, 10, 4.6, 9.4, 6.9, roofTiles(3, 2.6)); khmerRoof(pav, 6, 4.4, 10.4, 8.8, roofTiles(3, 2.4));
  round(pav, cyl(.02, .55, 5, 12), goldMat, 0, 15.2, 0, 0);
  const pl = new THREE.PointLight("#ffab52", 34, 22, 1.5); pl.position.set(0, 4.4, -24.4); scene.add(pl);

  // houses behind the stalls
  for (let i = 0; i < 34; i++) {
    const s = i % 2 ? 1 : -1, far = i > 17, h = rnd(4, 9) * (far ? 1.6 : 1), w = rnd(4, 6.5);
    const col = pick(["#5b4a86", "#6a4a7e", "#4d5590", "#7a4f74", "#51508a"]);
    const wm = tex(256, 256, g => { g.fillStyle = col; g.fillRect(0, 0, 256, 256); for (let a = 0; a < 3; a++) for (let b = 0; b < 4; b++) { g.fillStyle = rnd() < .5 ? "#ffc56e" : "#2c2558"; g.fillRect(22 + a * 78, 18 + b * 62, 50, 36); g.strokeStyle = INK; g.lineWidth = 5; g.strokeRect(22 + a * 78, 18 + b * 62, 50, 36); } });
    const m = lam("#fff", wm); m.emissive = new THREE.Color("#fff"); m.emissiveMap = wm; m.emissiveIntensity = .42;
    const x = s * (far ? rnd(16, 34) : rnd(10.2, 12.5)), z = far ? rnd(-62, 4) : 10 - Math.floor(i / 2) * 5;
    box(scene, w, h, 4.6, m, x, h / 2, z, .05); box(scene, w + .5, .25, 5.1, lam("#3a2f60"), x, h + .1, z, .04);
  }
  // palm trees
  const leaf = new THREE.Shape(); leaf.moveTo(0, 0); leaf.quadraticCurveTo(.9, .42, 2.3, 0); leaf.quadraticCurveTo(.9, -.3, 0, 0);
  [[-8.2, 15], [8.4, 16.5], [-8.4, -23], [8.4, -24], [-9, -2], [9, -7], [-10.5, 20], [11, 22]].forEach(([x, z], n) => {
    const h = 6 + (n % 3), g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    round(g, cyl(.13, .24, h, 10), lam("#7b5464"), 0, h / 2, 0, .15);
    const crown = new THREE.Group(); crown.position.y = h; g.add(crown);
    for (let k = 0; k < 11; k++) { const geo = new THREE.ShapeGeometry(leaf, 14), p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, -.2 * p.getX(i) ** 2 + .35 * p.getX(i)); geo.rotateX(-Math.PI / 2); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: k % 2 ? "#2f8f6a" : "#257a62", side: THREE.DoubleSide })); m.rotation.y = k * 6.283 / 11; crown.add(m); }
    moves.push(t => { crown.rotation.z = .03 * Math.sin(t * 1.4 + n); });
  });

  // strings of coloured bulbs across the street
  const cols = ["#ffd27a", "#ff7a6b", "#7fd8ff", "#ffe9b0", "#9dff9a", "#ff9fe0"].map(c => new THREE.Color(c).multiplyScalar(1.35));
  const N = 13, rows = []; for (let z = 10.4; z >= -23.4; z -= 2.6) rows.push(z);
  const bulbs = new THREE.InstancedMesh(ball, new THREE.MeshBasicMaterial(), rows.length * N), M = new THREE.Matrix4();
  rows.forEach((z, r) => {
    const zig = r % 2 ? 1 : -1, at = u => V((u - .5) * 8.2, 4.5 - 1.0 * 4 * u * (1 - u), z + zig * (u - .5) * 1.6);
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(Array.from({ length: 12 }, (_, i) => at(i / 11))), 30, .013, 5), inkSolid));
    for (let k = 0; k < N; k++) bulbs.setColorAt(r * N + k, cols[(k + r * 2) % cols.length]);
    moves.push(t => { for (let k = 0; k < N; k++) { const p = at((k + .5) / N); M.makeScale(.055, .068, .055).setPosition(p.x, p.y - .08, p.z + .02 * Math.sin(t * 2 + k + r)); bulbs.setMatrixAt(r * N + k, M); } });
  });
  moves.push(() => { bulbs.instanceMatrix.needsUpdate = true; }); bulbs.frustumCulled = false; scene.add(bulbs);

  // paper lanterns
  const paper = c => { const m = tex(256, 128, g => { g.fillStyle = c; g.fillRect(0, 0, 256, 128); g.fillStyle = "rgba(80,10,20,.35)"; for (let i = 0; i < 16; i++) g.fillRect(i * 16, 0, 3, 128); }); return new THREE.MeshBasicMaterial({ map: m, color: new THREE.Color(1.25, 1.2, 1.15) }); };
  const lm = ["#ff5a4a", "#ffb53a", "#ff7fae", "#ff8b3a"].map(paper);
  [[-2.55, 6.6], [2.5, 5.2], [-2.6, 2.2], [2.55, .6], [-2.7, -2.2], [2.6, -4.6], [-2.9, 9.6], [2.8, 10.4], [-2.6, -19], [2.6, -19.5]].forEach(([x, z], n) => {
    const g = new THREE.Group(); g.position.set(x, 4.0, z); scene.add(g); const drop = .85 + .25 * (n % 3);
    box(g, .015, drop, .015, inkSolid, 0, -drop / 2, 0, 0);
    const b = new THREE.Mesh(ball, lm[n % 4]); b.scale.set(.3, .26, .3); b.position.y = -drop - .22; g.add(b);
    [.24, -.24].forEach(y => { const c = new THREE.Mesh(cyl(.12, .12, .06), goldMat); c.position.y = -drop - .22 + y; g.add(c); });
    box(g, .035, .28, .035, lm[1], 0, -drop - .64, 0, 0);
    moves.push(t => { g.rotation.z = .06 * Math.sin(t * 1.7 + n * 1.3); g.rotation.x = .04 * Math.sin(t * 1.3 + n); });
  });

  // steam from the noodle pots and smoke from the grills
  const puff = tex(64, 64, g => { const r = g.createRadialGradient(32, 32, 2, 32, 32, 31); r.addColorStop(0, "rgba(255,235,220,.55)"); r.addColorStop(1, "rgba(255,235,220,0)"); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
  zs.forEach((z, i) => [-1, 1].forEach(side => {
    if (!["noodle", "grill"].includes(STALLS[(side < 0 ? i : i + 3) % 6][1])) return;
    for (let k = 0; k < 7; k++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puff, transparent: true, depthWrite: false })); scene.add(s);
      moves.push(t => { const u = (t * .32 + k / 7 + i * .13) % 1; s.position.set(side * (4.15 - .9 * u), 1.6 + 1.5 * u, z + .5 * Math.sin(k * 2.4) + .16 * Math.sin(u * 7 + k)); s.scale.setScalar(.35 + .8 * u); s.material.opacity = .5 * Math.sin(Math.PI * u); });
    }
  }));

  const pool = tex(128, 128, g => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 63); r.addColorStop(0, "rgba(255,176,90,.62)"); r.addColorStop(1, "rgba(255,150,70,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
  zs.forEach((z, i) => [-1, 1].forEach(s => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.7), new THREE.MeshBasicMaterial({ map: pool, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .55 })); m.rotation.x = -Math.PI / 2; m.position.set(s * 2.6, .012, z); scene.add(m);
    const x = s * 3.3, pz = z + 2.1;
    if ((i + (s > 0 ? 1 : 0)) % 2) {
      round(scene, cyl(.24, .17, .36), lam("#c4623f"), x, .18, pz, .07);
      for (let k = 0; k < 9; k++) { const l = round(scene, ball, lam(k % 2 ? "#3fae6d" : "#2f8f62"), x + .17 * Math.cos(k * 2.4), .55 + .045 * k, pz + .17 * Math.sin(k * 2.4), .12); l.scale.set(.06, .24, .1); l.rotation.set(.5 * Math.sin(k * 2.4), k, -.6 * Math.cos(k * 2.4)); }
    } else {
      round(scene, cyl(.34, .25, .3), lam("#cf9550"), x, .15, pz, .06);
      const c = pick(["#ff9a2e", "#e8344a", "#8fd13f", "#f7e08a"]); for (let k = 0; k < 8; k++) round(scene, ball, lam(c), x + (k ? .18 * Math.cos(k * .9) : 0), k ? .33 : .42, pz + (k ? .18 * Math.sin(k * .9) : 0), .12).scale.setScalar(.11);
    }
  }));

  // plastic stools and tables in the street
  [[-2.7, -6.6, "#e2433f"], [2.75, -7.2, "#3c7fd6"], [2.8, 2.6, "#e2433f"], [-2.75, 4.4, "#3c7fd6"], [-2.8, -16, "#e2433f"], [2.8, -17.4, "#3c7fd6"]].forEach(([x, z, c]) => {
    const m = lam(c); [0, .55].forEach(o => { box(scene, .38, .06, .38, m, x, .46, z + o); [-1, 1].forEach(a => [-1, 1].forEach(b => box(scene, .05, .44, .05, m, x + a * .15, .22, z + o + b * .15, .01))); });
  });

  return { update(t) { moves.forEach(f => f(t)); lamps.forEach(l => { l.intensity = l.userData.base * (1 + .05 * Math.sin(t * 9 + l.userData.i * 2.1) * Math.sin(t * 3.3 + l.userData.i)); }); } };
}
