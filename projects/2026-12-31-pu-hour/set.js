// The upgraded festival square + Khmer arched canal bridge + volumetric stage spotlight + warm stall steam.
// x = right, y = up, z = towards camera (metres).
import * as THREE from "three";
import { Kit, V, panel, words, rng, WATER, paint, spotlightCone } from "./engine.js";
const { sin, cos, PI, max, min, floor } = Math;

// Flower ring shifted cleanly right (x=2.25) so its pole NEVER cuts across the stage banner or LED screen!
export const C = { desk: [-1.45, 3.05], ring: [2.25, -3.5], stage: [0, -12.2], top: 1.05, pole: [-4.25, 1.7], bridgeZ: 15.6 };
const SHIRT = (() => {
  const s = new THREE.Shape();
  [[-.16, .62], [-.42, .5], [-.36, .3], [-.24, .36], [-.25, 0], [.25, 0], [.24, .36], [.36, .3], [.42, .5], [.16, .62], [0, .55]].forEach(([x, y], i) => s[i ? "lineTo" : "moveTo"](x, y));
  s.closePath();
  return new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: false });
})();
const BRIGHT = ["#e8443f", "#f6b32f", "#2f9e6a", "#3a78d8", "#f07aa8", "#7d4fc0", "#f2762e", "#36b5b0"];

