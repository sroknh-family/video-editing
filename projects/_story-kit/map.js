// Loads the big shared map (_village-map) and dresses it with the engine's materials.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { V, surface, waterSurface, runningWater, kindOf } from "./engine.js";

// The year on the New Year signs and the big shining numbers of the map. Next year: change only this word.
export const YEAR = "២០២៧";
// Khmer words on the signs: [words, board, letters]
const S = { mart: ["ម៉ាត", "#d8342f", "#fff3c4"], phone: ["លក់ទូរស័ព្ទ", "#2a62c8", "#ffffff"], barber: ["កាត់សក់", "#e6f0f4", "#c22c3a"], noodle: ["គុយទាវ", "#b3202c", "#ffe08a"], clothes: ["សម្លៀកបំពាក់", "#e0558c", "#fff4fa"], pharmacy: ["ឱសថស្ថាន", "#f4fbf6", "#168a5a"], tea: ["តែទឹកដោះគោ", "#f2c9a0", "#5b3424"], books: ["បណ្ណាគារ", "#2f6b52", "#fff3c4"], repair: ["ជួសជុលម៉ូតូ", "#f2b63a", "#2a1c26"], coffee: ["កាហ្វេ", "#5b3424", "#fff1d0"] };
export const SIGNS = {
  sign_market: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_market_back: ["ផ្សារភូមិ", "#a32433", "#ffe08a"], sign_coffee: ["កាហ្វេ", "#5b3424", "#fff1d0"], sign_school: ["សាលាបឋមសិក្សា", "#24539c", "#ffffff"], sign_pagoda: ["វត្តភូមិ", "#8f1d30", "#ffd76a"],
  sign_bridge: ["ស្ពានស្នេហ៍", "#a32433", "#ffe08a"], sign_bridge_back: ["ស្ពានស្នេហ៍", "#a32433", "#ffe08a"], sign_cafe_town: ["កាហ្វេ", "#2b2430", "#fff1d0"], sign_university: ["សាកលវិទ្យាល័យ", "#24539c", "#ffe9a0"], sign_university_gate: ["សាកលវិទ្យាល័យ", "#24539c", "#ffe9a0"], sign_hospital: ["មន្ទីរពេទ្យ", "#1f7fa8", "#ffffff"], sign_rooms: ["បន្ទប់ជួល", "#f2702a", "#ffffff"],
  sign_festival: ["សួស្តីឆ្នាំថ្មី " + YEAR, "#a32433", "#ffe08a"], sign_festival_gate: ["សួស្តីឆ្នាំថ្មី", "#a32433", "#ffe08a"], sign_fest_shirts: ["អាវ ខោ មួក", "#24539c", "#ffffff"], sign_fest_fruit: ["ផ្លែឈើស្រស់", "#2f7a3c", "#fff3c4"], sign_fest_noodle: ["គុយទាវភូមិយើង", "#b3202c", "#ffe08a"], sign_fest_lantern: ["គោមឆ្នាំថ្មី", "#e0752a", "#fff3c4"], sign_fest_grill: ["សាច់អាំង ពោតអាំង", "#8f1d30", "#ffe08a"], sign_fest_drinks: ["ទឹកដូង ទឹកអំពៅ", "#1f7fa8", "#ffffff"],
  sign_river_drinks: ["ភេសជ្ជៈត្រជាក់", "#1f7fa8", "#ffffff"], sign_river_grill: ["សាច់ចង្កាក់", "#8f1d30", "#ffe08a"], sign_cafe_pp: ["កាហ្វេភ្នំពេញ", "#381c22", "#ffe498"], sign_cafe_pp_in: ["កាហ្វេភ្នំពេញ", "#381c22", "#ffe498"], sign_code_calendar: ["១ មករា", "#a3202e", "#fff3d8"],
  sign_night_market: ["ផ្សាររាត្រី", "#a32433", "#ffe08a"], sign_wedding: ["សិរីមង្គលអាពាហ៍ពិពាហ៍", "#b3202c", "#ffe08a"], sign_bus: ["ស្ថានីយឡានក្រុង", "#2a62c8", "#ffffff"], sign_petrol: ["ស្ថានីយប្រេង", "#d8342f", "#ffffff"],
};
const MOVES = /^(tuktuk_|car_\d|bus_0|motorbike|bicycle|boat|ox_cart|cow|chicken|buffalo|football$|house_.*door|kitchen_table|cafe_chair|ice_cart|flag$|ceiling_)/;
const TREE = /^(palm|tree|banana|big_tree|bush|town_(palm|coco|tree|bush))/;

