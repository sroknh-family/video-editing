// The 3D world of Part 3 «Songha Waits». Made from the Part 1 set:
//  x=0    the Royal Palace riverside, now with the front of the Khmer café on the right
//  x=-60  Songha's coding room
//  x=+60  inside the café: big window to the street, glass door, two iced coffees
import * as THREE from "three";
import { Kit, V, panel, words, rng, WATER, paint, floodBeam } from "./engine.js";
const { sin, cos, PI, max, min, floor } = Math;

export const C = {
  table: [-1.15, 2.25],     // Songha's solo riverside drink table
  cart: [5.75, 1.55],       // Uncle's riverside drinks & skewers stall
  railZ: 8.85,              // Sisowath Quay riverfront parapet
  palaceZ: -17.6,           // Royal Palace front perimeter wall & Moonlight Pavilion
  arch: [-8.6, -4.6],       // Side NYE 2027 illuminated floral arch (unobstructed center view!)
  roomX: -60,               // 12 Dec Dev Desk Wing
  front: [7.5, -1.7, -.35], // the café front on the plaza: x, z, turn
  cafeX: 60,                // 14 Dec Date Café Wing
};

export function makeSet(world) {
  const { scene } = world, R = rng(41), all = new THREE.Group(); scene.add(all);
  const k = new Kit(), bulbs = [], halos = [], lights = [], beams = [], mons = [], S = {};

  const bulb = (x, y, z, r = .06, c = "#ffd58a", h = 1) => {
    const p = V(x, y, z); if (k.at) p.applyMatrix4(k.at);
    bulbs.push([p, r, c]); if (h) halos.push([p, r * 7.8 * h, c]);
  };
  const light = (x, y, z, c = "#ffb066", i = 8, d = 10) => {
    const p = V(x, y, z); if (k.at) p.applyMatrix4(k.at);
    const l = new THREE.PointLight(c, i, d, 1.42); l.position.copy(p); l.userData.i = i;
    scene.add(l); lights.push(l); return l;
  };
  const sign = (text, w, h, x, y, z, ry, bg, fg, edge = "#fff2c6", glow = .44) => {
    const m = panel(w, h, (g, W, H) => {
      g.fillStyle = bg; g.fillRect(0, 0, W, H);
      g.strokeStyle = edge; g.lineWidth = H * .055; g.strokeRect(H * .08, H * .08, W - H * .16, H - H * .16);
      words(g, text, W / 2, H / 2, H * .58, W * .88, fg);
    }, { px: 220, glow });
    const p = V(x, y, z), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0));
    if (k.at) { p.applyMatrix4(k.at); q.premultiply(new THREE.Quaternion().setFromRotationMatrix(k.at)); }
    m.position.copy(p); m.quaternion.copy(q); all.add(m); return m;
  };

  // ---------- Continuous Ground Plane (Main Royal Park + Wing B Room + Wing C Café) ----------
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(180, 62).rotateX(-PI / 2).translate(0, 0, -18), world.brickMat);
  ground.receiveShadow = true; all.add(ground); world.floor.skins.push(ground);

  // ---------- Wide Chaktomuk / Mekong River ----------
  const water = new THREE.Mesh(new THREE.PlaneGeometry(130, 62).rotateX(-PI / 2).translate(0, WATER, 40.0), world.riverMat);
  all.add(water); world.water.skins.push(water);

  // ---------- Khmer Curved Royal Palace Roof Builder ----------
  const roofShape = (w, h, t = .32) => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2, 0); s.quadraticCurveTo(-w * .20, h * .24, 0, h); s.quadraticCurveTo(w * .20, h * .24, w / 2, 0);
    s.lineTo(w / 2 - .16, -.05); s.quadraticCurveTo(w * .17, h * .12, 0, h - t); s.quadraticCurveTo(-w * .17, h * .12, -w / 2 + .16, -.05);
    s.closePath(); return s;
  };
  const gable = (w, h) => {
    const s = new THREE.Shape();
    s.moveTo(-w / 2 + .12, 0); s.quadraticCurveTo(-w * .18, h * .18, 0, h - .16); s.quadraticCurveTo(w * .18, h * .18, w / 2 - .12, 0);
    s.closePath(); return s;
  };
  function palaceRoof(x, y, z, ry, w, d, h, tileC = "#e4721e", goldTrim = true) {
    k.move(x, y, z, ry, () => {
      const g = new THREE.ExtrudeGeometry(roofShape(w, h), { depth: d, bevelEnabled: false, curveSegments: 18 });
      g.translate(0, 0, -d / 2); k.add(g, tileC, [0, 0, 0], undefined, 1, "tile");
      // Green-gold Khmer roof border trim along eaves
      for (const s of [-1, 1]) k.box("#2d7a4a", [s * (w / 2 - .15), .06, 0], [.26, .08, d + .04], "tile");
      if (!goldTrim) return;
      for (const e of [-1, 1]) {
        const f = new THREE.ExtrudeGeometry(gable(w, h), { depth: .09, bevelEnabled: false, curveSegments: 14 });
        k.add(f, "#941824", [0, 0, e * (d / 2 - .18) - .04], undefined, 1, "wood");
        for (let i = 0; i < 6; i++) k.add(new THREE.TorusGeometry(.14 + i * .15, .026, 6, 16, PI), "#f8c744", [0, h * .09, e * (d / 2 - .12)], undefined, [1, 1.38, 1], "gold");
        const pt = u => V((1 - u) ** 2 * w / 2 + 2 * u * (1 - u) * w * .20, 2 * u * (1 - u) * h * .24 + u * u * h + .05, e * d / 2);
        for (const s of [-1, 1]) {
          const p = [V(s * (w / 2 + .52), .64, e * d / 2), V(s * (w / 2 + .24), .18, e * d / 2)];
          for (let i = 0; i <= 10; i++) {
            const q = pt(i / 10); q.x *= s; p.push(q);
            if (i < 10) k.add(new THREE.ConeGeometry(.07, .26, 4), "#ffda62", [q.x, q.y + .15, q.z], [0, 0, s * -.4], 1, "gold");
            if (i % 2 === 0) bulb(q.x, q.y - .14, q.z + e * .12, .05, "#ffe498", .75);
          }
          k.tube("#f6c23e", p, .085, "gold", 32);
        }
        // Soaring Khmer Chofa finial at the peak
        k.tube("#ffcf4a", [V(0, h - .1, e * d / 2), V(0, h + .48, e * (d / 2 + .20)), V(0, h + 1.05, e * (d / 2 + .04)), V(0, h + 1.75, e * (d / 2 + .36))], .065, "gold", 18);
      }
    });
  }

  // ==================================================================================
  // (1) THE ROYAL PALACE OF CAMBODIA (ព្រះបរមរាជវាំង — Chanchhaya + Throne Hall Spire!)
  // ==================================================================================
  {
    const pz = C.palaceZ;
    // Iconic golden-ochre Royal Palace Perimeter Wall with scalloped lotus battlements (sema)
    k.box("#e6b64c", [0, 1.85, pz], [56, 3.7, .65], "plaster");
    k.box("#f8e8c0", [0, .32, pz + .36], [56, .64, .18], "marble");
    k.box("#f5c654", [0, 3.72, pz], [56.2, .22, .85], "gold");
    // Decorative recessed wall bays & lotus sema crenellations
    for (let x = -25; x <= 25; x += 2.0) {
      if (Math.abs(x) < 6.4) continue; // open front for Moonlight Pavilion!
      k.box("#d8a038", [x, 1.9, pz + .34], [.28, 3.2, .12], "plaster");
      // Lotus leaf sema battlements along wall top
      for (const dx of [-.55, .55]) {
        k.box("#fff6de", [x + dx, 4.02, pz], [.52, .44, .24], "marble");
        k.add(new THREE.ConeGeometry(.34, .46, 4), "#fff4d6", [x + dx, 4.46, pz], [0, PI / 4, 0], [1, 1, .5], "marble");
        k.add(new THREE.ConeGeometry(.14, .28, 4), "#f5be3e", [x + dx, 4.74, pz], [0, PI / 4, 0], 1, "gold");
      }
      if (Math.abs(x) % 4 < 1) {
        bulb(x, 3.55, pz + .55, .065, "#ffe090", .85);
        light(x, 2.2, pz + 1.6, "#ffbe68", 6.5, 9);
      }
    }

    // Centerpiece: CHANCHHAYA PAVILION (Moonlight Pavilion — ព្រះទីនាំងច័ន្ទឆាយា)
    // Lower royal yellow-and-white ceremonial base & arched entryway
    k.box("#f0c456", [0, 1.9, pz + .2], [13.2, 3.8, 4.2], "plaster");
    k.box("#fff6e0", [0, 3.92, pz + .25], [13.8, .30, 4.7], "marble");
    k.box("#f4be3a", [0, 4.18, pz + 2.48], [13.6, .22, .18], "gold");
    // Decorative lower balustrade & golden relief panels
    for (let i = -5; i <= 5; i++) {
      const px = i * 1.18;
      k.box("#fff5dc", [px, 2.0, pz + 2.34], [.28, 3.3, .22], "marble");
      if (Math.abs(i) <= 4) {
        k.box("#a41b26", [px + .59, 1.95, pz + 2.25], [.78, 2.25, .10], "wood");
        k.box("#f5c240", [px + .59, 1.95, pz + 2.32], [.56, 1.85, .06], "gold");
      }
    }
    // Upper Open Ceremonial Balcony Columns of Chanchhaya Pavilion
    const by = 4.25;
    for (let i = -5; i <= 5; i++) {
      const px = i * 1.24;
      for (const dz of [-1.7, 2.1]) {
        k.cyl("#fff7e2", [px, by + 2.25, pz + dz], .17, .20, 4.5, "marble", undefined, 16);
        k.cyl("#f6c13c", [px, by + .20, pz + dz], .25, .28, .28, "gold");
        k.cyl("#f6c13c", [px, by + 4.35, pz + dz], .28, .20, .38, "gold");
      }
      // Balcony ornate golden railing
      if (i < 5) k.box("#f6c13c", [px + .62, by + .55, pz + 2.18], [1.14, .75, .10], "gold");
    }
    // Rich royal crimson-gold interior colonnade wall (contrast so golden pillars pop cleanly!)
    k.box("#641624", [0, by + 2.1, pz - .45], [11.8, 3.8, .22], "plaster");
    for (let i = -4; i <= 4; i++) {
      k.box("#d9983c", [i * 1.24, by + 2.0, pz - .28], [.62, 2.35, .08], "glow:.30");
      k.add(new THREE.ConeGeometry(.44, .62, 4), "#f6c13c", [i * 1.24, by + 3.42, pz - .24], [0, PI / 4, 0], [1, 1, .35], "gold");
    }
    light(-3.5, by + 2.4, pz + 2.4, "#ffc870", 7.5, 13);
    light(0, by + 2.6, pz + 2.6, "#ffd482", 9.5, 14);
    light(3.5, by + 2.4, pz + 2.4, "#ffc870", 7.5, 13);

    // Multi-Tiered Golden Sweeping Roofs of Chanchhaya Pavilion (cruciform Khmer style!)
    palaceRoof(0, by + 4.45, pz + .2, 0, 6.4, 14.4, 2.55, "#e6741e");
    palaceRoof(0, by + 5.75, pz + .2, 0, 4.4, 11.4, 2.35, "#f08624");
    // Front projecting ceremonial gable facing the park!
    palaceRoof(0, by + 4.65, pz + 1.8, 0, 5.6, 4.6, 2.85, "#e46e1c");
    // Central delicate golden roof pinnacle of Moonlight Pavilion
    for (let q = 0; q < 7; q++) {
      k.cyl("#f8c842", [0, by + 7.9 + q * .56, pz + .4], .46 * (1 - q * .13), .54 * (1 - q * .12), .52, "gold", undefined, 8);
    }
    k.cyl("#ffdd66", [0, by + 12.1, pz + .4], .02, .12, 1.8, "gold");

    // BEHIND THE WALL: SOARING ROYAL THRONE HALL & GOLDEN PRANG SPIRE (ប្រាសាទកំពូលមាស!)
    const tz = pz - 8.2;
    k.box("#f0d896", [0, 4.8, tz], [24, 9.6, 7.2], "plaster");
    // Illuminated palace windows along Throne Hall facade
    for (let i = -4; i <= 4; i++) {
      k.box("#ffd278", [i * 2.3, 6.6, tz + 3.65], [1.1, 2.4, .08], "glow:.75");
      k.add(new THREE.ConeGeometry(.82, 1.1, 4), "#f6c13c", [i * 2.3, 8.25, tz + 3.7], [0, PI / 4, 0], [1, 1, .4], "gold");
    }
    // Sweeping grand double roofs of Throne Hall
    palaceRoof(0, 9.5, tz, PI / 2, 8.6, 25.5, 3.6, "#de6c1a");
    palaceRoof(0, 11.4, tz, PI / 2, 5.8, 19.2, 3.2, "#eb7f22");
    // Iconic central soaring Golden Spire (Prang) reaching y = 24m!
    k.box("#f4c23c", [0, 13.8, tz], [3.6, 2.4, 3.6], "gold");
    for (let q = 0; q < 10; q++) {
      const r = 1.65 * (1 - q * .085);
      k.cyl("#f8c842", [0, 15.2 + q * .78, tz], r * .88, r, .76, "gold", undefined, 8);
      if (q % 2 === 0) {
        for (let a = 0; a < 4; a++) {
          const ang = a * PI / 2 + PI / 4;
          k.add(new THREE.ConeGeometry(.24 * (1 - q * .06), .58, 4), "#ffdf70", [r * .95 * cos(ang), 15.4 + q * .78, tz + r * .95 * sin(ang)], [0, ang, 0], 1, "gold");
        }
      }
    }
    k.cyl("#ffe072", [0, 23.6, tz], .03, .22, 2.8, "gold");
    bulb(0, 25.0, tz, .14, "#fff2b2", 1.8);
    light(0, 17.5, tz + 4.5, "#ffd078", 28, 28);

    // Flanking Royal Palace corner towers (left & right silhouette balance)
    for (const sx of [-16.5, 16.5]) {
      k.box("#edd08a", [sx, 3.8, pz - 4.2], [6.4, 7.6, 5.6], "plaster");
      palaceRoof(sx, 7.5, pz - 4.2, 0, 7.2, 6.4, 2.9, "#de6c1a");
      for (let q = 0; q < 5; q++) k.cyl("#f5c23e", [sx, 10.2 + q * .55, pz - 4.2], .42 * (1 - q * .16), .48 * (1 - q * .15), .52, "gold", undefined, 8);
      light(sx, 8.2, pz - .8, "#ffbe66", 12, 14);
    }

    // Volumetric Golden Architectural Floodlight Beams grazing the Palace & Spire!
    for (const [bx, by0, bz, r0, r1, h] of [
      [-4.2, 3.8, pz + 2.6, .45, 2.1, 8.8],
      [0, 3.8, pz + 2.8, .60, 2.6, 9.6],
      [4.2, 3.8, pz + 2.6, .45, 2.1, 8.8],
      [0, 11.5, tz + 1.8, .90, 3.6, 13.5],
      [-16.5, 4.2, pz - 1.4, .55, 2.2, 8.2],
      [16.5, 4.2, pz - 1.4, .55, 2.2, 8.2],
    ]) {
      const bm = floodBeam(r0, r1, h, "#ffd87e");
      bm.position.set(bx, by0, bz);
      all.add(bm); beams.push(bm);
    }
  }

  // ---------- Royal Park Sculpted Lawns, Garden Curbs & Golden Promenade Lamp Posts ----------
  for (const s of [-1, 1]) {
    // Raised manicured grass lawn beds framing the central promenade
    k.box("#dfd3c0", [s * 9.5, .14, -10.5], [10.6, .28, 9.6], "marble");
    k.box("#246a3a", [s * 9.5, .28, -10.5], [10.1, .08, 9.1], "grass");
    // Ornamental manicured Khmer flower beds & shrubs
    for (let i = 0; i < 4; i++) {
      const fx = s * (5.8 + i * 2.3), fz = -6.8;
      k.ball("#2c7c42", [fx, .58, fz], .42, [1.2, .85, 1.2], "leaf");
      for (let q = 0; q < 7; q++) k.ball(q % 2 ? "#ffd452" : "#ff7fa6", [fx + .36 * cos(q * 1.9), .68 + .16 * sin(q * 2.2), fz + .36 * sin(q * 1.9)], .065);
    }
    // Second closer lawn strip near riverfront promenade
    if (s < 0) k.box("#dfd3c0", [s * 10.6, .12, -.8], [7.2, .24, 5.2], "marble");
    if (s < 0) k.box("#26723e", [s * 10.6, .24, -.8], [6.7, .08, 4.7], "grass");
  }

  // Ornate Phnom Penh Royal Promenade Lamp Posts (gold-and-dark-bronze with twin warm globes!)
  const lampPost = (x, z) => {
    k.cyl("#242030", [x, 1.95, z], .065, .12, 3.9, "gloss", undefined, 12);
    k.cyl("#f0be40", [x, .24, z], .18, .22, .48, "gold");
    k.cyl("#f0be40", [x, 3.72, z], .12, .08, .22, "gold");
    k.box("#2c2638", [x, 3.85, z], [.92, .06, .06], "gloss");
    for (const s of [-.42, .42]) {
      k.ball("#fff0c2", [x + s, 4.02, z], .17, 1, "glow:1.6");
      bulb(x + s, 4.02, z, .075, "#ffe09a", 1.25);
    }
    light(x, 3.6, z, "#ffbe72", 9.5, 11.5);
  };
  for (const x of [-4.15, 4.15]) {
    lampPost(x, -12.6);
    lampPost(x, -5.8);
    lampPost(x, 5.4);
  }
  lampPost(-11.2, 5.4);
  lampPost(11.2, 5.4);

  // ---------- Tasteful Side New Year 2027 Illuminated Floral Arch (left side — never blocks Palace!) ----------
  {
    const [ax, az] = C.arch;
    k.move(ax, 0, az, .42, () => {
      for (const s of [-1, 1]) {
        k.box("#9e1a28", [s * 2.25, 1.9, 0], [.42, 3.8, .42], "wood");
        k.box("#f5c23e", [s * 2.25, .28, 0], [.56, .56, .56], "gold");
        k.box("#f5c23e", [s * 2.25, 3.75, 0], [.54, .22, .54], "gold");
      }
      k.add(new THREE.TorusGeometry(2.25, .18, 8, 28, PI), "#f5c23e", [0, 3.7, 0], [0, 0, 0], 1, "gold");
      for (let i = 0; i <= 12; i++) {
        const a = i * PI / 12;
        bulb(2.25 * cos(a), 3.7 + 2.25 * sin(a), .20, .065, i % 2 ? "#ffe388" : "#ff8fb8", .9);
      }
      sign("សួស្តីឆ្នាំថ្មី ២០២៧", 3.9, .86, 0, 4.1, .22, 0, "#9c1626", "#ffe896", "#ffd65c", .52);
      light(0, 3.4, 1.2, "#ffb968", 8, 9);
    });
  }

  // ---------- Songha's Solo Riverside Drink Table + Movable Extra Stool & Tissue Box! ----------
  const tableKit = new Kit();
  {
    const [tx, tz] = C.table;
    tableKit.at = new THREE.Matrix4().makeTranslation(tx, 0, tz);
    // Folding Khmer metal-frame riverside table
    tableKit.box("#dfe4f0", [0, .72, 0], [1.18, .055, .74], "gloss");
    tableKit.box("#f07830", [0, .748, 0], [1.12, .012, .68], "cloth"); // festive table runner mat
    for (const a of [-1, 1]) for (const b of [-1, 1]) tableKit.box("#7b8298", [a * .50, .36, b * .30], [.045, .72, .045], "gloss");
    // Shiny silver ice bucket with sparkling ice cubes!
    tableKit.cyl("#cfd4e2", [-.34, .88, -.10], .14, .10, .24, "gloss", undefined, 18);
    tableKit.cyl("#b8ecff", [-.34, 1.00, -.10], .12, .11, .04, "gloss");
    for (let i = 0; i < 4; i++) tableKit.box("#dff6ff", [-.38 + (i % 2) * .08, 1.03, -.13 + floor(i / 2) * .07], [.05, .05, .05], "gloss", [.3 * i, .5 * i, .2]);
    // Cold canned drinks (sleek vibrant teal/gold cans!) + iced glass
    tableKit.cyl("#1fa68a", [-.05, .86, .10], .042, .042, .19, "gloss");
    tableKit.cyl("#ffd34d", [-.05, .96, .10], .038, .042, .02, "gold");
    tableKit.cyl("#1fa68a", [.09, .86, .16], .042, .042, .19, "gloss");
    tableKit.cyl("#d8ecff", [.34, .84, -.04], .046, .038, .15, "gloss"); // empty cup on opposite side for his cold-open toast!
    // Plate of Phnom Penh grilled skewers & peanuts
    tableKit.cyl("#fff8ee", [.26, .78, .14], .16, .11, .04, "gloss", undefined, 18);
    for (let i = 0; i < 4; i++) {
      tableKit.cyl("#d4a464", [.20 + i * .045, .81, .14], .006, .006, .24, "wood", [PI / 2, .3, 0]);
      tableKit.ball("#a84c1c", [.20 + i * .045, .82, .13], .032, [1.2, .75, 1.4], "skinrough");
    }
    // Songha's own blue plastic stool on the left-back side
    const st = (sx, sz, col) => {
      tableKit.box(col, [sx, .44, sz], [.36, .05, .36], "gloss");
      for (const a of [-1, 1]) for (const b of [-1, 1]) tableKit.box(col, [sx + a * .15, .22, sz + b * .15], [.06, .44, .06], "gloss", [b * -.1, 0, a * .1]);
      for (const a of [-1, 1]) tableKit.box(col, [sx, .16, sz + a * .17], [.30, .04, .03], "gloss");
    };
    st(-.86, -.05, "#2f7fc8");
    
  }
  // Movable Empty Opposite Stool (Uncle physically picks it up & removes it!)
  const extraStool = new THREE.Group();
  {
    const ek = new Kit();
    ek.box("#e2476f", [0, .44, 0], [.36, .05, .36], "gloss");
    for (const a of [-1, 1]) for (const b of [-1, 1]) ek.box("#e2476f", [a * .15, .22, b * .15], [.06, .44, .06], "gloss", [b * -.1, 0, a * .1]);
    for (const a of [-1, 1]) ek.box("#e2476f", [0, .16, a * .17], [.30, .04, .03], "gloss");
    ek.build(extraStool);
    extraStool.position.set(C.table[0] + .88, 0, C.table[1] + .02);

  }
  // Movable Tissue Box ("Heartbreak Combo" dropped by Uncle onto Songha's table!)
  const tissueBox = new THREE.Group();
  {
    const tk = new Kit();
    tk.box("#ff7fa8", [0, .065, 0], [.24, .13, .14], "gloss");
    tk.box("#fff8f0", [0, .14, 0], [.10, .04, .04], "cloth");
    tk.add(new THREE.PlaneGeometry(.12, .12), "#ffffff", [0, .19, 0], [0, .2, .18], 1, "cloth:two");
    tk.build(tissueBox);
    tissueBox.position.set(C.table[0] + .28, .75, C.table[1] - .12);
    tissueBox.visible = false;

  }

  // Extra background riverside tables & stools for couples & crowd
  const bgTable = (x, z, ry) => k.move(x, 0, z, ry, () => {
    k.box("#dfe3ee", [0, .72, 0], [1.05, .05, .66], "gloss");
    for (const a of [-1, 1]) for (const b of [-1, 1]) k.box("#82889c", [a * .44, .36, b * .26], [.04, .72, .04], "gloss");
    k.cyl("#ff7fa8", [-.22, .84, 0], .04, .045, .18, "gloss");
    k.cyl("#3aa8e8", [.22, .84, .04], .04, .045, .18, "gloss");
    for (const sx of [-.72, .72]) {
      k.box(sx < 0 ? "#2f7fc8" : "#e2476f", [sx, .44, 0], [.34, .05, .34], "gloss");
      for (const a of [-1, 1]) for (const b of [-1, 1]) k.box(sx < 0 ? "#2f7fc8" : "#e2476f", [sx + a * .14, .22, b * .14], [.05, .44, .05], "gloss");
    }
  });
  bgTable(-6.2, 2.5, .25);
  bgTable(-5.6, -2.8, .35);
  // Wooden riverside park benches facing the Royal Palace / River
  const bench = (x, z, ry) => k.move(x, 0, z, ry, () => {
    k.box("#8f5232", [0, .48, 0], [1.85, .08, .54], "wood");
    k.box("#8f5232", [0, .86, -.24], [1.85, .36, .07], "wood", [-.14, 0, 0]);
    for (const sx of [-.74, .74]) k.box("#282334", [sx, .28, 0], [.09, .56, .48], "gloss");
  });
  bench(-3.4, 6.4, 0);

  // ---------- Sisowath Quay Riverfront Parapet, Steps & Lantern String Lights ----------
  {
    const rz = C.railZ;
    k.box("#8a7480", [0, -.58, rz + .15], [76, 1.28, .46], "brick");
    k.box("#cfc0be", [0, .08, rz], [76, .16, .66], "marble");
    for (let i = -12; i <= 12; i++) {
      const x = i * 2.4; if (Math.abs(x) < 1.8) continue;
      k.box("#c2b0b2", [x, .54, rz], [.26, .84, .26], "marble");
      k.add(new THREE.ConeGeometry(.22, .32, 4), "#e8b648", [x, 1.12, rz], [0, PI / 4, 0], 1, "gold");
      if (i % 2 === 0) bulb(x, 1.04, rz - .24, .055, "#ffe296", .85);
    }
    for (const s of [-1, 1]) for (const y of [.42, .74]) k.box("#6c4234", [s * 14.4, y, rz], [24.2, .08, .08], "wood");
    // Riverfront steps descending to the Chaktomuk water
    for (let i = 0; i < 5; i++) k.box("#aba0a6", [0, -.12 - i * .22, rz + .45 + i * .34], [3.6, .22, .36], "marble");
  }

  // Overhead warm string fairy lights spanning across the riverside promenade
  const string = (a, b, sag, gap) => {
    const n = max(3, Math.round(a.distanceTo(b) / gap)), at = u => V(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u - sag * 4 * u * (1 - u), a.z + (b.z - a.z) * u);
    k.tube("#1b1526", Array.from({ length: 13 }, (_, i) => at(i / 12)), .010, "plain", 24);
    for (let i = 1; i < n; i++) {
      const p = at(i / n);
      bulb(p.x, p.y - .07, p.z, .052, ["#ffd58a", "#ffe9b8", "#ffd58a", "#ff9fbf", "#9fd4ff"][i % 5], .9);
    }
  };
  string(V(-4.15, 3.8, 5.4), V(4.15, 3.8, 5.4), .52, .52);
  string(V(-11.2, 3.8, 5.4), V(-4.15, 3.8, 5.4), .48, .55);
  string(V(4.15, 3.8, 5.4), V(11.2, 3.8, 5.4), .48, .55);
  string(V(-4.15, 3.8, -5.8), V(-4.15, 3.8, 5.4), .68, .62);
  string(V(4.15, 3.8, -5.8), V(4.15, 3.8, 5.4), .68, .62);

  // ---------- Royal Palms & Tropical Trees Framing the Park Edges ----------
  const leafGeo = new THREE.PlaneGeometry(.30, .17); leafGeo.translate(.12, 0, 0);
  {
    const n = 4;
    leafGeo.setAttribute("lp", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    leafGeo.setAttribute("hs", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    leafGeo.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(n), 1));
    leafGeo.setAttribute("color", new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
  }
  const leaves = [];
  const palm = (x, z, h) => {
    const tip = V(x + .55, h, z);
    k.tube("#7c5c4a", [V(x, 0, z), V(x + .12, h * .5, z), tip], .14, "wood", 18);
    for (let i = 0; i < 11; i++) {
      const a = i * 2 * PI / 11, at = u => V(tip.x + cos(a) * 2.3 * u, tip.y + .95 * u - 1.9 * u * u, tip.z + sin(a) * 2.3 * u);
      k.tube("#3c783b", [at(0), at(.35), at(.7), at(1)], .026, "plain", 10);
      for (let j = 2; j < 14; j++) for (const s of [-1, 1]) {
        const p = at(j / 14);
        k.add(new THREE.PlaneGeometry(.08, .62 * (1.1 - j / 16)).translate(0, -.26, 0), j % 2 ? "#2b743e" : "#388a48", [p.x, p.y, p.z], [s * .9, -a, 0], 1, "leaf:two");
      }
    }
  };
  const tree = (x, z, h, s) => {
    k.tube("#5c3a2e", [V(x, 0, z), V(x + .10, h * .45, z), V(x, h, z)], .15 * s, "wood", 12);
    for (let b = 0; b < 7; b++) {
      const a = b * 2.4, r = s * R(.5, 1.15), cx = x + r * cos(a), cy = h + s * R(-.15, 1.05), cz = z + r * sin(a), q = s * R(.6, .92);
      k.ball(["#225e38", "#2b6e3f", "#1d5234"][b % 3], [cx, cy, cz], q, [1, .78, 1], "leaf");
      for (let i = 0; i < 70; i++) {
        const u = R(-1, 1), w = R(0, 2 * PI), e = Math.sqrt(1 - u * u);
        leaves.push([cx + q * e * cos(w), cy + q * .78 * u, cz + q * e * sin(w), R(0, 6.3), R(-1, 1), R(-1, 1), R(.8, 1.4), b]);
      }
    }
  };
  palm(-10.8, -13.5, 7.6); palm(10.8, -13.5, 7.8);
  palm(-13.8, -6.5, 7.0); palm(13.8, -6.5, 7.2);
  palm(-13.4, 5.2, 6.6); palm(13.4, 5.2, 6.8);
  tree(-11.4, -1.2, 3.8, 1.25); tree(12.6, -3.4, 4.3, 1.35);

  // ==================================================================================
  // (2) 3D FLASHBACK WING B (x = -60): SONGHA'S LATE-NIGHT CODING ROOM (12 DEC!)
  // ==================================================================================
  {
    const rx = C.roomX;
    k.move(rx, 0, 0, 0, () => {
      // Cozy late-night dev room walls (back & left/right enclosure)
      k.box("#242240", [0, 2.4, -2.5], [9.6, 4.8, .24], "plaster");
      k.box("#1d1c38", [-4.7, 2.4, .5], [.24, 4.8, 6.2], "plaster");
      k.box("#1d1c38", [4.7, 2.4, .5], [.24, 4.8, 6.2], "plaster");
      k.box("#15142a", [0, 4.75, .5], [9.6, .2, 6.2], "plaster");
      // Night window on left back wall looking out at rain & Phnom Penh city bokeh!
      k.box("#141a3e", [-2.4, 2.35, -2.32], [2.1, 1.75, .08], "gloss");
      k.box("#f0e4d4", [-2.4, 2.35, -2.28], [2.26, .10, .14], "wood");
      k.box("#f0e4d4", [-2.4, 3.22, -2.28], [2.26, .10, .14], "wood");
      k.box("#f0e4d4", [-2.4, 1.48, -2.28], [2.26, .10, .14], "wood");
      for (const wx of [-3.48, -2.4, -1.32]) k.box("#f0e4d4", [wx, 2.35, -2.28], [.09, 1.84, .14], "wood");
      for (let i = 0; i < 12; i++) bulb(-3.1 + (i % 4) * .48 + R(-.06, .06), 1.8 + floor(i / 4) * .44, -2.26, .042, ["#ffd47a", "#78c8ff", "#ff8ab8"][i % 3], .7);

      // Wide wooden developer desk
      k.box("#9e6238", [0, .86, -1.25], [3.3, .08, 1.05], "wood");
      for (const sx of [-1.48, 1.48]) k.box("#343044", [sx, .43, -1.25], [.09, .86, .92], "gloss");
      // Glowing Keyboard + Mouse
      k.box("#222030", [0, .91, -.96], [.62, .03, .22], "gloss");
      k.box("#64b4ff", [0, .93, -.96], [.56, .01, .16], "glow:1.1");
      k.box("#2a283c", [.48, .91, -.96], [.10, .035, .15], "gloss");
      // Dual Monitor Stands + Bezels (positioned wider & higher so BOTH Sroknh & Sroknh Edu screens stay 100% readable!)
      k.box("#1c1a28", [-1.02, 1.88, -1.68], [1.34, .82, .06], "gloss", [0, .18, 0]);
      k.box("#2a2838", [-1.02, 1.24, -1.72], [.14, .62, .08], "gloss");
      k.box("#1c1a28", [1.02, 1.88, -1.68], [1.34, .82, .06], "gloss", [0, -.18, 0]);
      k.box("#2a2838", [1.02, 1.24, -1.72], [.14, .62, .08], "gloss");
      // Stack of 4 late-night iced coffee cups!
      for (const [cx, cz, rot] of [[-1.36, -.94, 0], [-1.22, -1.16, .1], [1.28, -.92, -.1], [1.42, -1.14, .2]]) {
        k.cyl("#6c3b20", [cx, 1.02, cz], .055, .042, .22, "gloss");
        k.cyl("#f6eee4", [cx, 1.13, cz], .058, .058, .025, "gloss");
        k.cyl("#ff5252", [cx + .01, 1.22, cz], .006, .006, .18, "plain", [0, 0, -.18 + rot]);
      }
      // Warm Desk Lamp
      k.cyl("#3c384e", [-1.52, .91, -1.45], .12, .14, .05, "gloss");
      k.tube("#4a465c", [V(-1.52, .92, -1.45), V(-1.65, 1.38, -1.45), V(-1.32, 1.62, -1.32)], .02, "gloss");
      k.add(new THREE.ConeGeometry(.18, .22, 16), "#f0b440", [-1.26, 1.56, -1.28], [0, 0, -.45], 1, "gold");
      bulb(-1.24, 1.46, -1.26, .065, "#ffe49a", 1.2);
      // Low studio stool (no tall backrest blocking camera view of Songha!)
      k.cyl("#28263a", [0, .50, -.42], .26, .24, .09, "cloth");
      k.cyl("#585468", [0, .25, -.42], .05, .05, .44, "gloss");
      k.cyl("#343044", [0, .03, -.42], .28, .28, .05, "gloss");
      // Warm ambient + screen lights in Wing B
      light(-1.1, 2.0, -.4, "#ffbc6a", 9.0, 9);
      light(.7, 2.0, -.4, "#7ac2ff", 6.0, 8);
      light(0, 3.2, 1.4, "#ffc888", 9.5, 12);
    });
    // Live Left Monitor: Sroknh High-School Student Update UI!
    const monL = panel(1.26, .74, (g, W, H) => {
      g.fillStyle = "#0e1d4a"; g.fillRect(0, 0, W, H);
      g.fillStyle = "#f2702a"; g.fillRect(0, 0, W, H * .24);
      words(g, "Sroknh • សិស្សវិទ្យាល័យ", W / 2, H * .12, H * .14, W * .9, "#fff");
      g.fillStyle = "#182e6e"; g.fillRect(14, H * .30, W - 28, H * .28);
      words(g, "Update • រៀន & រកបន្ទប់", W / 2, H * .44, H * .13, W * .86, "#ffe47a");
      g.fillStyle = "#28a86b"; g.fillRect(24, H * .66, (W - 48) * .84, H * .18);
      words(g, "99% DEPLOYING...", W / 2, H * .75, H * .12, W * .8, "#fff", "Latin");
    }, { px: 280, glow: .52, x: rx - 1.02, y: 1.88, z: -1.64, ry: .18 });
    all.add(monL); mons.push(monL);

    // Live Right Monitor: Sroknh Edu Tuition Teacher Manager UI!
    const monR = panel(1.26, .74, (g, W, H) => {
      g.fillStyle = "#12243e"; g.fillRect(0, 0, W, H);
      g.fillStyle = "#1e7e5c"; g.fillRect(0, 0, W, H * .24);
      words(g, "Sroknh Edu • គ្រូបង្រៀនគួរ", W / 2, H * .12, H * .14, W * .9, "#fff");
      const rows = ["សិស្សថ្នាក់គួរ៖ ៤៨ នាក់ ✓", "កាលវិភាគ៖ ច័ន្ទ - សៅរ៍ ✓", "ថ្លៃសាលា៖ ស្វ័យប្រវត្តិ ✓"];
      rows.forEach((r, idx) => {
        g.fillStyle = idx % 2 ? "#1b365c" : "#162d4e";
        g.fillRect(14, H * (.30 + idx * .21), W - 28, H * .17);
        words(g, r, W / 2, H * (.385 + idx * .21), H * .11, W * .88, "#dff8ec", "KBat, Latin");
      });
    }, { px: 280, glow: .52, x: rx + 1.02, y: 1.88, z: -1.64, ry: -.18 });
    all.add(monR); mons.push(monR);

    // Prominent Wall Calendar clearly showing "១២ ធ្នូ" (12 December!) right above center desk!
    const cal = panel(.96, 1.14, (g, W, H) => {
      g.fillStyle = "#b9ae9c"; g.fillRect(0, 0, W, H);
      g.fillStyle = "#9c1a26"; g.fillRect(0, 0, W, H * .30);
      words(g, "មករា ២០២៧", W / 2, H * .15, H * .16, W * .85, "#fff");
      words(g, "៤", W / 2, H * .64, H * .44, W * .85, "#1a1426");
      g.strokeStyle = "#e02030"; g.lineWidth = 10;
      g.beginPath(); g.ellipse(W / 2, H * .62, W * .36, H * .26, -.12, 0, 7); g.stroke();
      words(g, "ថ្ងៃថ្មី", W / 2, H * .91, H * .095, W * .9, "#b81c2c", "KBat, Latin");
    }, { px: 240, glow: .10, x: rx, y: 2.95, z: -2.35 });
    all.add(cal);
  }

  // ---------- Khmer cloth and pictures ----------
  const krama = (g, W, H, c = "#c8242f", n = 9) => {
    g.fillStyle = "#fbf3e4"; g.fillRect(0, 0, W, H); const q = H / n; g.fillStyle = c; g.globalAlpha = .52;
    for (let y = 0; y < H; y += q) g.fillRect(0, y, W, q / 2); for (let x = 0; x < W; x += q) g.fillRect(x, 0, q / 2, H); g.globalAlpha = 1;
  };
  // Angkor Wat as a dark shape: five lotus towers on long galleries
  const angkor = (g, x, y, k, fill) => {
    g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = fill;
    g.fillRect(-150, -12, 300, 12); g.fillRect(-128, -24, 256, 13); g.fillRect(-84, -36, 168, 14); g.fillRect(-52, -50, 104, 16);
    const tower = (cx, b, h, w) => { g.beginPath(); g.moveTo(cx - w, b); for (let i = 0; i <= 8; i++) { const u = i / 8, r = w * Math.cos(u * 1.42) + .6; g.lineTo(cx - r - (i % 2 ? 1.6 : 0), b - h * u); } g.lineTo(cx, b - h * 1.14); for (let i = 8; i >= 0; i--) { const u = i / 8, r = w * Math.cos(u * 1.42) + .6; g.lineTo(cx + r + (i % 2 ? 1.6 : 0), b - h * u); } g.closePath(); g.fill(); };
    tower(0, -48, 66, 15); for (const q of [-1, 1]) { tower(q * 40, -44, 44, 12); tower(q * 78, -30, 34, 10); tower(q * 142, -10, 20, 7); }
    g.restore();
  };
  // Sugar palm (thnot), the tree of Cambodia
  const thnot = (g, x, y, h, fill) => {
    g.fillStyle = g.strokeStyle = fill; g.lineWidth = h * .035; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + h * .03, y - h * .5, x, y - h); g.stroke();
    for (let i = 0; i < 15; i++) { const a = -PI * 1.18 + i * PI * 1.36 / 14, r = h * .24; g.beginPath(); g.moveTo(x, y - h); g.lineTo(x + r * cos(a - .10), y - h + r * sin(a - .10)); g.lineTo(x + r * 1.12 * cos(a), y - h + r * 1.12 * sin(a)); g.lineTo(x + r * cos(a + .10), y - h + r * sin(a + .10)); g.fill(); }
  };

  // ==================================================================================
  // (3) THE FRONT OF THE KHMER CAFÉ, on the plaza beside the palace
  // ==================================================================================
  {
    const [fx, fz, fr] = C.front;
    k.move(fx, 0, fz, fr, () => {
      k.box("#cbb9a6", [0, .10, .9], [7.4, .20, 3.4], "marble");
      k.box("#8a4030", [0, 1.95, -.2], [6.6, 3.5, .3], "brick");
      for (const x of [-3.2, -.42, 3.2]) { k.cyl("#7a2a22", [x, 1.95, .75], .13, .15, 3.5, "wood"); k.cyl("#f5c23e", [x, .34, .75], .22, .25, .28, "gold"); k.cyl("#f5c23e", [x, 3.55, .75], .24, .16, .30, "gold"); }
      // Glass door on the left, wide window on the right, both glowing
      k.box("#ffc873", [-1.75, 1.42, -.03], [1.25, 2.4, .05], "glow:.40"); k.box("#ffc873", [1.35, 1.85, -.03], [2.7, 1.5, .05], "glow:.40");
      for (const x of [-2.42, -1.75, -1.08]) k.box("#4a2418", [x, 1.45, .02], [.10, 2.5, .10], "wood");
      k.box("#4a2418", [-1.75, 2.68, .02], [1.44, .12, .10], "wood");
      for (const x of [-.05, .9, 1.85, 2.75]) k.box("#4a2418", [x, 1.85, .02], [.08, 1.6, .10], "wood");
      for (const y of [1.08, 2.62]) k.box("#4a2418", [1.35, y, .02], [2.9, .10, .12], "wood");
      for (const [x, h] of [[.4, .42], [1.4, .52], [2.3, .40]]) k.box("#5a2f1c", [x, 1.14 + h / 2, .0], [.36, h, .03], "wood");
      // Striped cloth roof over the step
      for (let i = 0; i < 16; i++) k.box(i % 2 ? "#c8242f" : "#fbf3e4", [-3.1 + (i + .5) * .3875, 3.02, .55], [.3875, .05, 1.35], "cloth", [.30, 0, 0]);
      sign("កាហ្វេភ្នំពេញ", 3.6, .74, 0, 3.72, .98, 0, "#6b1420", "#ffe498", "#ffce5a", .60);
      // Lotus pots and Khmer lamps at the door
      for (const x of [-2.75, -.72, 3.0]) {
        k.cyl("#a8562c", [x, .46, 1.7], .30, .20, .52, "skinrough"); k.cyl("#2c884e", [x, .74, 1.7], .36, .30, .04, "leaf");
        for (const [a, h] of [[0, .46], [2.1, .32], [4.2, .38]]) { const lx = x + .13 * cos(a), lz = 1.7 + .13 * sin(a); k.cyl("#3a8a48", [lx, .74 + h / 2, lz], .012, .012, h); for (let q = 0; q < 6; q++) k.add(new THREE.SphereGeometry(.07, 8, 6), q % 2 ? "#ff8cb8" : "#ef5c94", [lx + .05 * cos(q * 1.05), .78 + h, lz + .05 * sin(q * 1.05)], [0, -q * 1.05, .55], [.5, 1.35, .7], "gloss"); }
      }
      for (const x of [-2.75, -.72, 2.2]) { k.cyl("#2a1d18", [x, 3.0, 1.2], .01, .01, .5); k.ball("#ffb050", [x, 2.62, 1.2], .17, [1, 1.25, 1], "glow:1.7"); k.cyl("#f5c23e", [x, 2.86, 1.2], .06, .12, .07, "gold"); k.cyl("#f5c23e", [x, 2.38, 1.2], .10, .05, .07, "gold"); bulb(x, 2.62, 1.2, .05, "#ffc070", 1.6); }
      light(-1.75, 2.2, 2.0, "#ffb868", 6.5, 8); light(1.6, 2.3, 2.1, "#ffb868", 5.5, 8);
      palaceRoof(0, 3.85, .15, 0, 7.8, 2.9, 2.5, "#de6c1a"); palaceRoof(0, 4.75, .15, 0, 5.2, 2.3, 2.1, "#f08624");
    });
  }

  // ==================================================================================
  // (4) INSIDE THE CAFÉ (x = +60)
  // ==================================================================================
  const clockHour = new THREE.Mesh(new THREE.BoxGeometry(.030, .17, .02), new THREE.MeshBasicMaterial({ color: "#1c1628" }));
  const clockMin = new THREE.Mesh(new THREE.BoxGeometry(.022, .26, .02), new THREE.MeshBasicMaterial({ color: "#d42232" }));
  const clockPivotH = new THREE.Group(), clockPivotM = new THREE.Group();
  const door = new THREE.Group(), chair = new THREE.Group(), ice = [], skies = [];
  {
    const cx = C.cafeX, Z = -2.5;
    k.move(cx, 0, 0, 0, () => {
      // Back wall around a wide window (x -3.6..1.25) and a door (x 1.75..3.05)
      k.box("#8a4636", [-1.6, .52, Z], [6.7, 1.04, .24], "brick"); k.box("#8a4636", [0, 3.92, Z], [10, 1.9, .24], "brick");
      k.box("#8a4636", [-4.3, 2.0, Z], [1.3, 1.95, .24], "brick"); k.box("#8a4636", [1.5, 1.98, Z], [.5, 3.96, .24], "brick"); k.box("#8a4636", [4.0, 2.0, Z], [1.9, 4.0, .24], "brick"); k.box("#8a4636", [2.4, 2.78, Z], [1.4, .5, .24], "brick");
      k.box("#6e3a32", [-4.9, 2.4, .5], [.24, 4.8, 6.2], "brick"); k.box("#6e3a32", [4.9, 2.4, .5], [.24, 4.8, 6.2], "brick"); k.box("#2e2028", [0, 4.85, .5], [10, .2, 6.2], "wood");
      k.box("#5a3224", [-1.6, .50, Z + .15], [6.7, 1.0, .07], "wood");
      for (const x of [-3.6, -1.98, -.37, 1.25]) k.box("#4a2418", [x, 1.98, Z + .06], [.09, 1.94, .16], "wood");
      for (const y of [1.06, 2.94]) k.box("#4a2418", [-1.17, y, Z + .08], [4.98, .12, .26], "wood");
      for (const x of [1.72, 3.08]) k.box("#4a2418", [x, 1.28, Z + .06], [.12, 2.56, .20], "wood"); k.box("#4a2418", [2.4, 2.56, Z + .06], [1.48, .12, .20], "wood");
      sign("កាហ្វេភ្នំពេញ", 2.1, .46, -.52, 3.30, Z + .20, 0, "#4a1420", "#ffe498", "#ffbd59", .30);
      // Bamboo lamps in the shape of fish traps
      for (const [lx, lz, ly] of [[-1.72, -.9, 2.95], [1.86, -.9, 2.95]]) {
        k.cyl("#1e1824", [lx, 3.95, lz], .010, .010, 1.7); k.cyl("#c98d4a", [lx, ly + .16, lz], .07, .17, .20, "wood"); k.cyl("#dca45c", [lx, ly - .02, lz], .17, .19, .18, "wood"); k.cyl("#c98d4a", [lx, ly - .17, lz], .19, .11, .14, "wood");
        bulb(lx, ly - .22, lz, .07, "#ffdb8a", 1.25);
      }
      for (const px of [-3.0, 3.75]) { k.cyl("#b85c34", [px, .32, -1.75], .30, .22, .64, "skinrough"); k.ball("#2c7a42", [px, .98, -1.75], .46, [1.05, 1.3, 1.05], "leaf"); }
      // Their table, with lotus flowers in the middle
      k.box("#9e6036", [0, .82, -.35], [1.30, .07, .84], "wood"); k.cyl("#2c2636", [0, .41, -.35], .08, .12, .82, "gloss"); k.cyl("#2c2636", [0, .03, -.35], .36, .38, .06, "gloss");
      k.cyl("#3a7f9c", [0, .97, -.52], .07, .05, .22, "gloss");
      for (const [a, h] of [[.3, .30], [2.4, .22], [4.4, .26]]) { const lx = .07 * cos(a), lz = -.52 + .05 * sin(a); k.cyl("#3a8a48", [lx, 1.06 + h / 2, lz], .008, .008, h); for (let q = 0; q < 6; q++) k.add(new THREE.SphereGeometry(.05, 8, 6), q % 2 ? "#ff8cb8" : "#ef5c94", [lx + .035 * cos(q * 1.05), 1.08 + h, lz + .035 * sin(q * 1.05)], [0, -q * 1.05, .55], [.5, 1.35, .7], "gloss"); }
      for (const gx of [-.38, .38]) { k.cyl("#8e5a34", [gx, .97, -.20], .060, .048, .22, "gloss"); k.cyl("#e8f6ff", [gx, .865, -.20], .09, .09, .012, "gloss"); k.cyl("#2ca880", [gx + .02, 1.16, -.20], .007, .007, .22, "plain", [0, 0, -.16]); }
      const seat = kk => { kk.box("#7c4628", [0, .48, 0], [.46, .06, .46], "wood"); for (const a of [-.18, .18]) for (const b of [-.18, .18]) kk.box("#4a2a1c", [a, .24, b], [.05, .48, .05], "wood"); };
      k.move(-.98, 0, -.35, 0, () => { seat(k); k.box("#7c4628", [0, .88, -.24], [.44, .74, .05], "wood"); });
      const ck = new Kit(); seat(ck); ck.box("#7c4628", [0, .88, -.24], [.44, .74, .05], "wood"); ck.build(chair); chair.position.set(cx + .98, 0, -.35); all.add(chair);
      string(V(-4.4, 3.02, -2.2), V(4.4, 3.02, -2.2), .10, .52);
      light(0, 2.7, 1.2, "#ffc47c", 11, 12); light(-2.0, 2.3, -.6, "#ffb468", 8, 9); light(2.0, 2.3, -.6, "#ffb468", 8, 9);
      // The street outside the window
      k.box("#2a2836", [0, 1.35, -7.4], [.10, 2.7, .10], "gloss"); k.ball("#ffe2a0", [0, 2.8, -7.4], .16, 1, "glow:1.8"); bulb(0, 2.8, -7.4, .07, "#ffd890", 2.0); light(-1.2, 2.6, -5.0, "#ffb868", 9, 8);
    });
    // Angkor Wat picture, cloth on the table, clock
    all.add(panel(3.5, .92, (g, W, H) => {
      const q = g.createLinearGradient(0, 0, 0, H); q.addColorStop(0, "#5a1c3a"); q.addColorStop(.6, "#e0703a"); q.addColorStop(1, "#ffc860"); g.fillStyle = q; g.fillRect(0, 0, W, H);
      g.fillStyle = "#fff0b8"; g.beginPath(); g.arc(W * .5, H * .52, H * .30, 0, 7); g.fill(); thnot(g, W * .10, H * .93, H * .72, "#2a0f1e"); thnot(g, W * .90, H * .93, H * .64, "#2a0f1e"); thnot(g, W * .18, H * .93, H * .48, "#2a0f1e");
      angkor(g, W / 2, H * .92, H / 145, "#2a0f1e"); g.fillStyle = "#2a0f1e"; g.fillRect(0, H * .91, W, H); g.strokeStyle = "#f5c23e"; g.lineWidth = H * .08; g.strokeRect(0, 0, W, H);
    }, { px: 240, glow: .22, x: cx - .45, y: 4.12, z: Z + .16 }));
    all.add(panel(1.34, .40, (g, W, H) => krama(g, W, H, "#c8242f", 7), { px: 300, glow: .05, x: cx, y: .862, z: -.24, rx: -PI / 2 }));
    all.add(panel(1.34, .17, (g, W, H) => krama(g, W, H, "#c8242f", 3), { px: 300, glow: .05, x: cx, y: .775, z: .075 }));
    all.add(panel(.74, .74, (g, W, H) => {
      g.fillStyle = "#fff8ec"; g.beginPath(); g.arc(W / 2, H / 2, W * .46, 0, 7); g.fill(); g.strokeStyle = "#c8902c"; g.lineWidth = 15; g.stroke();
      for (let i = 0; i < 12; i++) { const a = i * PI / 6; g.strokeStyle = "#2b1c24"; g.lineWidth = i % 3 === 0 ? 7 : 3; g.beginPath(); g.moveTo(W / 2 + W * .35 * cos(a), H / 2 + W * .35 * sin(a)); g.lineTo(W / 2 + W * .42 * cos(a), H / 2 + W * .42 * sin(a)); g.stroke(); }
    }, { px: 260, glow: .30, clear: true, x: cx + 1.08, y: 3.36, z: Z + .18 }));
    clockHour.position.y = .075; clockMin.position.y = .12; clockPivotH.add(clockHour); clockPivotM.add(clockMin);
    clockPivotH.position.set(cx + 1.08, 3.36, Z + .21); clockPivotM.position.set(cx + 1.08, 3.36, Z + .23); all.add(clockPivotH, clockPivotM);
    // Ice in the two glasses: it melts while he waits
    for (const gx of [-.38, .38]) { const g = new THREE.Group(), q = new Kit(); for (let i = 0; i < 5; i++) q.box("#eefaff", [.032 * cos(i * 2.4), .02 + i * .017, .032 * sin(i * 2.4)], [.045, .045, .045], "gloss", [i, i * .7, .3]); q.build(g); g.position.set(cx + gx, 1.06, -.20); all.add(g); ice.push(g); }
    // Glass door that opens to the street
    { const q = new Kit(); for (const x of [.05, 1.19]) q.box("#7c3a22", [x, 1.25, 0], [.10, 2.46, .06], "wood"); for (const y of [.12, 1.05, 2.42]) q.box("#7c3a22", [.62, y, 0], [1.2, .14, .06], "wood"); q.cyl("#f5c23e", [1.08, 1.25, .06], .02, .02, .34, "gold"); q.build(door); door.position.set(cx + 1.78, 0, Z + .02); all.add(door); }
    // The sky and the street far away: morning, evening and night, one over the other
    const bg = (a, b, c, sil, lit, stars) => {
      const cv = document.createElement("canvas"); cv.width = 2048; cv.height = 1024; const g = cv.getContext("2d"), q = g.createLinearGradient(0, 0, 0, 900); q.addColorStop(0, a); q.addColorStop(.6, b); q.addColorStop(1, c); g.fillStyle = q; g.fillRect(0, 0, 2048, 1024);
      const r = rng(5); if (stars) for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(255,240,210,${r(.2, .9)})`; g.fillRect(r(0, 2048), r(0, 520), 3, 3); }
      g.fillStyle = sil[0]; for (let x = -40; x < 2080; x += r(90, 150)) { const h = r(150, 330); g.fillRect(x, 900 - h, r(100, 150), h + 200); }
      if (lit) for (let i = 0; i < 90; i++) { g.fillStyle = r() > .4 ? "rgba(255,205,120,.85)" : "rgba(255,150,170,.7)"; g.fillRect(r(0, 2048), r(640, 860), 12, 18); }
      angkor(g, 1330, 880, 1.5, sil[1]); thnot(g, 640, 940, 430, sil[1]); thnot(g, 800, 940, 330, sil[1]); thnot(g, 1660, 940, 400, sil[1]); thnot(g, 330, 940, 360, sil[1]); g.fillStyle = sil[1]; g.fillRect(0, 880, 2048, 200);
      const map = new THREE.CanvasTexture(cv); map.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(20, 10), new THREE.MeshBasicMaterial({ map, fog: false, transparent: true })); m.position.set(cx - .6, 3.3, -12 + skies.length * .05); m.renderOrder = -5 + skies.length; m.layers.set(1); all.add(m); skies.push(m);
    };
    bg("#7cc4f4", "#c8e8f8", "#fff0cc", ["#b9c4cc", "#6d8a84"]); bg("#5a3a86", "#f0713e", "#ffd06a", ["#8a3f52", "#3a1530"], true); bg("#060a24", "#141c4c", "#33306c", ["#12143a", "#080a20"], true, true);
  }

  k.build(all);

  // ---------- Animated Illuminated Khmer Chaktomuk River Cruise Boat! ----------
  const boat = new THREE.Group();
  {
    const bk = new Kit();
    bk.box("#683622", [0, .42, 0], [6.4, .82, 1.9], "wood");
    bk.box("#9e5430", [0, .92, 0], [5.4, .22, 1.85], "wood");
    bk.box("#ffd274", [0, 1.52, 0], [4.4, .92, 1.4], "glow:.75");
    bk.box("#7c222a", [0, 2.15, 0], [5.6, .16, 2.05], "wood");
    bk.box("#e67822", [0, 2.48, 0], [4.8, .38, 1.75], "tile");
    bk.build(boat);
    // Warm boat hull fairy bulbs
    for (let i = -3; i <= 3; i++) {
      const m = new THREE.Mesh(new THREE.SphereGeometry(.075, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffe596" }));
      m.position.set(i * .78, 2.05, .98); m.layers.set(1); boat.add(m);
    }
    boat.position.set(-14, WATER + .1, 25.5);
    all.add(boat);
  }

  // ---------- Floating River Lotus Candles & Drifting Sky Lanterns ----------
  const lotus = new THREE.Group();
  {
    const L = new Kit();
    for (let r = 0; r < 2; r++) for (let i = 0; i < 8; i++) {
      const a = i * PI / 4 + r * .4;
      L.add(new THREE.SphereGeometry(.12, 8, 6), r ? "#ff8cb8" : "#e2437c", [(.24 - r * .06) * cos(a), .09 + r * .05, (.24 - r * .06) * sin(a)], [0, -a, .78 + r * .2], [.42, 1.3, .75], "gloss");
    }
    L.cyl("#2c884e", [0, .01, 0], .38, .36, .03, "leaf", undefined, 16);
    L.cyl("#fff0c8", [0, .24, 0], .024, .024, .16);
    const G = L.build(new THREE.Group());
    const list = [];
    for (let i = 0; i < 34; i++) list.push([R(-14, 14), R(10.8, 30), R(.75, 1.35), R(0, 6)]);
    list.push([2.0, 17.5, 1.4, 1], [-2.2, 19.2, 1.3, 2], [.3, 21.8, 1.45, .5]);
    lotus.userData.list = list;
    for (const [x, z, s, a] of list) {
      const c = G.clone(); c.position.set(x, WATER + .02, z); c.rotation.y = a; c.scale.setScalar(s);
      lotus.add(c);
      halos.push([V(x, WATER + .42 * s, z), .50, "#ffb35c"]);
      bulbs.push([V(x, WATER + .38 * s, z), .036, "#ffcf80"]);
    }
    all.add(lotus);
  }

  // Drifting warm golden Khmer sky lanterns rising softly in the night sky!
  const skyLanterns = new THREE.Group();
  const slList = [];
  {
    const lm = new THREE.MeshBasicMaterial({ color: "#ffb85a" });
    const geo = new THREE.CylinderGeometry(.22, .15, .42, 10);
    for (let i = 0; i < 24; i++) {
      const m = new THREE.Mesh(geo, lm);
      m.layers.set(1);
      const bx = R(-20, 20), by = R(5, 19), bz = R(-30, -8), sp = R(.18, .42), ph = R(0, 6.28);
      slList.push([m, bx, by, bz, sp, ph]);
      skyLanterns.add(m);
    }
    all.add(skyLanterns);
  }

  // ---------- Warm Grill Steam Shader at Uncle's Cart ----------
  const disc = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    q.addColorStop(0, "rgba(255,255,255,.92)"); q.addColorStop(.26, "rgba(255,255,255,.28)"); q.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = q; g.fillRect(0, 0, 128, 128);
    return new THREE.CanvasTexture(c);
  })();
  const steamGeo = new THREE.BufferGeometry();
  const sPos = [], sPhase = [];
  for (let i = 0; i < 22; i++) { sPos.push(C.cart[0] - .2 + R(-.4, .4), 1.38, C.cart[1] + R(-.4, .4)); sPhase.push(R(0, 1)); }
  steamGeo.setAttribute("position", new THREE.Float32BufferAttribute(sPos, 3));
  steamGeo.setAttribute("phase", new THREE.Float32BufferAttribute(sPhase, 1));
  const steamMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { T: { value: 0 }, map: { value: disc } },
    vertexShader: `attribute float phase; uniform float T; varying float a; void main(){ float u=fract(T*.28+phase); vec3 p=position+vec3(sin(u*6.28+phase*9.)*.16,u*1.8,cos(u*4.+phase*7.)*.12); a=sin(u*3.14159)*.18; vec4 q=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; gl_PointSize=(.46+u*.85)*projectionMatrix[1][1]*960./-q.z; }`,
    fragmentShader: `uniform sampler2D map; varying float a; void main(){ gl_FragColor=vec4(vec3(1.,.86,.68)*texture2D(map,gl_PointCoord).a*a,1.); }`,
  });
  const steam = new THREE.Points(steamGeo, steamMat); steam.layers.set(1); steam.frustumCulled = false; 

  // ---------- Instanced Bulbs, Additive Halos, Foliage Leaves ----------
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

  const lf = new THREE.InstancedMesh(leafGeo, paint("leaf", { two: true }), leaves.length), q4 = new THREE.Quaternion(), G3 = ["#2b743e", "#378a4a", "#246438", "#509a4a"].map(c => new THREE.Color(c));
  lf.castShadow = false; lf.receiveShadow = true; lf.frustumCulled = false;
  leaves.forEach(([x, y, z, a, b, c, s, i], n) => {
    m4.compose(V(x, y, z), q4.setFromEuler(new THREE.Euler(b, a, c)), V(s, s, s));
    lf.setMatrixAt(n, m4); lf.setColorAt(n, G3[(n + i) % 4]);
  });
  lf.layers.set(1); all.add(lf);

  const on1 = hp.attributes.on;
  return {
    all, door, chair, ice, skies, mons, boat, clockPivotH, clockPivotM, beams, lights,
    update(t, { palaceGlow = 1, hours = 8, open = 0, melt = 0, eve = 0, night = 0, screens = 1, lampK = 1 } = {}) {
      steamMat.uniforms.T.value = t;
      bulbs.forEach(([p, r, c], i) => {
        const f = .92 + .08 * sin(t * 3.0 + i * 1.6);
        bm.setColorAt(i, col.set(c).multiplyScalar(.16 + 3.4 * f));
      });
      bm.instanceColor.needsUpdate = true;
      for (let i = 0; i < halos.length; i++) on1.setX(i, 1);
      on1.needsUpdate = true;
      lights.forEach(l => { l.intensity = lampK * l.userData.i * (.97 + .03 * sin(t * 7 + l.position.x)); });
      beams.forEach((b, i) => { b.material.uniforms.k.value = palaceGlow * (.88 + .12 * sin(t * 1.3 + i)); });
      // Cruise boat drifts serenely along the Chaktomuk River
      boat.position.x = -16 + ((t * .42) % 34);
      boat.position.y = WATER + .10 + .035 * sin(t * 1.8);
      boat.rotation.z = .018 * sin(t * 1.4);
      // Floating river lotus lamps
      lotus.children.forEach((c, i) => {
        const [x, z, s, a] = lotus.userData.list[i];
        c.position.y = WATER + .02 + .024 * sin(t * 1.5 + a * 3);
        c.rotation.y = a + t * .06;
      });
      // Sky lanterns gently rising above the Palace & river
      for (const [m, bx, by, bz, sp, ph] of slList) {
        const u = ((by + t * sp) - 5) % 18;
        m.position.set(bx + .45 * sin(t * .6 + ph), 5 + u, bz + .35 * cos(t * .5 + ph));
      }
      // Animated café clock hands (6:00 PM -> 8:30 PM during Dec 14 flashback!)
      const hrs = hours; door.rotation.y = -1.35 * open;
      ice.forEach(g => { const u = max(.02, 1 - melt); g.scale.set(.4 + .6 * u, u, .4 + .6 * u); g.visible = melt < .97; });
      skies[1].material.opacity = eve; skies[2].material.opacity = night; skies[1].visible = eve > .002; skies[2].visible = night > .002;
      mons.forEach(m => { m.material.emissiveIntensity = .52 * screens; m.material.color.setScalar(.04 + .96 * screens); });
      clockPivotH.rotation.z = -(hrs / 12) * 2 * PI;
      clockPivotM.rotation.z = -(hrs % 1) * 2 * PI;
    },
  };
}