export function makeSet(world) {
  const { scene } = world, R = rng(23), all = new THREE.Group(); scene.add(all);
  const k = new Kit(), bulbs = [], halos = [], lights = [];
  const bulb = (x, y, z, r = .06, c = "#ffd58a", h = 1) => {
    const p = V(x, y, z); if (k.at) p.applyMatrix4(k.at);
    bulbs.push([p, r, c]); if (h) halos.push([p, r * 7.5 * h, c]);
  };
  const light = (x, y, z, c = "#ff9a4a", i = 7, d = 8.5) => {
    const p = V(x, y, z); if (k.at) p.applyMatrix4(k.at);
    const l = new THREE.PointLight(c, i, d, 1.45); l.position.copy(p); l.userData.i = i;
    scene.add(l); lights.push(l); return l;
  };
  const sign = (text, w, h, x, y, z, ry, bg, fg, edge = "#fff3d0", glow = .38) => {
    const m = panel(w, h, (g, W, H) => {
      g.fillStyle = bg; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(0,0,0,${R(.02, .07)})`; g.fillRect(R(0, W), R(0, H), R(20, 160), 3); }
      g.strokeStyle = edge; g.lineWidth = H * .045; g.strokeRect(H * .07, H * .07, W - H * .14, H - H * .14);
      words(g, text, W / 2, H / 2, H * .62, W * .86, fg);
    }, { px: 220, glow });
    const p = V(x, y, z), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0));
    if (k.at) { p.applyMatrix4(k.at); q.premultiply(new THREE.Quaternion().setFromRotationMatrix(k.at)); }
    m.position.copy(p); m.quaternion.copy(q); all.add(m); return m;
  };

  // ---------- ground, canal, stone embankment ----------
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(64, 48).rotateX(-PI / 2).translate(0, 0, -15.5), world.brickMat);
  ground.receiveShadow = true; all.add(ground); world.floor.skins.push(ground);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(96, 46).rotateX(-PI / 2).translate(0, WATER, 31.6), world.riverMat);
  all.add(water); world.water.skins.push(water);
  k.box("#8a6f78", [0, -.62, 8.72], [64, 1.24, .4], "brick");
  k.box("#b9a3a0", [0, .05, 8.6], [64, .14, .62], "plaster");
  for (let i = -9; i <= 9; i++) {
    const x = i * 2.2; if (Math.abs(x) < 1.6) continue;
    k.box("#a88f90", [x, .5, 8.6], [.24, .8, .24], "plaster");
    k.add(new THREE.ConeGeometry(.2, .3, 4), "#d9a24a", [x, 1.05, 8.6], [0, PI / 4, 0], 1, "gold");
    if (i % 2) bulb(x, .98, 8.36, .055);
  }
  for (const s of [-1, 1]) for (const y of [.4, .72]) k.box("#7b4b35", [s * 11, y, 8.6], [17.6, .08, .08], "wood");
  for (let i = 0; i < 5; i++) k.box("#9c868a", [0, -.12 - i * .22, 9.05 + i * .34], [3.0, .22, .36], "plaster");

  // ---------- Khmer curved roof builder ----------
  const roofShape = (w, h, t = .3) => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2, 0); s.quadraticCurveTo(-w * .2, h * .22, 0, h); s.quadraticCurveTo(w * .2, h * .22, w / 2, 0);
    s.lineTo(w / 2 - .16, -.04); s.quadraticCurveTo(w * .17, h * .12, 0, h - t); s.quadraticCurveTo(-w * .17, h * .12, -w / 2 + .16, -.04);
    s.closePath(); return s;
  };
  const gable = (w, h) => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2 + .1, 0); s.quadraticCurveTo(-w * .18, h * .16, 0, h - .16); s.quadraticCurveTo(w * .18, h * .16, w / 2 - .1, 0);
    s.closePath(); return s;
  };
  function roof(x, y, z, ry, w, d, h, c = "#e06a24") {
    k.move(x, y, z, ry, () => {
      const g = new THREE.ExtrudeGeometry(roofShape(w, h), { depth: d, bevelEnabled: false, curveSegments: 16 });
      g.translate(0, 0, -d / 2); k.add(g, c, [0, 0, 0], undefined, 1, "tile");
      for (const e of [-1, 1]) {
        const f = new THREE.ExtrudeGeometry(gable(w, h), { depth: .08, bevelEnabled: false, curveSegments: 14 });
        k.add(f, "#8c1a2c", [0, 0, e * (d / 2 - .2) - .04], undefined, 1, "wood");
        for (let i = 0; i < 5; i++) k.add(new THREE.TorusGeometry(.12 + i * .13, .022, 6, 16, PI), "#f1b53a", [0, h * .10, e * (d / 2 - .14)], undefined, [1, 1.35, 1], "gold");
        const pt = u => V((1 - u) ** 2 * w / 2 + 2 * u * (1 - u) * w * .2, 2 * u * (1 - u) * h * .22 + u * u * h + .05, e * d / 2);
        for (const s of [-1, 1]) {
          const p = [V(s * (w / 2 + .42), .55, e * d / 2), V(s * (w / 2 + .2), .16, e * d / 2)];
          for (let i = 0; i <= 10; i++) {
            const q = pt(i / 10); q.x *= s; p.push(q);
            if (i < 10) k.add(new THREE.ConeGeometry(.06, .24, 4), "#ffd25a", [q.x, q.y + .14, q.z], [0, 0, s * -.4], 1, "gold");
            if (i % 2 === 0) bulb(q.x, q.y - .16, q.z + e * .1, .042, "#ffdf9a", .65);
          }
          k.tube("#f1b53a", p, .075, "gold", 32);
        }
        k.tube("#f1b53a", [V(0, h - .1, e * d / 2), V(0, h + .4, e * (d / 2 + .18)), V(0, h + .85, e * (d / 2 + .02)), V(0, h + 1.4, e * (d / 2 + .34))], .06, "gold", 18);
      }
    });
  }

  // ---------- NEW: Iconic Khmer wooden canal bridge (reflected in the lotus water!) ----------
  {
    const bz = C.bridgeZ, span = 18.0, deckY = 1.65;
    // stone piers standing in the canal
    for (const sx of [-7.4, -2.9, 2.9, 7.4]) {
      k.box("#8a747c", [sx, (WATER + deckY) / 2, bz], [.72, deckY - WATER + .2, 2.5], "brick");
      k.box("#b8a1a2", [sx, deckY - .08, bz], [.88, .18, 2.75], "plaster");
    }
    // wooden deck planks + guardrails
    for (let i = 0; i < 48; i++) {
      const x = -span / 2 + .2 + i * (span / 48), arch = .38 * cos(x / span * PI);
      k.box("#9c5a34", [x, deckY + arch, bz], [.34, .09, 2.45], "wood");
    }
    for (const sz of [-1.12, 1.12]) {
      for (let i = -8; i <= 8; i++) {
        const x = i * 1.05, arch = .38 * cos(x / span * PI);
        const tall = Math.abs(i) % 4 === 0;
        k.box("#683622", [x, deckY + arch + (tall ? 1.45 : .48), bz + sz], [tall ? .16 : .10, tall ? 2.9 : .96, tall ? .16 : .10], "wood");
        if (tall) {
          k.box("#f1b53a", [x, deckY + arch + 2.86, bz + sz], [.22, .12, .22], "gold");
          bulb(x, deckY + arch + 2.62, bz + sz * 1.15, .07, "#ffe09a", 1.1);
        }
      }
      // curved handrail beams
      const pts1 = [], pts2 = [];
      for (let i = 0; i <= 16; i++) {
        const x = -span / 2 + i * span / 16, arch = .38 * cos(x / span * PI);
        pts1.push(V(x, deckY + arch + .92, bz + sz));
        pts2.push(V(x, deckY + arch + .46, bz + sz));
      }
      k.tube("#7c4328", pts1, .048, "wood", 24);
      k.tube("#7c4328", pts2, .036, "wood", 24);
    }
    // Khmer tiled bridge roof running along X (rotated PI/2 around Y!)
    roof(0, deckY + 3.05, bz, PI / 2, 3.6, span - .8, 1.45, "#e66f24");
    light(-4.5, deckY + 2.7, bz + 1.2, "#ffb366", 9, 10);
    light(0, deckY + 2.9, bz + 1.2, "#ffc178", 11, 11);
    light(4.5, deckY + 2.7, bz + 1.2, "#ffb366", 9, 10);
    // glowing hanging bridge lanterns
    for (let i = -3; i <= 3; i++) {
      const lx = i * 2.2, ly = deckY + 2.45 + .22 * cos(lx / span * PI);
      k.cyl("#1e1424", [lx, ly + .35, bz + 1.3], .008, .008, .5);
      k.ball(["#ff6b4a", "#ffc84a", "#ff77a8"][Math.abs(i) % 3], [lx, ly, bz + 1.3], .18, [1, .85, 1], "glow:.95");
      bulb(lx, ly, bz + 1.3, .055, "#ffdd99", .85);
    }
  }

  // ---------- market stalls ----------
  const post = (x, z, h, c = "#6b3a28") => k.box(c, [x, h / 2, z], [.13, h, .13], "wood");
  function stall(x, z, ry, W, name, kind, color, col2) {
    k.move(x, 0, z, ry, () => {
      const D = 2.3, n = Math.round(W / .24);
      k.box("#8c5a3c", [0, .09, -.1], [W, .18, D + .3], "wood");
      for (let i = 0; i < Math.round(D / .2); i++) k.box("#a8663c", [0, .2, -D / 2 + .1 + i * .2], [W - .04, .04, .185], "wood");
      for (let i = 0; i < n; i++) k.box(i % 5 ? "#8a7090" : "#9a7c94", [-W / 2 + (i + .5) * W / n, 1.5, -D / 2], [W / n - .012, 2.7, .05], "wood");
      for (const y of [.75, 1.75, 2.6]) k.box("#5a3a4a", [0, y, -D / 2 + .04], [W, .08, .05], "wood");
      for (const s of [-1, 1]) {
        for (let i = 0; i < 8; i++) k.box("#8f5136", [s * (W / 2 - .02), 1.5, -D / 2 + .15 + i * .24], [.05, 2.7, .225], "wood");
        post(s * W / 2, D / 2, 3, "#4d2f3d");
      }
      k.box("#4d2f3d", [0, 2.86, D / 2], [W + .2, .12, .12], "wood");
      k.box("#7a4a62", [0, 3.22, .15], [W + .35, .06, D + 1.0], "tin", [.13, 0, 0]);
      const m = Math.round(W / .3);
      for (let i = 0; i < m; i++) {
        const px = -W / 2 + (i + .5) * W / m;
        k.box(i % 2 ? color : "#f6e8d2", [px, 2.98, D / 2 + .52], [W / m, .05, .5], "cloth", [.42, 0, 0]);
        k.add(new THREE.CircleGeometry(W / m / 2, 10, PI, PI), i % 2 ? color : "#f6e8d2", [px, 2.88, D / 2 + .745], [0, 0, 0], [1, 1.25, 1], "cloth:two");
      }
      sign(name, W - .7, .5, 0, 3.42, D / 2 + .3, 0, col2, "#ffe9b0");
      k.box("#3d2636", [0, 3.42, D / 2 + .26], [W - .6, .6, .05], "wood");
      for (const s of [-.3, .3]) { k.cyl("#2a1a2a", [s * W, 2.62, D / 2 - .5], .01, .01, .5); bulb(s * W, 2.32, D / 2 - .5, .075); }
      light(0, 2.25, .3, "#ffb878", 5.8, 6.8);
      const top = .98, cz = D / 2 - .18;
      if (kind !== "shirts") {
        for (let i = 0; i < n; i++) k.box("#a55b36", [-W / 2 + (i + .5) * W / n, .56, cz + .3], [W / n - .012, .78, .05], "wood");
        k.box("#c8824a", [0, top, cz], [W - .1, .07, .85], "wood");
      }
      if (kind === "fruit") {
        const F = [["#f5a623", .075], ["#7fb93a", .08], ["#e2476f", .085], ["#ffd23c", .07], ["#c23b32", .07]];
        F.forEach(([c, r], j) => {
          const bx = -W / 2 + .38 + j * (W - .5) / 4.6;
          k.box("#8b5a30", [bx, top + .1, cz], [.5, .14, .66], "wood");
          for (let a = 0; a < 4; a++) for (let b = 0; b < 5; b++) k.ball(c, [bx - .17 + a * .115 + R(-.01, .01), top + .2 + .02 * ((a + b) % 2), cz - .24 + b * .12], r, [1, j === 0 ? 1.25 : 1, 1], "skinrough");
          for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) k.ball(c, [bx - .11 + a * .115, top + .32, cz - .12 + b * .12], r, 1, "skinrough");
        });
        for (let i = 0; i < 4; i++) for (let j = 0; j < 9; j++) k.add(new THREE.TorusGeometry(.13, .032, 6, 9, 1.7), j % 4 ? "#f7cf3a" : "#b9c43a", [-W * .36 + i * W * .24 + .03 * cos(j * 2.1), 2.35 - .055 * j, .25 + .07 * sin(j * 2.1)], [0, j * .72, .9], 1, "gloss");
      }
      if (kind === "shirts") {
        for (const [y, z] of [[2.42, -.55], [1.5, -.75]]) {
          k.cyl("#b9b6c4", [0, y, z], .018, .018, W - .2, "gloss", [0, 0, PI / 2]);
          for (let i = 0; i < 6; i++) {
            const px = -W / 2 + .38 + i * (W - .7) / 5, c = BRIGHT[(i * 3 + (y > 2 ? 1 : 4)) % 8];
            k.add(SHIRT, c, [px, y - .72, z], [0, R(-.25, .25), 0], [.95, 1, 1], "cloth");
            for (let q = 0; q < 3; q++) i % 2 ? k.box("#fff3d8", [px, y - .3 - q * .13, z + .052], [.42, .035, .02], "cloth") : k.ball("#fff3d8", [px - .12 + q * .12, y - .35 - .07 * (q % 2), z + .05], .028);
            k.tube("#6d6878", [V(px - .13, y - .12, z + .02), V(px, y - .04, z + .02), V(px + .13, y - .12, z + .02)], .008);
          }
        }
        k.box("#b0683c", [-W * .25, .62, .75], [1.2, .06, .7], "wood");
        for (const s of [-1, 1]) k.box("#8a4a2c", [-W * .25 + s * .52, .4, .75], [.07, .42, .6], "wood");
        for (let i = 0; i < 9; i++) k.box(BRIGHT[i % 8], [-W * .25 - .38 + (i % 3) * .38, .69 + floor(i / 3) * .075, .75], [.34, .07, .5], "cloth", [0, R(-.06, .06), 0]);
      }
      if (kind === "grill") {
        k.box("#3a333c", [-.3, top + .12, cz], [1.5, .2, .6], "gloss");
        k.box("#ff6a22", [-.3, top + .2, cz], [1.38, .06, .48], "glow:2.6");
        for (let i = 0; i < 11; i++) {
          const px = -.95 + i * .13;
          k.cyl("#d8b176", [px, top + .27, cz + .08], .008, .008, .78, "wood", [PI / 2, 0, 0]);
          for (let q = 0; q < 4; q++) k.ball(i % 3 === 2 ? "#f6c02e" : "#a8501f", [px, top + .29, cz - .22 + q * .13], .052, [1, .8, 1.2], "skinrough");
        }
        light(-.3, 1.5, cz, "#ff7a2c", 3.5, 3.5);
        for (let i = 0; i < 6; i++) {
          k.ball("#f7cb3d", [.85 + (i % 3) * .14, top + .1 + floor(i / 3) * .1, cz], .06, [1, 1, 3.2], "skinrough");
          k.ball("#6fae3f", [.85 + (i % 3) * .14, top + .1 + floor(i / 3) * .1, cz - .2], .062, [1, 1, 1.6]);
        }
        k.cyl("#c8ccd6", [1.35, top + .22, cz], .17, .15, .36, "gloss");
      }
      if (kind === "drinks") {
        for (let i = 0; i < 9; i++) {
          const px = -W / 2 + .4 + i * .15;
          k.cyl(["#ff5a3c", "#ffb02e", "#4fc26a", "#ff7fb0"][i % 4], [px, top + .16, cz + .2], .05, .055, .24, "gloss");
          k.cyl("#f4f0ea", [px, top + .32, cz + .2], .022, .03, .09, "gloss");
        }
        for (let i = 0; i < 10; i++) k.ball("#7fb04a", [.35 + (i % 4) * .27, top + .15 + floor(i / 4) * .22, cz - .05 + .1 * (i % 2)], .15, [1, .95, 1], "skinrough");
        k.box("#e8573f", [W * .3, .42, D / 2 + .55], [.95, .5, .6], "gloss");
        k.box("#f4f2f0", [W * .3, .7, D / 2 + .55], [.99, .09, .64], "gloss");
      }
      if (kind === "noodle") {
        for (const px of [-.8, .1]) {
          k.cyl("#c5c9d6", [px, top + .26, cz], .3, .27, .46, "gloss", undefined, 20);
          k.cyl("#e3e6ee", [px, top + .5, cz], .32, .32, .04, "gloss", undefined, 20);
        }
        for (let i = 0; i < 8; i++) k.cyl(i % 2 ? "#f7f3ea" : "#5a8fd8", [.75, top + .07 + i * .045, cz + .1], .15, .1, .06, "gloss");
        for (let i = 0; i < 5; i++) k.cyl(["#d8342c", "#7a3a1c", "#f2b632"][i % 3], [1.15 + (i % 3) * .11, top + .14, cz + .18 * (i % 2)], .035, .04, .2, "gloss");
      }
      if (kind === "lantern") {
        for (let i = 0; i < 15; i++) {
          const px = -W / 2 + .35 + (i % 5) * (W - .7) / 4, y = 2.3 - floor(i / 5) * .55, c = ["#ff5b3d", "#ffb52e", "#ff6f9c", "#6ec6ff", "#9be36a"][(i * 2) % 5];
          k.ball(c, [px, y, -.45 + .2 * (i % 2)], .2, [1, .85, 1], "glow:.95");
          k.cyl("#4a2030", [px, y + .18, -.45 + .2 * (i % 2)], .07, .07, .04);
          k.box("#ffcf4a", [px, y - .27, -.45 + .2 * (i % 2)], [.03, .2, .03]);
        }
      }
      for (let i = 0; i < 4; i++) {
        const px = -W / 2 + .35 + i * W / 4.4;
        k.box("#6f4457", [px, 2.0, -D / 2 + .2], [.62, .05, .26], "wood");
        for (let q = 0; q < 4; q++) R() > .4 ? k.cyl(BRIGHT[floor(R(0, 8))], [px - .22 + q * .15, 2.13, -D / 2 + .2], .045, .05, .2, "gloss") : k.box(BRIGHT[floor(R(0, 8))], [px - .22 + q * .15, 2.12, -D / 2 + .2], [.11, .18, .12]);
      }
    });
  }
  stall(-6.2, -.6, .62, 3.4, "អាវ ខោ មួក", "shirts", "#d8483f", "#1f4f74");
  stall(-7.0, -4.7, .95, 3.4, "ផ្លែឈើស្រស់", "fruit", "#2f9e6a", "#1c5a45");
  stall(-6.8, -8.7, .8, 3.2, "គោមឆ្នាំថ្មី", "lantern", "#7d4fc0", "#5c2a6a");
  stall(6.3, -.8, -.62, 3.4, "សាច់អាំង ពោតអាំង", "grill", "#f2a02e", "#8a2c22");
  stall(7.1, -4.9, -.95, 3.4, "គុយទាវ ទឹកតែក្ដៅ", "noodle", "#3a78d8", "#1f3f7c");
  stall(6.9, -8.9, -.8, 3.2, "ទឹកដូង ទឹកអំពៅ", "drinks", "#e2476f", "#1c5a45");

  // ---------- shop houses behind ----------
  function house(x, z, ry, W, floors, wall, trim) {
    k.move(x, 0, z, ry, () => {
      const H = floors * 2.9 + .5; k.box(wall, [0, H / 2, -2.5], [W, H, 5], "plaster");
      const n = max(2, Math.round(W / 1.55));
      for (let f = 0; f < floors; f++) {
        const y = f * 2.9 + 1.75; k.box(trim, [0, f * 2.9 + 3.05, .08], [W + .16, .2, .36], "plaster");
        for (let i = 0; i < n; i++) {
          const px = -W / 2 + (i + .5) * W / n, lit = R() > .40;
          k.box(trim, [px, y, .04], [.98, 1.62, .12], "plaster");
          k.box(lit ? "#ffbd60" : "#2a2a5e", [px, y, .09], [.78, 1.42, .06], lit ? "glow:.82" : "gloss");
          for (const s of [-1, 1]) {
            k.box("#3f6f78", [px + s * .6, y, .14], [.42, 1.46, .05], "wood", [0, s * -.35, 0]);
            for (let q = 0; q < 7; q++) k.box("#2f5560", [px + s * .6, y - .55 + q * .18, .18], [.34, .035, .04], "wood", [0, s * -.35, 0]);
          }
          k.box("#5a3040", [px, y, .13], [.05, 1.42, .04], "wood");
          k.box("#5a3040", [px, y + .2, .13], [.78, .05, .04], "wood");
          if (f && R() > .45) {
            k.box(trim, [px, y - .86, .5], [1.35, .1, .9], "plaster");
            for (let q = 0; q < 8; q++) k.box("#2c2438", [px - .6 + q * .17, y - .5, .92], [.03, .66, .03]);
            k.box("#2c2438", [px, y - .16, .92], [1.3, .05, .05]);
            if (R() > .4) for (let q = 0; q < 3; q++) {
              k.cyl("#b5552f", [px - .4 + q * .4, y - .7, .7], .11, .08, .2, "skinrough");
              k.ball("#3f8f4a", [px - .4 + q * .4, y - .48, .7], .17, 1, "leaf");
            }
          } else if (R() > .55) {
            k.box("#d9d6de", [px + .1, y - 1.02, .3], [.72, .46, .36], "gloss");
            k.cyl("#6a6676", [px, y - 1.02, .49], .17, .17, .03, "plain", [PI / 2, 0, 0]);
          }
        }
      }
      k.box(trim, [0, H + .1, -2.5], [W + .3, .24, 5.3], "plaster");
      for (let i = 0; i < W / .5; i++) k.box(trim, [-W / 2 + .25 + i * .5, H + .5, .02], [.13, .56, .13], "plaster");
      k.box(trim, [0, H + .8, .02], [W, .1, .2], "plaster");
      if (R() > .3) {
        k.cyl("#8f9ab0", [W * .2, H + 1.4, -2], .6, .6, 1.2, "gloss", undefined, 18);
        for (const s of [-1, 1]) for (const q of [-1, 1]) k.box("#4a4456", [W * .2 + s * .4, H + .5, -2 + q * .4], [.07, .8, .07]);
      }
      k.cyl("#3a3448", [-W * .3, H + 1.6, -1], .02, .025, 2.4);
      for (let q = 0; q < 4; q++) k.box("#3a3448", [-W * .3, H + 1.7 + q * .28, -1], [.9 - q * .16, .03, .03]);
    });
  }
  house(-13.8, -7, .95, 7, 3, "#c98a72", "#f0d3ae");
  house(-11.7, -15.5, .5, 7.5, 2, "#d8a65a", "#f7e3b5");
  house(-14.4, 1.4, 1.15, 6.5, 2, "#8f7fc0", "#d8cdf2");
  house(14.0, -7.4, -.95, 7, 2, "#7fae9a", "#dcefd8");
  house(12.0, -15.8, -.5, 7.5, 3, "#c77f8a", "#f4d6d0");
  house(14.6, 1.0, -1.15, 6.5, 3, "#d79a5e", "#f6dfb6");
  house(-4.4, -23, .1, 8, 3, "#a97fae", "#e6cfe8");
  house(5, -23.5, -.1, 8.5, 2, "#c9905e", "#f2dcb8");

  // ---------- festival stage ----------
  {
    const [sx, sz] = C.stage, T = C.top, W = 9.6;
    k.box("#7a2430", [sx, T / 2, sz - .3], [W, T, 4.8], "wood");
    for (let i = 0; i < 24; i++) k.box("#b5643a", [sx, T + .02, sz - 2.6 + i * .2], [W + .1, .05, .188], "wood");
    k.box("#f1b53a", [sx, T - .06, sz + 2.14], [W + .16, .16, .08], "gold");
    for (let i = 0; i < 9; i++) {
      const px = sx - W / 2 + .54 + i * 1.065;
      for (let q = 0; q < 4; q++) k.add(new THREE.TorusGeometry(.5 - q * .1, .075, 6, 18, PI), ["#f3b53a", "#fff0d0", "#e2476f", "#f3b53a"][q], [px, .92, sz + 2.17], [0, 0, PI], [1, 1.05 - q * .05, .5], "cloth");
      k.ball("#e2476f", [px - .52, .9, sz + 2.2], .1, 1, "cloth");
      k.box("#f3b53a", [px - .52, .66, sz + 2.2], [.09, .4, .04], "cloth");
    }
    for (let i = 0; i < 3; i++) k.box("#8a3c2c", [sx + 3.5, .86 - i * .3, sz + 2.35 + i * .32], [1.5, .1, .36], "wood");
    for (const x of [-W / 2 + .3, W / 2 - .3]) for (const z of [1.8, -2.3]) {
      k.cyl("#b0242f", [sx + x, T + 2, sz + z], .14, .16, 3.9, "gloss");
      for (const y of [.16, .5, 3.85]) k.cyl("#f1b53a", [sx + x, T + y, sz + z], .22, .24, .14, "gold");
      for (let q = 0; q < 6; q++) k.add(new THREE.TorusGeometry(.155, .018, 5, 16), "#f1b53a", [sx + x, T + .9 + q * .45, sz + z], [PI / 2, 0, 0], 1, "gold");
    }
    roof(sx, T + 4, sz - .2, 0, W + 1.6, 5.4, 2.3);
    roof(sx, T + 5.25, sz - .2, 0, W * .62, 5.9, 2.4, "#ec8a2e");
    k.cyl("#f1b53a", [sx, T + 8.6, sz], .02, .3, 2, "gold");
    for (const s of [-1, 1]) {
      for (let i = 0; i < 3; i++) {
        k.box("#262030", [sx + s * (W / 2 + .95), .52 + i * .98, sz + 1.5], [1.05, .94, .8], "plain");
        for (const r of [.34, .2]) k.cyl(r > .3 ? "#4a4456" : "#15111c", [sx + s * (W / 2 + .95), .52 + i * .98, sz + 1.92], r, r, .05 + (r < .3 ? .04 : 0), "gloss", [PI / 2, 0, 0], 20);
      }
    }
    for (let i = 0; i < 34; i++) k.cyl(i % 2 ? "#2c2f7e" : "#383c96", [sx - W / 2 + .55 + i * .26, T + 2, sz - 2.35], .15, .16, 3.9, "cloth");
    for (const [x, h] of [[-1.6, 1.2], [-.85, 1.75], [0, 2.5], [.85, 1.75], [1.6, 1.2]]) {
      for (let q = 0; q < 6; q++) k.cyl("#f0b03c", [sx + x, T + .3 + q * h / 6.4, sz - 2.05], .30 * (1 - q * .15), .36 * (1 - q * .14), h / 6, "gold", undefined, 8);
    }
    light(sx - 2.6, T + 3.2, sz + 1.2, "#ffb366", 12, 10);
    light(sx + 2.6, T + 3.2, sz + 1.2, "#ff9e6e", 12, 10);
    sign("សួស្តីឆ្នាំថ្មី ២០២៧", 6.6, 1.15, sx, T + 4.02, sz + 2.62, 0, "#b01c2c", "#ffe58c", "#ffd768", .46);
  }
  // Wide glowing LED marquee screen on the stage (balanced glow so Khmer text never blooms out!)
  const screen = panel(4.2, 1.24, () => {}, { px: 220, glow: .68, x: 0, y: C.top + 2.86, z: C.stage[1] + 2.22 });
  all.add(screen);
  k.box("#f1b53a", [0, C.top + 2.86, C.stage[1] + 2.15], [4.42, 1.42, .08], "gold");

  // Volumetric golden spotlight cone positioned cleanly BEHIND stage front center as a halo!
  const spotCone = spotlightCone(1.75, 4.8, "#ffe296");
  spotCone.position.set(0, C.top + 4.5, C.stage[1] + 1.05);
  all.add(spotCone);
  const spotLight = new THREE.SpotLight("#ffe08e", 0, 16, .48, .75, 1.2);
  spotLight.position.set(0, C.top + 5.2, C.stage[1] + 2.6);
  spotLight.target.position.set(0, C.top + .6, C.stage[1] + 1.65);
  scene.add(spotLight, spotLight.target);

  // ---------- flower table & pole (shifted cleanly to C.ring = [2.25, -3.5]) ----------
  {
    const [x, z] = C.ring;
    k.cyl("#a9793f", [x, 3.4, z], .05, .09, 6.8, "wood", undefined, 10);
    for (let i = 0; i < 9; i++) k.cyl("#6b4526", [x, .9 + i * .7, z], .1, .1, .05, "wood", undefined, 10);
    k.cyl("#b3282d", [x, .45, z], .8, .9, .85, "cloth", undefined, 26);
    k.cyl("#f1b53a", [x, .9, z], .86, .86, .06, "gold", undefined, 26);
    for (let i = 0; i < 18; i++) {
      const a = i * PI / 9;
      k.add(new THREE.ConeGeometry(.13, .36, 4), "#f3c14b", [x + .88 * cos(a), .66, z + .88 * sin(a)], [PI, -a, 0], [1, 1, .4], "gold");
    }
    for (let j = 0; j < 5; j++) for (let i = 0; i < 16 - j * 3; i++) {
      const n = 16 - j * 3, a = i * 2 * PI / n + j;
      k.ball(["#ff8fb8", "#ffd34d", "#fff4ec", "#ff6b5e"][(i + j) % 4], [x + (.64 - j * .13) * cos(a), 1.0 + j * .15, z + (.64 - j * .13) * sin(a)], .095, [1, .8, 1], "skinrough");
    }
  }

  // ---------- horn loudspeakers ----------
  const horns = [];
  {
    const [x, z] = C.pole;
    k.cyl("#7a5a48", [x, 2.7, z], .07, .11, 5.4, "wood", undefined, 10);
    k.box("#5a3a34", [x, 4.7, z], [1.1, .08, .08], "wood");
    [[-.55, 4.95, -.75], [.55, 4.95, .75], [0, 5.62, .05]].forEach(([dx, y, a]) => {
      const g = new THREE.LatheGeometry([[.05, 0], [.07, .16], [.13, .32], [.28, .46], [.40, .52], [.42, .55]].map(p => new THREE.Vector2(...p)), 24);
      g.rotateX(PI / 2);
      k.add(g, "#c9ccd8", [x + dx, y, z], [0, a, 0], 1, "gloss:two");
      k.cyl("#5b6076", [x + dx - .1 * sin(a), y, z - .1 * cos(a)], .13, .13, .22, "gloss", [PI / 2, a, 0]);
      horns.push(V(x + dx + .5 * sin(a), y, z + .5 * cos(a)));
    });
    k.tube("#1c1626", [V(x, 4.6, z), V(x + .08, 2, z + .08), V(x + .25, .04, z + .3), V(-2.5, .03, 2.7), V(-2.35, .4, 2.95)], .016, "plain", 36);
  }

  // ---------- Songha's sound table (cleanly routed cable, no floor clutter) ----------
  const desk = new Kit();
  {
    const [x, z] = C.desk; desk.at = new THREE.Matrix4().makeTranslation(x, 0, z);
    const d = desk;
    for (let i = 0; i < 5; i++) d.box("#b8703e", [0, .86, -.34 + i * .17], [2.1, .06, .162], "wood");
    for (const s of [-1, 1]) for (const q of [-1, 1]) d.box("#7d4428", [s * .95, .42, q * .33], [.09, .84, .09], "wood");
    d.box("#7d4428", [0, .7, .36], [1.9, .13, .05], "wood");
    d.add(new THREE.PlaneGeometry(1.86, .58, 24, 1), "#c4303d", [0, .52, .42], undefined, 1, "stripe:two");
    d.box("#2b2a3a", [-.62, .95, .02], [.72, .13, .5], "gloss", [.12, 0, 0]);
    for (let i = 0; i < 7; i++) {
      d.box("#0e0d16", [-.90 + i * .095, 1.026, .08], [.02, .012, .26], "plain", [.12, 0, 0]);
      d.box(BRIGHT[i % 8], [-.90 + i * .095, 1.04, .02 + .12 * R()], [.05, .035, .05], "gloss", [.12, 0, 0]);
      for (let q = 0; q < 2; q++) d.cyl(["#f2762e", "#e8e4ee"][q], [-.90 + i * .095, 1.045, -.11 - q * .07], .018, .02, .03, "gloss");
    }
    for (let i = 0; i < 2; i++) {
      d.box("#34303f", [.92, .16 + i * .3, -.05], [.6, .28, .5], "gloss");
      for (let q = 0; q < 6; q++) d.box(q < 4 ? "#6bff8f" : "#ffcf3c", [.72 + q * .07, .16 + i * .3, .21], [.04, .05, .02], "glow:1.6");
    }
    d.cyl("#7a3f22", [.80, .985, .15], .07, .055, .17, "gloss");
    d.cyl("#e8443f", [.82, 1.13, .15], .008, .008, .2, "plain", [0, 0, -.2]);
    d.build(all);
  }
  const mic = new THREE.Group();
  {
    const m = new Kit();
    m.cyl("#2a2734", [0, .02, 0], .11, .13, .04, "gloss", undefined, 20);
    m.tube("#4a4658", [V(0, .03, 0), V(0, .22, -.02), V(-.05, .36, -.06), V(-.10, .44, -.12)], .014, "gloss");
    m.cyl("#3a3646", [-.13, .47, -.16], .036, .026, .16, "gloss", [-.85, .6, 0]);
    m.ball("#8d8a9c", [-.18, .525, -.225], .062, 1, "gloss");
    m.build(mic); mic.position.set(C.desk[0] - .42, .89, C.desk[1] + .28); all.add(mic);
  }
  const redMat = new THREE.MeshStandardMaterial({ color: "#5a1018", emissive: "#ff2a22", emissiveIntensity: 0, roughness: .4 });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.055, .014, 8, 24), redMat);
  ring.position.set(-.15, .50, -.19); ring.rotation.set(-.85 + PI / 2, .6, 0, "YXZ"); mic.add(ring);
  const redLight = new THREE.PointLight("#ff2a20", 0, 2.2, 1.6);
  redLight.position.set(C.desk[0] - .2, 1.45, C.desk[1] + .45); scene.add(redLight); lights.push(redLight); redLight.userData.i = 0;

  // ---------- trees, palms, tables, stools ----------
  const leafGeo = new THREE.PlaneGeometry(.30, .17); leafGeo.translate(.12, 0, 0);
  {
    const n = 4, a = new Float32Array(n * 3), b = new Float32Array(n * 3), c = new Float32Array(n), d = new Float32Array(n * 3).fill(1);
    leafGeo.setAttribute("lp", new THREE.BufferAttribute(a, 3)); leafGeo.setAttribute("hs", new THREE.BufferAttribute(b, 3));
    leafGeo.setAttribute("pid", new THREE.BufferAttribute(c, 1)); leafGeo.setAttribute("color", new THREE.BufferAttribute(d, 3));
  }
  const leaves = [];
  const tree = (x, z, h, s) => {
    k.tube("#5f3c30", [V(x, 0, z), V(x + .12, h * .4, z), V(x - .1, h * .75, z + .1), V(x, h, z)], .15 * s, "wood", 14);
    for (let b = 0; b < 8; b++) {
      const a = b * 2.4, r = s * R(.5, 1.25), cx = x + r * cos(a), cy = h + s * R(-.2, 1.15), cz = z + r * sin(a), q = s * R(.62, .95);
      k.tube("#5f3c30", [V(x, h * .72, z), V((x + cx) / 2, h * .95, (z + cz) / 2), V(cx, cy, cz)], .05 * s, "wood", 8);
      k.ball(["#24603a", "#2c7040", "#1f5638"][b % 3], [cx, cy, cz], q, [1, .78, 1], "leaf");
      for (let i = 0; i < 95; i++) {
        const u = R(-1, 1), w = R(0, 2 * PI), e = Math.sqrt(1 - u * u);
        leaves.push([cx + q * e * cos(w), cy + q * .78 * u, cz + q * e * sin(w), R(0, 6.3), R(-1, 1), R(-1, 1), R(.8, 1.5) * s ** .3, b]);
      }
    }
  };
  tree(-9.6, 3.6, 4.2, 1.35); tree(9.8, 3.9, 3.8, 1.3); tree(-9.4, -12.5, 5, 1.5); tree(9.5, -13, 5, 1.6); tree(-1, -20, 7, 1.6);
  const palm = (x, z, h) => {
    const tip = V(x + .7, h, z);
    k.tube("#7a5a48", [V(x, 0, z), V(x + .15, h * .5, z), tip], .13, "wood", 20);
    for (let i = 0; i < 11; i++) {
      const a = i * 2 * PI / 11, at = u => V(tip.x + cos(a) * 2.3 * u, tip.y + .9 * u - 1.9 * u * u, tip.z + sin(a) * 2.3 * u);
      k.tube("#3f7a3c", [at(0), at(.35), at(.7), at(1)], .025, "plain", 10);
      for (let j = 2; j < 15; j++) for (const s of [-1, 1]) {
        const p = at(j / 15);
        k.add(new THREE.PlaneGeometry(.075, .62 * (1.1 - j / 17)).translate(0, -.26, 0), j % 2 ? "#2f7a40" : "#3a8c48", [p.x, p.y, p.z], [s * .9, -a, 0], 1, "leaf:two");
      }
    }
    for (let i = 0; i < 5; i++) k.ball("#7f9a3a", [tip.x + .2 * cos(i * 1.3), tip.y - .2, tip.z + .2 * sin(i * 1.3)], .14, 1, "skinrough");
  };
  palm(-11.4, 6.2, 6.6); palm(11.6, 6.4, 7.2); palm(-10.1, -18, 8.5); palm(10.8, -19, 9);

  const stool = (x, z, c = "#2f7fc8", r = 0) => k.move(x, 0, z, r, () => {
    k.box(c, [0, .44, 0], [.36, .05, .36], "gloss");
    k.box("#174c84", [0, .468, 0], [.1, .012, .04]);
    for (const a of [-1, 1]) for (const b of [-1, 1]) k.box(c, [a * .15, .22, b * .15], [.06, .44, .06], "gloss", [b * -.1, 0, a * .1]);
    for (const a of [-1, 1]) k.box(c, [0, .16, a * .17], [.3, .04, .03], "gloss");
  });
  const table = (x, z, r) => {
    k.move(x, 0, z, r, () => {
      k.box("#d9dde8", [0, .72, 0], [1.1, .05, .7], "gloss");
      for (const a of [-1, 1]) for (const b of [-1, 1]) k.box("#8d93a8", [a * .47, .36, b * .28], [.04, .72, .04], "gloss");
      for (let i = 0; i < 3; i++) {
        k.cyl(["#f7f3ea", "#5a8fd8", "#f7f3ea"][i], [-.32 + i * .3, .78, .08 * (i % 2)], .12, .07, .07, "gloss");
        k.ball("#e8b25a", [-.32 + i * .3, .80, .08 * (i % 2)], .09, [1, .4, 1], "skinrough");
      }
      k.cyl("#4fc26a", [.42, .85, -.15], .03, .035, .2, "gloss");
    });
    stool(x - .75, z + .1); stool(x + .75, z - .05, "#e2476f"); stool(x + .1, z + .62, "#2f7fc8", .4);
  };
  table(4.7, 1.5, .25); table(5.0, -7.2, -.2); table(-4.7, -7.0, .3); stool(-3.6, 1.0); stool(3.4, 2.8, "#e2476f", .5);
  for (const [x, z, c] of [[-4.1, -2.4, "#b5552f"], [4.5, -2.9, "#b5552f"], [-4.0, -9.2, "#3a5fa8"], [4.0, -9.0, "#3a5fa8"]]) {
    k.cyl(c, [x, .25, z], .28, .2, .5, "skinrough", undefined, 18);
    k.ball("#3f8f4a", [x, .72, z], .34, 1, "leaf");
    for (let i = 0; i < 9; i++) k.ball(["#ff8fb8", "#ffd34d"][i % 2], [x + .3 * cos(i * 2.4), .72 + .24 * sin(i * 1.7), z + .3 * sin(i * 2.4)], .05);
  }
  for (const [x, z] of [[-4.0, -.2], [4.25, .1]]) for (let i = 0; i < 4; i++) k.move(x + .1 * (i % 2), .16 + .3 * floor(i / 1.4) * .75, z + .3 * (i % 2), R(-.2, .2), () => {
    k.box("#c9803e", [0, 0, 0], [.5, .26, .36], "wood");
    for (const q of [-.06, .06]) k.box("#8f5428", [0, q, .185], [.46, .03, .02], "wood");
  });

  // ---------- bunting, string lights, hanging lanterns ----------
  const string = (a, b, sag, gap, what) => {
    const n = max(3, Math.round(a.distanceTo(b) / gap)), at = u => V(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u - sag * 4 * u * (1 - u), a.z + (b.z - a.z) * u);
    k.tube("#17111f", Array.from({ length: 13 }, (_, i) => at(i / 12)), .011, "plain", 26);
    for (let i = 1; i < n; i++) {
      const p = at(i / n), ry = Math.atan2(-(b.z - a.z), b.x - a.x);
      if (what === "flag") {
        const s = new THREE.Shape(); s.moveTo(-.15, 0); s.lineTo(.15, 0); s.lineTo(0, -.36);
        k.add(new THREE.ShapeGeometry(s), BRIGHT[i % 6], [p.x, p.y, p.z], [R(-.2, .2), ry, 0], 1, "cloth:two");
      } else bulb(p.x, p.y - .07, p.z, .055, ["#ffd58a", "#ffd58a", "#ff9fbf", "#ffe7b8", "#9fd4ff"][i % 5]);
    }
  };
  const top = V(C.ring[0], 6.7, C.ring[1]);
  for (const [x, y, z] of [[-6.3, 3.7, 1], [-5.9, 3.7, -3.2], [-5.7, 3.7, -7], [6.3, 3.7, 1], [6.1, 3.7, -3.4], [5.9, 3.7, -7.2], [-3.6, 5.2, -9.7], [3.6, 5.2, -9.7]]) string(top, V(x, y, z), .7, .5);
  string(V(-4.25, 5.2, 1.7), V(6.3, 4.4, 2.2), .8, .5);
  string(V(-4.25, 5.2, 1.7), top, .6, .45);
  string(V(-6.1, 3.65, -1.8), V(6.1, 3.65, -1.8), .34, .42, "flag");
  string(V(-5.9, 4.35, -6.2), V(5.9, 4.35, -6.2), .30, .42, "flag");
  string(V(-9.6, 4.2, 5.2), V(-4.25, 5.0, 1.7), .5, .45);
  string(V(9.8, 4.2, 5.2), V(6.3, 4.4, 2.2), .4, .45);
  // bridge festival flags
  string(V(-8.2, 4.3, C.bridgeZ + 1.15), V(8.2, 4.3, C.bridgeZ + 1.15), .35, .52, "flag");
  for (let i = 0; i < 10; i++) {
    const x = i < 5 ? -5.2 : 5.2, z = .6 - (i % 5) * 1.9, y = 3.0, c = ["#ff5b3d", "#ffb52e", "#ff6f9c"][i % 3];
    k.cyl("#1a1220", [x, y + .5, z], .008, .008, .7);
    k.ball(c, [x, y, z], .23, [1, .84, 1], "glow:.85");
    for (let q = 0; q < 6; q++) k.add(new THREE.TorusGeometry(.232, .008, 4, 18), "#a82c20", [x, y, z], [0, q * PI / 6, 0], [1, .84, 1]);
    k.cyl("#4a2030", [x, y + .2, z], .08, .08, .05); k.cyl("#4a2030", [x, y - .2, z], .08, .08, .05);
    k.box("#ffcf4a", [x, y - .35, z], [.03, .24, .03]);
  }
  k.build(all);

  // ---------- floating lotus lamps across the canal & foreground ----------
  const lotus = new THREE.Group();
  {
    const L = new Kit();
    for (let r = 0; r < 3; r++) for (let i = 0; i < 8; i++) {
      const a = i * PI / 4 + r * .4;
      L.add(new THREE.SphereGeometry(.13, 8, 6), ["#e2437c", "#ff6fa6", "#ff9cc4"][r], [(.26 - r * .07) * cos(a), .1 + r * .05, (.26 - r * .07) * sin(a)], [0, -a, .75 + r * .25], [.42, 1.35, .75], "gloss");
    }
    L.cyl("#2f8f55", [0, .01, 0], .42, .4, .03, "leaf", undefined, 18);
    L.cyl("#fff0c8", [0, .26, 0], .025, .025, .18);
    const G = L.build(new THREE.Group());
    const list = [];
    for (let i = 0; i < 42; i++) list.push([R(-12, 12), R(10.2, 29), R(.75, 1.35), R(0, 6)]);
    // hero foreground lotus lamps in front of the bridge!
    list.push([1.8, 19.8, 1.45, 1], [-1.9, 21.4, 1.35, 2], [.4, 23.0, 1.5, .5], [-3.2, 18.2, 1.25, 3]);
    lotus.userData.list = list;
    for (const [x, z, s, a] of list) {
      const c = G.clone(); c.position.set(x, WATER + .02, z); c.rotation.y = a; c.scale.setScalar(s);
      lotus.add(c);
      halos.push([V(x, WATER + .44 * s, z), .52, "#ffb35c"]);
      bulbs.push([V(x, WATER + .40 * s, z), .038, "#ffcf80"]);
    }
    all.add(lotus);
  }

  // ---------- warm stall cooking steam & floating golden dust motes ----------
  const disc = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    q.addColorStop(0, "rgba(255,255,255,.92)"); q.addColorStop(.26, "rgba(255,255,255,.30)"); q.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = q; g.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(c);
  })();
  const steamGeo = new THREE.BufferGeometry();
  const sPos = [], sPhase = [];
  for (const [sx, sz] of [[5.6, -.9], [6.4, -4.9]]) for (let i = 0; i < 16; i++) { sPos.push(sx + R(-.4, .4), 1.35, sz + R(-.4, .4)); sPhase.push(R(0, 1)); }
  steamGeo.setAttribute("position", new THREE.Float32BufferAttribute(sPos, 3));
  steamGeo.setAttribute("phase", new THREE.Float32BufferAttribute(sPhase, 1));
  const steamMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { T: { value: 0 }, map: { value: disc } },
    vertexShader: `attribute float phase; uniform float T; varying float a; void main(){ float u=fract(T*.28+phase); vec3 p=position+vec3(sin(u*6.28+phase*9.)*.16,u*1.7,cos(u*4.+phase*7.)*.12); a=sin(u*3.14159)*.18; vec4 q=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; gl_PointSize=(.45+u*.85)*projectionMatrix[1][1]*960./-q.z; }`,
    fragmentShader: `uniform sampler2D map; varying float a; void main(){ gl_FragColor=vec4(vec3(1.,.86,.68)*texture2D(map,gl_PointCoord).a*a,1.); }`,
  });
  const steam = new THREE.Points(steamGeo, steamMat); steam.layers.set(1); steam.frustumCulled = false; all.add(steam);

  // ---------- instanced bulbs, halos, leaves ----------
  const bm = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial(), bulbs.length), m4 = new THREE.Matrix4(), col = new THREE.Color();
  bm.layers.set(1); bm.frustumCulled = false;
  bulbs.forEach(([p, r], i) => { m4.makeScale(r, r * 1.25, r).setPosition(p); bm.setMatrixAt(i, m4); });
  all.add(bm);

  const hp = new THREE.BufferGeometry();
  hp.setAttribute("position", new THREE.Float32BufferAttribute(halos.flatMap(([p]) => [p.x, p.y, p.z]), 3));
  hp.setAttribute("size", new THREE.Float32BufferAttribute(halos.map(h => h[1]), 1));
  hp.setAttribute("tint", new THREE.Float32BufferAttribute(halos.flatMap(h => { const c = new THREE.Color(h[2]); return [c.r, c.g, c.b]; }), 3));
  hp.setAttribute("on", new THREE.Float32BufferAttribute(halos.map(() => 1), 1));
  const hm = new THREE.Points(hp, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: 2,
    uniforms: { map: { value: disc }, k: { value: .54 } },
    vertexShader: "attribute float size,on;attribute vec3 tint;varying vec3 c;void main(){c=tint*on;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=size*projectionMatrix[1][1]*960./-p.z;}",
    fragmentShader: "uniform sampler2D map;uniform float k;varying vec3 c;void main(){gl_FragColor=vec4(c*texture2D(map,gl_PointCoord).a*k,1.);}",
  }));
  hm.layers.set(1); hm.frustumCulled = false; all.add(hm);

  const lf = new THREE.InstancedMesh(leafGeo, paint("leaf", { two: true }), leaves.length), q4 = new THREE.Quaternion(), G3 = ["#2f7a42", "#3b8f4c", "#286b3c", "#58a050"].map(c => new THREE.Color(c));
  lf.castShadow = false; lf.receiveShadow = true; lf.frustumCulled = false;
  leaves.forEach(([x, y, z, a, b, c, s, i], n) => {
    m4.compose(V(x, y, z), q4.setFromEuler(new THREE.Euler(b, a, c)), V(s, s, s));
    lf.setMatrixAt(n, m4); lf.setColorAt(n, G3[(n + i) % 4]);
  });
  lf.layers.set(1); all.add(lf);

  const on1 = hp.attributes.on;
  return {
    all, screen, horns, mic, lights, lotus, spotCone, spotLight,
    update(t, { red = 0, spot = 0, off = () => 0 } = {}) {
      steamMat.uniforms.T.value = t;
      bulbs.forEach(([p, r, c], i) => {
        const o = 1 - off(p), f = .92 + .08 * sin(t * 3.1 + i * 1.7);
        bm.setColorAt(i, col.set(c).multiplyScalar(.14 + 3.5 * o * f));
      });
      bm.instanceColor.needsUpdate = true;
      halos.forEach(([p], i) => on1.setX(i, 1 - off(p)));
      on1.needsUpdate = true;
      lights.forEach(l => {
        if (l !== redLight) l.intensity = l.userData.i * (1 - off(l.position)) * (.97 + .03 * sin(t * 9 + l.position.x));
      });
      redMat.emissiveIntensity = .05 + red * (2.6 + 1.2 * sin(t * 7));
      redLight.intensity = red * (1.6 + .5 * sin(t * 7));
      spotCone.material.uniforms.k.value = spot;
      spotLight.intensity = spot * 16;
      lotus.children.forEach((c, i) => {
        const [x, z, s, a] = lotus.userData.list[i];
        c.position.y = WATER + .02 + .024 * sin(t * 1.5 + a * 3);
        c.rotation.y = a + t * .07;
      });
    },
  };
}
