// Loads the big shared map (_village-map) and dresses it with the engine's materials.
import { addBeyond } from "./beyond.js";
import { addBadminton, OUT } from "./badminton.js";
import * as THREE from "three";
import { makeGrass } from "./grass.js";
import { real, PLAIN_GROUND, smooth, leafSize, makeLeaves, partLeaves, makeTurf } from "./real.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { V, surface, waterSurface, runningWater, kindOf } from "./engine.js";
import { PLACES } from "./places.js";
import { registerPlace } from "./world.js";
import { build, glowPainted } from "./build.js";

// The year on the New Year signs and the big shining numbers of the map. Next year: change only this word.
export const YEAR = "២០២៧";
// Khmer words on the signs: [words, board, letters]
const S = { mart: ["ម៉ាត", "#d8342f", "#fff3c4"], phone: ["លក់ទូរស័ព្ទ", "#2a62c8", "#ffffff"], barber: ["កាត់សក់", "#e6f0f4", "#c22c3a"], noodle: ["គុយទាវ", "#b3202c", "#ffe08a"], clothes: ["សម្លៀកបំពាក់", "#e0558c", "#fff4fa"], pharmacy: ["ឱសថស្ថាន", "#f4fbf6", "#168a5a"], tea: ["តែទឹកដោះគោ", "#f2c9a0", "#5b3424"], books: ["បណ្ណាគារ", "#2f6b52", "#fff3c4"], repair: ["ជួសជុលម៉ូតូ", "#f2b63a", "#2a1c26"], coffee: ["កាហ្វេ", "#5b3424", "#fff1d0"] };
const NIGHT = { fruit: ["ផ្លែឈើស្រស់", "#2f7a3c", "#fff3c4"], sugarcane: ["ទឹកអំពៅ", "#1d4f22", "#ffe9a0"], milktea: ["តែទឹកដោះគោ", "#5b2f6e", "#ffe9f6"], icecream: ["ការ៉េម", "#a82c62", "#ffe9f6"], krama: ["ក្រមាខ្មែរ", "#a32433", "#ffe08a"], toys: ["តុក្កតា", "#8f3a10", "#ffe9a0"], grill: ["សាច់អាំង", "#8f1d30", "#ffe08a"], flowers: ["ហាងផ្កា", "#c2407e", "#ffffff"], shakes: ["ទឹកក្រឡុក", "#0f4360", "#ffe9a0"], sweets: ["បង្អែមខ្មែរ", "#8f1d30", "#ffe08a"], bread: ["នំប៉័ង", "#b8661f", "#fff3c4"], fried: ["ប្រហិតបំពង", "#c23a22", "#fff3c4"], phones: ["ទូរស័ព្ទ", "#1f2b5c", "#8fe3ff"], noodles: ["មីឆា", "#b3202c", "#ffe08a"], shirts: ["សម្លៀកបំពាក់", "#5b3f9e", "#ffffff"], shoes: ["ស្បែកជើង", "#24539c", "#ffffff"], bags: ["កាបូប មួក", "#2f6b52", "#fff3c4"], insects: ["ចង្រិតបំពង", "#5b3424", "#ffe08a"], corn: ["ពោតអាំង", "#7a4c0a", "#fff3c4"], seafood: ["គ្រឿងសមុទ្រ", "#14608a", "#ffffff"], darts: ["បាញ់ប៉ោងប៉ោង", "#24539c", "#ffe08a"], rings: ["បោះកង", "#c2407e", "#fff3c4"] };
const RIVER_SIGNS = { sign_cr_noodle: ["គុយទាវ តាមផ្លូវ", "#1c6a66", "#ffe9a0"], sign_nr_fortune: ["មើលជោគជតា", "#4a2a7e", "#ffe08a"], sign_nr_ghost: ["ខ្មោច", "#1b1426", "#8fffc9"], sign_nr_arcade: ["ហ្គេម", "#14206b", "#8fe3ff"], sign_nr_massage: ["ម៉ាស្សាជើង", "#8f1d30", "#ffe08a"] };
export const SIGNS = {
  sign_market: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_market_back: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_coffee: ["កាហ្វេ", "#5b3424", "#fff1d0"], sign_school: ["សាលាបឋមសិក្សា", "#24539c", "#ffffff"], sign_pagoda: ["វត្តភូមិ", "#8f1d30", "#ffd76a"],
  sign_bridge: ["ស្ពានស្នេហ៍", "#a32433", "#ffe08a"], sign_bridge_back: ["ស្ពានស្នេហ៍", "#a32433", "#ffe08a"], sign_cafe_town: ["កាហ្វេ", "#2b2430", "#fff1d0"], sign_university: ["សាកលវិទ្យាល័យ", "#24539c", "#ffe9a0"], sign_university_gate: ["សាកលវិទ្យាល័យ", "#24539c", "#ffe9a0"], sign_hospital: ["មន្ទីរពេទ្យ", "#1f7fa8", "#ffffff"], sign_rooms: ["បន្ទប់ជួល", "#f2702a", "#ffffff"],
  sign_festival: ["សួស្តីឆ្នាំថ្មី " + YEAR, "#a32433", "#ffe08a"], sign_festival_gate: ["សួស្តីឆ្នាំថ្មី", "#a32433", "#ffe08a"], sign_fest_shirts: ["អាវ ខោ មួក", "#24539c", "#ffffff"], sign_fest_fruit: ["ផ្លែឈើស្រស់", "#2f7a3c", "#fff3c4"], sign_fest_noodle: ["គុយទាវភូមិយើង", "#b3202c", "#ffe08a"], sign_fest_lantern: ["គោមឆ្នាំថ្មី", "#e0752a", "#fff3c4"], sign_fest_grill: ["សាច់អាំង ពោតអាំង", "#8f1d30", "#ffe08a"], sign_fest_drinks: ["ទឹកដូង ទឹកអំពៅ", "#1f7fa8", "#ffffff"],
  sign_river_drinks: ["ភេសជ្ជៈត្រជាក់", "#1f7fa8", "#ffffff"], sign_river_grill: ["សាច់ចង្កាក់", "#8f1d30", "#ffe08a"], sign_cafe_pp: ["កាហ្វេភ្នំពេញ", "#381c22", "#ffe498"], sign_cafe_pp_in: ["កាហ្វេភ្នំពេញ", "#381c22", "#ffe498"], sign_code_calendar: ["១ មករា", "#a3202e", "#fff3d8"],
  sign_shop_noodle_2: ["បាយឡុកឡាក់ អាលាភ", "#b3202c", "#ffe08a"], sign_night_market_back: ["ផ្សាររាត្រី", "#a32433", "#ffe08a"], sign_night_stall_1: ["តូបជួល", "#3a4a5c", "#ffffff"], sign_night_stall_2: ["តូបជួល", "#3a4a5c", "#ffffff"], sign_night_stall_3: ["តូបជួល", "#3a4a5c", "#ffffff"], sign_night_stall_4: ["តូបជួល", "#3a4a5c", "#ffffff"], sign_night_market: ["ផ្សាររាត្រី", "#a32433", "#ffe08a"], sign_wedding: ["សិរីមង្គលអាពាហ៍ពិពាហ៍", "#b3202c", "#ffe08a"], sign_bus: ["ស្ថានីយឡានក្រុង", "#2a62c8", "#ffffff"], sign_petrol: ["ស្ថានីយប្រេង", "#d8342f", "#ffffff"],
};
const MOVES = /^(ride_|tuktuk_|car_\d|bus_0|motorbike|bicycle|boat|ox_cart|cow|chicken|buffalo|football$|house_.*door|kitchen_table|cafe_chair|ice_cart|flag$|ceiling_)/;
const TREE = /^(decor_(palm|tree|bush|bamboo_clump)|palm|tree|banana|big_tree|bush|town_(palm|coco|tree|bush))/;