export async function loadMap(world, url = "assets/village.glb") {
  await Promise.all([document.fonts.load("60px KKoulen", "ផ្សារ"), document.fonts.load("700 60px KBat", "ផ្សារ")]);
  const root = (await new GLTFLoader().loadAsync(url)).scene, mats = new Map(), glow = [], chunks = new Map(), solid = [], grounds = [], soft = [], hang = [], crowns = []; root.updateMatrixWorld(true);
  const top = o => { while (o.parent && o.parent !== root) o = o.parent; return o; }, all = []; root.traverse(o => { if (o.isMesh) all.push(o); });
  const matOf = (old, sway) => {
    const n = old.name, key = n + sway; if (mats.has(key)) return mats.get(key); let m, map = old.map; if (map) map.anisotropy = 16; const c = map ? "#fff" : n === "yellow_wall" ? "#ffd07a" : old.color;
    if (/^water_/.test(n)) m = runningWater(n.slice(6)); else if (/water/.test(n)) m = waterSurface(n === "water" ? "#1f7c96" : "#4b9088");
    else if (n === "lamp") { m = new THREE.MeshStandardMaterial({ color: "#ffe2a8", emissive: "#ffc873", roughness: .5 }); glow.push([m, L => .25 + 1.9 * L.lamps]); }
    else if (/^lantern/.test(n)) { m = surface("plain", { color: c, emissive: "#" + old.color.getHexString(), rim: .3 }); { const k = /white|gold/.test(n) ? .75 : 2.1; glow.push([m, L => .22 + k * L.lamps]); } }
    else if (/^lit_/.test(n)) { m = surface("plaster", { color: c, two: old.side === 2, emissive: "#" + old.color.getHexString() }); glow.push([m, L => .03 + .42 * L.lamps]); }      // walls with lamps on them
    else if (/^neon_/.test(n)) { m = surface("plain", { color: c, emissive: "#" + old.color.getHexString() }); glow.push([m, L => .42 + 1.5 * L.lamps * L.lamps]); }
    else if (/^coat_/.test(n)) m = surface("coat", { color: c, metal: .22, rough: .30, rim: .42, coat: 1 });      // paint of cars and bicycles
    else if (n === "window") { m = surface("metal", { color: "#8fb4cc", rough: .16, metal: .2, emissive: "#ffc06a", rim: .2 }); glow.push([m, L => L.window]); }
    else if (n === "screen") { m = new THREE.MeshStandardMaterial({ color: "#244", emissive: "#6cc4ff", emissiveIntensity: .95 }); }
    else m = surface(kindOf(n), { color: c, map, two: old.side === 2, sway, metal: n === "chrome" || n === "spoke" ? .7 : n === "tyre" ? 0 : n === "gold" || n === "metal" ? .55 : n === "glass" ? .3 : /^(naga_gold|naga_deep|temple_gold)$/.test(n) ? .5 : 0 });
    m.name = n; mats.set(key, m); return m;
  };
  let id = 1000; const tall = [], parts = new Map(), small = new Set(), { max } = Math; const ids = new Map(), M4 = new THREE.Matrix4(), moving = [];
  const clean = (g, pid) => { const n = g.attributes.position.count; for (const k of Object.keys(g.attributes)) if (!/^(position|normal|uv)$/.test(k)) g.deleteAttribute(k); if (!g.attributes.uv) g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * 2), 2)); g.setAttribute("pid", new THREE.BufferAttribute(new Float32Array(n).fill(pid), 1)); return g; };
  const plain = g => { const o = new THREE.BufferGeometry(); for (const k of ["position", "normal", "uv"]) { const a = g.attributes[k]; if (!a) continue; const d = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) d[i * a.itemSize + j] = a.getComponent(i, j); o.setAttribute(k, new THREE.BufferAttribute(d, a.itemSize)); } if (g.index) o.setIndex(new THREE.BufferAttribute(new Uint32Array(g.index.array), 1)); return o; };
  { const d = "០១២៣៤៥៦៧៨៩", one = new Map(), nums = []; root.updateMatrixWorld(true); for (const o of all) { const q = /^decor_number_(\d)_(\d+)$/.exec(top(o).name); if (!q) continue; if (+q[2] < 500) { if (!one.has(q[1])) one.set(q[1], new Map()); one.get(q[1]).set(o.material.name, o.geometry); } else nums.push([+q[2], o]); }
    const order = [...new Set(nums.map(q => q[0]))].sort((a, b) => a - b); for (const [n, o] of nums) { const want = d.indexOf(YEAR[order.indexOf(n) % 4]), g = one.get(String(want))?.get(o.material.name); if (g) o.geometry = g; } }      // the big numbers on the map follow YEAR
  for (const o of all) {
    const t = top(o), name = t.name; if (/^sign_/.test(o.name) && !/frame/.test(o.name)) continue; if (!ids.has(t)) { ids.set(t, [++id, 0]); if (/^decor_(flags|lanterns|lights)/.test(name)) hang.push([id, new THREE.Box3().setFromObject(t).expandByScalar(1.6)]); { const q = new THREE.Box3().setFromObject(t), y = q.max.y - q.min.y; let leafy = false; t.traverse(k => { if (/^(leaf|palm|petal)/.test(k.material?.name || "")) leafy = true; }); if (leafy && y > 3.5 && q.max.x - q.min.x < 30) crowns.push(q.expandByVector(V(1, 1.8, 1))); } const z = new THREE.Box3().setFromObject(t).getSize(V()); if ((max(z.x, z.z) < 4.7 && z.y < 6.5 && !/^(house|stall|shop|arch|gate|stupa|stage|slide|swing)/.test(name)) || max(z.x, z.z) < 2.7 || /bridge_rail|railing/.test(name)) small.add(id); if (small.has(id) && z.y > .75) { const b = new THREE.Box3().setFromObject(t); tall.push([id, b.getCenter(V()), max(z.x, z.z) / 2]); } } const pid = ids.get(t)[0] + .04 * (ids.get(t)[1]++ % 20);
    const flap = /^decor_(flags|laundry|flagpole)/.test(name), sway = flap || TREE.test(name) && !/trunk/.test(o.material.name), ground = /^(grass.*|dirt|yard|bank|hill.*|asphalt|paint_white)$/.test(o.material.name);
    // keep one of every thing, so a story can put it anywhere ("props")
    const kind = name.replace(/^decor_/, "").replace(/_\d+$/, ""); if (!parts.has(kind)) parts.set(kind, { t, list: [] }); if (parts.get(kind).t === t) parts.get(kind).list.push([clean(plain(o.geometry), 0), matOf(o.material, false), t.matrixWorld.clone().invert().multiply(o.matrixWorld)]);
    if (MOVES.test(name)) { o.geometry = clean(plain(o.geometry), pid); o.material = matOf(o.material, false); o.castShadow = o.receiveShadow = true; if (!moving.includes(t)) moving.push(t); continue; }
    const g = clean(plain(o.geometry), pid); g.applyMatrix4(o.matrixWorld);
    // the same shape again, one by one, only for asking "is something in the way?"
    if (!/water/.test(o.material.name) && !/^decor_(tuft|flowers|rocks|flags|lanterns|lights|shoes)/.test(name)) { const q = new THREE.Mesh(g); q.userData.pid = Math.floor(pid + .001); q.material.side = 2; const hard_ = !sway && !/^(lamp|power|night_lights)/.test(name) && !/^(cloth|leaf|palm|rice|petal|pink_cloth|gold_cloth|stem)/.test(o.material.name); if (ground || !/^decor_/.test(name)) if (!sway) grounds.push(q); if (!ground || /^mountain_/.test(name)) (hard_ ? solid : soft).push(q); } const n = g.attributes.position.count, sw = new Float32Array(n * 2);
    if (sway) { const ph = (t.position.x * 1.7 + t.position.z) % 6.28; for (let i = 0; i < n; i++) { sw[i * 2] = flap ? .03 * (/petal|cloth/.test(o.material.name) ? 1 : 0) : .011 * Math.max(0, g.attributes.position.getY(i) - t.position.y - .6); sw[i * 2 + 1] = ph; } } g.setAttribute("sway", new THREE.BufferAttribute(sw, 2));
    const e = o.matrixWorld.elements, far = /^(ground|hills|river_water)/.test(name), cx = far ? "g" : Math.floor(e[12] / 36), cz = far ? name : Math.floor(e[14] / 36), key = [cx, cz, o.material.name, sway].join("|");
    if (!chunks.has(key)) chunks.set(key, { list: [], mat: matOf(o.material, sway), ground, hard: !sway && !/^(lamp|power|night_lights|cloth)/.test(name) && !/^(cloth|leaf|palm|rice|pink_cloth|gold_cloth)/.test(o.material.name) }); chunks.get(key).list.push(g);
  }
  const fixed = new THREE.Group();
  for (const { list, mat, ground, hard } of chunks.values()) { const idx = list.every(g => g.index), m = new THREE.Mesh(mergeGeometries(idx ? list : list.map(g => g.index ? g.toNonIndexed() : g)), mat); m.castShadow = !ground && !/water/.test(mat.name); m.receiveShadow = true; fixed.add(m); }
  const marks = new Map(), lamps = []; root.traverse(o => { if (!o.isMesh || /^sign_/.test(o.name)) marks.set(o.name, o); if (/^lamp_\d+$/.test(o.name)) lamps.push(o.getWorldPosition(V())); });
  const signs = []; for (const o of all) { if (!/^sign_/.test(o.name) || /frame/.test(o.name)) continue; const d = SIGNS[o.name] || S[o.name.replace(/^sign_shop_/, "").replace(/_\d+$/, "")]; if (d) signs.push([o, d]); }
  for (const [o, d] of signs) { const m = o.matrixWorld.clone(); o.removeFromParent(); m.decompose(o.position, o.quaternion, o.scale); paintSign(o, d); fixed.add(o); glow.push([o.material, L => L.lamps ? .20 + .26 * L.lamps : .12 /* signs stay easy to read at night */]); }
  for (const t of moving) { const m = t.matrixWorld.clone(); t.removeFromParent(); m.decompose(t.position, t.quaternion, t.scale); fixed.add(t); if (!/^(flag|football|chicken)/.test(t.name)) solid.push(t); t.traverse(o => marks.set(o.name, o)); }
  world.scene.add(fixed); world.setLamps(lamps); world.onTime(L => glow.forEach(([m, f]) => { m.emissiveIntensity = f(L); }));
  const get = n => { const o = marks.get(n); if (!o) throw new Error("The map has nothing called " + n); return o; }, doors = new Map();
  return {
    light(props) { const l = props.filter(o => o.light).slice(0, 8).map(o => o.light); world.setLamps(l.length ? [...l, ...lamps] : lamps); },
    fixed, solid, soft, hang, crowns, small, tall, movers: moving,
    part(n) { const p = parts.get(n), g = new THREE.Group(); if (!p) throw new Error("No part called " + n); for (const [q, m, x] of p.list) { const o = new THREE.Mesh(q, m); o.applyMatrix4(x); o.castShadow = o.receiveShadow = true; g.add(o); } g.visible = false; world.scene.add(g); return g; },
     ground: grounds, marks, get, show: on => { fixed.visible = on; },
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