// The map file keeps points as small whole numbers (see shrink() in build_village.py). This makes them metres again.
export function unpackMap(root) { const done = new Set(); root.traverse(o => { const g = o.geometry, q = g?.userData.q; if (!q || done.has(g)) return; done.add(g); const a = g.attributes.position, d = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) for (let k = 0; k < 3; k++) d[i * 3 + k] = a.array[i * 3 + k] * q[k] + q[k + 3]; g.setAttribute("position", new THREE.BufferAttribute(d, 3)); g.computeBoundingBox(); g.computeBoundingSphere(); }); return root; }
export async function loadMap(world, url = "assets/village.glb") {
  const [, , gltf, added, court] = await Promise.all([
    document.fonts.load("60px KKoulen", "ផ្សារ"), document.fonts.load("700 60px KBat", "ផ្សារ"),
    new GLTFLoader().loadAsync(url), fetch("added-places.json").then(r => r.ok ? r.json() : {}).catch(() => ({})),
    new GLTFLoader().loadAsync("assets/badminton_court.glb"),
  ]);
  const root = unpackMap(gltf.scene), mats = new Map(), glow = [], chunks = new Map(), solid = [], grounds = [], soft = [], hang = [], crowns = []; addBeyond(root); root.updateMatrixWorld(true);
  const top = o => { while (o.parent && o.parent !== root) o = o.parent; return o; }, all = []; root.traverse(o => { if (o.isMesh) all.push(o); });
  const matOf = (old, sway) => {
    const n = old.name, key = n + sway; if (mats.has(key)) return mats.get(key); let m, map = PLAIN_GROUND.test(n) ? null : old.map; if (map) map.anisotropy = 16; const c = map ? "#fff" : real(n, old.color);
    if (/^water_/.test(n)) m = runningWater(n.slice(6)); else if (/water/.test(n)) m = waterSurface(n === "water" ? "#1f7c96" : n === "pond_water" ? "#1c4a42" : "#4b9088", n === "pond_water");
    else if (n === "lamp") { m = surface("plain", { color: "#ffe2a8", emissive: "#ffc873", rough: .5 }); glow.push([m, L => .25 + 1.9 * L.lamps]); }
    else if (/^lantern/.test(n)) { m = surface("plain", { color: c, emissive: "#" + old.color.getHexString(), rim: .3 }); { const k = /white|gold/.test(n) ? .75 : 2.1; glow.push([m, L => .22 + k * L.lamps]); } }
    else if (/^lit_/.test(n)) { m = surface("plaster", { color: c, two: old.side === 2, emissive: "#" + old.color.getHexString() }); glow.push([m, L => .03 + .42 * L.lamps]); }      // walls with lamps on them
    else if (/^neon_/.test(n)) { m = surface("plain", { color: c, emissive: "#" + old.color.getHexString() }); glow.push([m, L => .42 + 1.5 * L.lamps * L.lamps]); }
    else if (/^coat_/.test(n)) m = surface("coat", { color: c, metal: .22, rough: .30, rim: .42, coat: 1 });      // paint of cars and bicycles
    else if (n === "window") { m = surface("metal", { color: "#2a343c", rough: .07, metal: .1, emissive: "#ffc06a", rim: .1 }); m.envMapIntensity = 1.5; glow.push([m, L => { m.emissive.set(L.pane || "#ffc06a"); return L.window; }]); }
    else if (n === "screen") { m = new THREE.MeshStandardMaterial({ color: "#244", emissive: "#6cc4ff", emissiveIntensity: .95 }); }
    else m = surface(kindOf(n), { color: c, map, two: old.side === 2, sway, metal: n === "chrome" || n === "spoke" ? .95 : n === "tyre" ? 0 : n === "gold" || n === "metal" ? .82 : n === "glass" ? .3 : /^(naga_gold|naga_deep|temple_gold)$/.test(n) ? .75 : 0 });
    m.name = n; mats.set(key, m); return m;
  };
  let id = 1000; const tall = [], parts = new Map(), small = new Set(), stalls = new Map(), { max } = Math; const ids = new Map(), M4 = new THREE.Matrix4(), moving = [];
  const clean = (g, pid) => { const n = g.attributes.position.count; for (const k of Object.keys(g.attributes)) if (!/^(position|normal|uv)$/.test(k)) g.deleteAttribute(k); if (!g.attributes.uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * 2), 2)); g.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(n).fill(pid), 1)); return g; };
  const plain = g => { const o = new THREE.BufferGeometry(); for (const k of ["position", "normal", "uv"]) { const a = g.attributes[k]; if (!a) continue; const d = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) d[i * a.itemSize + j] = a.getComponent(i, j); o.setAttribute(k, new THREE.BufferAttribute(d, a.itemSize)); } if (g.index) o.setIndex(new THREE.BufferAttribute(new Uint32Array(g.index.array), 1)); return o; };
  { const d = "០១២៣៤៥៦៧៨៩", one = new Map(), nums = []; root.updateMatrixWorld(true); for (const o of all) { const q = /^decor_number_(\d)_(\d+)$/.exec(top(o).name); if (!q) continue; if (+q[2] < 500) { if (!one.has(q[1])) one.set(q[1], new Map()); one.get(q[1]).set(o.material.name, o.geometry); } else nums.push([+q[2], o]); }
    const order = [...new Set(nums.map(q => q[0]))].sort((a, b) => a - b); for (const [n, o] of nums) { const want = d.indexOf(YEAR[order.indexOf(n) % 4]), g = one.get(String(want))?.get(o.material.name); if (g) o.geometry = g; } }      // the big numbers on the map follow YEAR
  for (const o of all) {
    const t = top(o), name = t.name; if (/^sign_/.test(o.name) && !/frame/.test(o.name)) continue; if (!ids.has(t)) { ids.set(t, [++id, 0]); if (/^decor_(flags|lanterns|lights)/.test(name)) hang.push([id, new THREE.Box3().setFromObject(t).expandByScalar(1.6)]); { const q = new THREE.Box3().setFromObject(t), y = q.max.y - q.min.y; let leafy = false; t.traverse(k => { if (/^(leaf|palm|petal)/.test(k.material?.name || "")) leafy = true; }); if (leafy && y > 3.5 && q.max.x - q.min.x < 30) crowns.push(q.expandByVector(V(1, 1.8, 1))); } const z = new THREE.Box3().setFromObject(t).getSize(V()); if ((max(z.x, z.z) < 4.7 && z.y < 6.5 && !/^(house|stall|shop|arch|gate|stupa|stage|slide|swing|decor_alley_wall|decor_(stall|sell)_)/.test(name)) || max(z.x, z.z) < 2.7 || /bridge_rail|railing/.test(name)) small.add(id); if (small.has(id) && z.y > .75) { const b = new THREE.Box3().setFromObject(t); tall.push([id, b.getCenter(V()), max(z.x, z.z) / 2]); } } const pid = /^country_(dirt|asphalt|link|ponds)/.test(name) ? 999 : ids.get(t)[0] + .04 * (ids.get(t)[1]++ % 20);
    if (/^(decor_(stall|sell|alley)_|sign_(nm|night_stall)_.*frame)/.test(name) && !stalls.has(ids.get(t)[0])) stalls.set(ids.get(t)[0], { box: new THREE.Box3().setFromObject(t), signs: [] });
    const flap = /^decor_(flags|laundry|flagpole)/.test(name), sway = flap || TREE.test(name) && !/trunk/.test(o.material.name), ground = /^(grass.*|dirt|yard|bank|hill.*|asphalt|paint_white)$/.test(o.material.name);
    // keep one of every thing, so a story can put it anywhere ("props")
    const kind = name.replace(/^decor_/, "").replace(/_\d+$/, ""); if (!parts.has(kind)) parts.set(kind, { t, list: [] }); if (parts.get(kind).t === t) parts.get(kind).list.push([clean(plain(o.geometry), 0), matOf(o.material, false), t.matrixWorld.clone().invert().multiply(o.matrixWorld), leafSize(name, o.material.name), real(o.material.name, o.material.color)]);
    if (MOVES.test(name)) { o.geometry = clean(plain(o.geometry), pid); o.material = matOf(o.material, false); o.castShadow = o.receiveShadow = true; if (!moving.includes(t)) moving.push(t); continue; }
    const g = clean(plain(o.geometry), pid); g.applyMatrix4(o.matrixWorld);
    // the same shape again, one by one, only for asking "is something in the way?"
    if (!/water/.test(o.material.name) && !/^decor_(tuft|flowers|rocks|flags|lanterns|lights|shoes)/.test(name)) { const q = new THREE.Mesh(g); q.userData.pid = Math.floor(pid + .001); q.userData.mat = matOf(o.material, false); q.material.side = 2; const hard_ = !sway && !/^(lamp|power|night_lights)/.test(name) && !/^(cloth|leaf|palm|rice|petal|pink_cloth|gold_cloth|stem)/.test(o.material.name); if (ground || !/^decor_/.test(name)) if (!sway) grounds.push(q); if (!ground || /^mountain_/.test(name)) (hard_ ? solid : soft).push(q); } const n = g.attributes.position.count, sw = new Float32Array(n * 2);
    if (sway) { const ph = (t.position.x * 1.7 + t.position.z) % 6.28; for (let i = 0; i < n; i++) { sw[i * 2] = flap ? .03 * (/petal|cloth/.test(o.material.name) ? 1 : 0) : .011 * Math.max(0, g.attributes.position.getY(i) - t.position.y - .6); sw[i * 2 + 1] = ph; } } g.setAttribute("sway", new THREE.BufferAttribute(sw, 2));
    const e = o.matrixWorld.elements, far = /^(ground|hills|river_water)/.test(name), cx = far ? "g" : Math.floor(e[12] / 36), cz = far ? name : Math.floor(e[14] / 36), leaf = leafSize(name, o.material.name), key = [cx, cz, o.material.name, sway, leaf].join("|");
    if (!chunks.has(key)) chunks.set(key, { leaf, cell: cx + "|" + cz, name: o.material.name, color: o.material.color, list: [], mat: matOf(o.material, sway), ground, hard: !sway && !/^(lamp|power|night_lights|cloth)/.test(name) && !/^(cloth|leaf|palm|rice|pink_cloth|gold_cloth)/.test(o.material.name) }); chunks.get(key).list.push(g);
  }
  const fixed = new THREE.Group(), leafy = [];
  for (const { list, mat, ground, hard, leaf, cell, name, color } of chunks.values()) { const idx = list.every(g => g.index), m = new THREE.Mesh(mergeGeometries(idx ? list : list.map(g => g.index ? g.toNonIndexed() : g)), mat); if (/^(hill|rock|grass_(hi|deep))/.test(name) || name === "grass") smooth(m.geometry, .25); if (leaf) leafy.push({ geo: m.geometry, size: leaf, color: real(name, color), cell, name }); if (leaf) continue; m.castShadow = !ground && !/water/.test(mat.name); m.receiveShadow = true; fixed.add(m); }
  const marks = new Map(), lamps = []; root.traverse(o => { if (!o.isMesh || /^sign_/.test(o.name)) marks.set(o.name, o); if (/^lamp_\d+$/.test(o.name)) lamps.push(o.getWorldPosition(V())); });
  const addedSigns = {};
  for (const d of Object.values(added || {})) if (d.sign && d.spot) addedSigns[d.spot.replace(/^spot_/, "sign_")] = Array.isArray(d.sign) ? d.sign : [d.sign, "#a32433", "#ffe08a"];
  const signs = [], paintedSigns = new Set(); for (const o of all) { if (!/^sign_/.test(o.name) || /frame/.test(o.name)) continue; const d = addedSigns[o.name] || SIGNS[o.name] || RIVER_SIGNS[o.name] || NIGHT[/^sign_nm_(\w+)_\d+$/.exec(o.name)?.[1]] || S[o.name.replace(/^sign_shop_/, "").replace(/_\d+$/, "")]; if (d) { signs.push([o, d]); paintedSigns.add(o.name); } }
  for (const [o, d] of signs) { const m = o.matrixWorld.clone(); o.removeFromParent(); m.decompose(o.position, o.quaternion, o.scale); paintSign(o, d); fixed.add(o); glow.push([o.material, L => L.lamps ? .20 + .26 * L.lamps : .12 /* signs stay easy to read at night */]); }
  for (const s of stalls.values()) { const b = s.box.clone().expandByScalar(.35); s.kin = [...stalls].filter(([, o]) => b.containsPoint(o.box.getCenter(V())) || o.box.containsPoint(s.box.getCenter(V()))).map(([k]) => k); for (const [o] of signs) if (/^sign_(nm|night_stall)_/.test(o.name) && b.containsPoint(o.position)) s.signs.push(o); }
  for (const t of moving) { const m = t.matrixWorld.clone(); t.removeFromParent(); m.decompose(t.position, t.quaternion, t.scale); fixed.add(t); if (!/^(flag|football|chicken)/.test(t.name)) solid.push(t); t.traverse(o => marks.set(o.name, o)); }
  const makePart = n => { const p = parts.get(n), g = new THREE.Group(); if (!p) throw new Error("No part called " + n); for (const [q, m, x, leaf] of p.list) { if (leaf) continue; const o = new THREE.Mesh(q, m); o.applyMatrix4(x); o.castShadow = o.receiveShadow = true; g.add(o); } { const l = p.list.filter(q => q[3]).map(([q, , x, z, c]) => [q.clone().applyMatrix4(x), c, z]), m = l.length && partLeaves(l); if (m) g.add(m); } g.visible = false; world.scene.add(g); return g; };
  // Places added without Blender (added-places.json): empty buildings or free flat land, kept forever for every story and walk.py
  if (added && Object.keys(added).length) {
    const ray = new THREE.Raycaster(), DOWN = V(0, -1, 0), UP = V(0, 1, 0), tag = (g, pid) => { const n = g.attributes.position.count; g.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(n).fill(pid), 1)); if (!g.attributes.sway) g.setAttribute("sway", new THREE.BufferAttribute(new Float32Array(n * 2), 2)); return g; };
    const groundAt = (x, y, z) => { ray.set(V(x, y + 1.5, z), DOWN); ray.near = 0; ray.far = 5; return ray.intersectObjects(grounds, true)[0]?.point.y ?? null; };
    const ceilingAt = (x, y, z) => { ray.set(V(x, y, z), UP); ray.near = 0; ray.far = 6; const h = ray.intersectObjects(solid, true)[0]; return h ? h.point.y : null; };
    const padMat = surface("tile", { color: "#d7d2c8" }), kerbMat = surface("stone", { color: "#b7b0a4" }), woodSign = surface("wood", { color: "#4a2a1e" });
    for (const [name, d] of Object.entries(added)) {
      let spotName = d.spot && marks.has(d.spot) ? d.spot : null, mark = spotName ? marks.get(spotName) : null;
      if (!mark) {
        spotName = "spot_" + name; mark = new THREE.Object3D(); mark.name = spotName;
        const a = d.at || [0, 0, 0], y0 = groundAt(a[0], a[1] ?? 0, a[2]);
        mark.position.set(a[0], y0 ?? a[1] ?? 0, a[2]); mark.rotation.y = (d.yaw || 0) * Math.PI / 180;
        fixed.add(mark); mark.updateMatrixWorld(true); marks.set(spotName, mark);
      }
      const p = mark.getWorldPosition(V()), f = V(0, 0, 1).applyQuaternion(mark.getWorldQuaternion(new THREE.Quaternion())), yaw = Math.atan2(f.x, f.z), r = V(Math.cos(yaw), 0, -Math.sin(yaw));
      const spot = (x, z) => p.clone().addScaledVector(r, x).addScaledVector(f, z);
      if (d.pad) {
        const pid = ++id, ctr = spot(0, -1.55), slab = new THREE.Mesh(tag(new THREE.BoxGeometry(6.8, .08, 5.4), pid), padMat), kerb = new THREE.Mesh(tag(new THREE.BoxGeometry(7.05, .06, 5.65), pid), kerbMat);
        slab.position.set(ctr.x, p.y + .04, ctr.z); slab.rotation.y = yaw; slab.receiveShadow = true; slab.userData.pid = pid;
        kerb.position.set(ctr.x, p.y + .03, ctr.z); kerb.rotation.y = yaw; kerb.receiveShadow = true; kerb.userData.pid = pid;
        fixed.add(slab, kerb); slab.updateMatrixWorld(true); kerb.updateMatrixWorld(true); grounds.push(slab);
        p.y += .08; mark.position.y = p.y; mark.updateMatrixWorld(true);
        const bare = new THREE.Object3D(); bare.position.copy(ctr); bare.scale.set(4.9, 1, 3.9); bare.rotation.y = yaw; fixed.add(bare); bare.updateMatrixWorld(true); marks.set("grassfree_" + (9000 + pid), bare);      // no living grass through the floor of a new place
      }
      const made = build(d.parts || [], { map: { part: makePart }, scene: fixed, sets: {}, spot, yaw, ground: groundAt, water: null, ceiling: ceilingAt, baseY: p.y });
      let roofY = null, roofZ = -2.35;
      for (const o of made) {
        o.g.removeFromParent(); o.g.visible = true; fixed.add(o.g); o.g.updateMatrixWorld(true);
        const myId = ++id;
        o.g.traverse(m => { if (!m.isMesh) return; m.geometry = tag(m.geometry.clone(), myId); m.userData.pid = myId; m.castShadow = m.receiveShadow = true; });
        const b = new THREE.Box3().setFromObject(o.g), z = b.getSize(V());
        if (/^(floor_|stage_floor|mat_|rug_)/.test(o.part)) grounds.push(o.g);
        if (!/^(mat_|rug_|tuft|flowers|rocks|flags|lanterns|lights|shoes|tulip|lotus)/.test(o.part)) solid.push(o.g);
        else if (!/^(mat_|rug_)/.test(o.part)) soft.push(o.g);
        if (max(z.x, z.z) < 2.7 && !/^(wall_|roof_|pillar|canopy|counter|fridge|table|stage|backdrop|small_shop|small_house)/.test(o.part)) { small.add(myId); if (z.y > .75) tall.push([myId, b.getCenter(V()), max(z.x, z.z) / 2]); }
        if (/^(roof_|canopy)/.test(o.part) && b.max.y > 2.0 && b.max.y < 5.0) { roofY = max(roofY ?? 0, b.max.y); roofZ = max(roofZ, o.z + .95); }
        if (o.light && !lamps.some(q => q.distanceTo(o.light) < 3.6)) lamps.push(V(o.light.x, Math.min(o.light.y, p.y + 2.05), o.light.z));
      }
      if (d.sign && !paintedSigns.has(spotName.replace(/^spot_/, "sign_"))) {
        const signData = Array.isArray(d.sign) ? d.sign : [d.sign, "#a32433", "#ffe08a"], pid = ++id, W = 3.2, H = .74;
        const grp = new THREE.Group(), sy = roofY ? roofY + H / 2 + .06 : p.y + 2.75, sz = roofY ? Math.min(-0.6, roofZ) : -2.45, at = spot(0, sz);
        grp.position.set(at.x, sy, at.z); grp.rotation.y = yaw;
        const frame = new THREE.Mesh(tag(new THREE.BoxGeometry(W, H, .09), pid), woodSign); frame.castShadow = frame.receiveShadow = true; frame.userData.pid = pid; grp.add(frame);
        const fg = tag(new THREE.PlaneGeometry(W - .10, H - .10), pid), uv = fg.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
        const face = new THREE.Mesh(fg); face.name = "sign_" + name; face.position.z = .048; face.userData.pid = pid; paintSign(face, signData); face.material.roughness = .96; face.material.color.set("#b5b5b5"); grp.add(face);
        const postH = roofY ? .38 : sy - p.y + .15;
        for (const sx of [-W * .42, W * .42]) {
          const post = new THREE.Mesh(tag(new THREE.BoxGeometry(.10, postH, .10), pid), woodSign);
          post.position.set(sx, -H / 2 - postH / 2 + .05, -.02); post.castShadow = post.receiveShadow = true; post.userData.pid = pid; grp.add(post);
        }
        fixed.add(grp); grp.updateMatrixWorld(true); solid.push(grp); signs.push([face, signData]); marks.set(face.name, face);
        glow.push([face.material, L => L.lamps ? .18 + .16 * L.lamps : .12]);
      }
      const stoveItem = made.find(o => o.part === "stove");
      PLACES[name] = { spot: spotName, far: d.far ?? 8.8, extras: d.extras ?? 2, ...(d.time ? { time: d.time } : {}), ...(d.stove || stoveItem ? { stove: d.stove || [stoveItem.x, stoveItem.z] } : {}), ...(d.room ? { room: true } : {}) };
      registerPlace(name, d);
    }
  }
  // the badminton hall by the town road, the tournament court and the rental desk (badminton.js)
  const badminton = (() => {
    const ray = new THREE.Raycaster(), ground = (x, z) => { ray.set(V(x, 30, z), V(0, -1, 0)); ray.near = 0; ray.far = 60; return ray.intersectObjects(grounds, true)[0]?.point.y ?? null; };
    const B = addBadminton(court, { fixed, solid, grounds, marks, glow, lamps, ground, nextId: () => ++id, year: "២០២៧" }), y = marks.get("spot_badminton_hall").position.y, spot = (x, z) => V(OUT[0] + x, y, OUT[1] + 4.2 + z);
    for (const o of build(B.park, { map: { part: makePart }, scene: fixed, sets: {}, spot, yaw: 0, ground: () => y, water: null, ceiling: () => null, baseY: y })) { const my = ++id; o.g.removeFromParent(); o.g.visible = true; fixed.add(o.g); o.g.traverse(m => { if (!m.isMesh) return; m.geometry = m.geometry.clone(); const n = m.geometry.attributes.position.count; m.geometry.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(n).fill(my), 1)); if (!m.geometry.attributes.sway) m.geometry.setAttribute("sway", new THREE.BufferAttribute(new Float32Array(n * 2), 2)); m.userData.pid = my; m.castShadow = m.receiveShadow = true; }); o.g.updateMatrixWorld(true); solid.push(o.g); small.add(my); }
    return B; })();
  for (const t of moving) if (/^ceiling_/.test(t.name)) t.traverse(o => { o.castShadow = false; });      // the light of the window still comes in
  { // rooms: the floor goes on behind the camera, and a room without a ceiling gets one, so no sky or field is seen from inside
    const ray = new THREE.Raycaster(), hit = (p, d, far) => { ray.set(p, d); ray.near = 0; ray.far = far; return ray.intersectObjects([...grounds, ...solid], true)[0]; };
    fixed.updateMatrixWorld(true);
    for (const [name, P] of Object.entries(PLACES)) { const o = P.room && !P.hall && marks.get(P.spot); if (!o) continue; const p = o.getWorldPosition(V()), h = hit(p.clone().add(V(0, .5, 0)), V(0, -1, 0), 2), f = V(0, 0, 1).applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion()));
      const flat = (y, m, up, w, d, off) => { const g = clean(new THREE.PlaneGeometry(w, d).rotateX(up * -Math.PI / 2), 999), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / 2, uv.getY(i) * d / 2); g.setAttribute("sway", new THREE.BufferAttribute(new Float32Array(uv.count * 2), 2)); const q = new THREE.Mesh(g, m); q.position.copy(p).setY(y).addScaledVector(f, off); q.receiveShadow = true; fixed.add(q); };
      if (h?.object.userData.mat) { let m = h.object.userData.mat; if (/^(cloth|petal|red|blue|f_)/.test(m.name)) { const e = hit(p.clone().addScaledVector(f, 1.9).add(V(0, .5, 0)), V(0, -1, 0), 2); m = e?.object.userData.mat || m; } flat(h.point.y - .03, m, 1, 18, 9, 5); }
      if (!/cabin/.test(name) && !moving.some(t => /^ceiling_/.test(t.name) && Math.hypot(t.position.x - p.x, t.position.z - p.z) < 8) && !hit(p.clone().add(V(0, 1.9, 0)), V(0, 1, 0), 7)) { let H = 2.2; while (H < 6 && hit(p.clone().add(V(0, H, 0)), f.clone().negate(), 9)) H += .1; if (H > 2.4) flat(p.y + H - .06, surface("plaster", { color: P.time === "night" ? "#2b2630" : "#c9c1b2", two: true }), -1, 18, 16, 1); } } }
  world.scene.add(fixed); world.setLamps(lamps); world.onTime(L => { glow.forEach(([m, f]) => { m.emissiveIntensity = f(L); }); glowPainted(); });
  makeGrass(world, marks, world.light); const lite = world.small; window.LEAVES = makeLeaves(world, leafy, lite); makeTurf(world, fixed, lite);
  // the rooms stand in a row far north of the town (z = -400). Outside nobody may see them, so they are drawn only when a scene is indoors
  const indoors = new THREE.Group(); fixed.updateMatrixWorld(true); for (const o of [...fixed.children]) { const b = new THREE.Box3().setFromObject(o); if (!b.isEmpty() && b.max.z < -370 && b.min.z > -440) indoors.add(o); } fixed.add(indoors);
  const get = n => { const o = marks.get(n); if (!o) throw new Error("The map has nothing called " + n); return o; }, doors = new Map();
  return {
    light(props) { const l = props.filter(o => o.light).slice(0, 8).map(o => o.light); world.setLamps(l.length ? [...l, ...lamps] : lamps); },
    fixed, solid, soft, hang, crowns, small, stalls, tall, badminton, movers: moving,
    part: makePart,
     ground: grounds, marks, get, show: on => { fixed.visible = on; }, rooms: on => { indoors.visible = on; }, indoors,
    spot(n) { const o = get(n), p = o.getWorldPosition(V()), f = V(0, 0, 1).applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion())); return { p, yaw: Math.atan2(f.x, f.z) }; },
    sign(n, words) { const o = signs.find(s => s[0].name === n); if (!o) throw new Error("No sign called " + n); paintSign(o[0], [words, o[1][1], o[1][2]]); },
  };
}
function paintSign(board, [text, bg, fg]) {
  const a = board.geometry.attributes.position, p = new THREE.Box3().setFromBufferAttribute(a).getSize(V()), W = 1200, H = Math.round(W * p.y / Math.max(p.x, p.z)), c = document.createElement("canvas"); c.width = W; c.height = H; const g = c.getContext("2d");
  g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = fg; g.lineWidth = 9; g.strokeRect(14, 14, W - 28, H - 28); let s = H * .56; g.textAlign = "center"; g.fillStyle = fg; do { g.font = `${s}px KKoulen`; s -= 3; } while (g.measureText(text).width > W * .84);
  const q = g.measureText(text); g.fillText(text, W / 2, H / 2 + (q.actualBoundingBoxAscent - q.actualBoundingBoxDescent) / 2); const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.flipY = false; map.anisotropy = 16;
  board.material = new THREE.MeshStandardMaterial({ map, emissive: "#fff", emissiveMap: map, emissiveIntensity: .2, roughness: .6 });
}
