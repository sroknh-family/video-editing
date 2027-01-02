// Plays a story: puts people in places, moves them, points the camera. Reads window.STORY, made by tools/story.py.
import * as THREE from "three";
import { V, U, rng, RIVER } from "./engine.js";
import { PLACES } from "./places.js";
import { LIVES, DOING, CROWD_DOING, PASSING, GUESTS } from "./world.js";
import { makeLife } from "./life.js"; import { makeMarket } from "./market.js"; import { makeGame, makeHallPeople, tvView, autoShot, talkView, TV } from "./badminton.js";
import { makeFlight } from "./travel.js"; import { CUT } from "./grass.js";
import { SHUTTER } from "./motion.js";
import { makeAnimals, ALIASES } from "./animals.js";
import { build, glowPainted } from "./build.js";
import { LOOKS, POSE, FACE, blend, height, clamp, ease, mix, back, makeFlat } from "./people2d.js";
import { makeRound, makeProp } from "./people3d.js";
const { sin, cos, PI, abs, min, max, hypot, atan2, floor, exp } = Math, CROWD = Object.keys(LOOKS).filter(n => /^c\d+$/.test(n));
// wheels turn when a bicycle or a motorbike moves: every wheel becomes its own piece that turns around its middle
const wheels = g => {
  if (g.userData.wheels) return g.userData.wheels; const out = g.userData.wheels = [];
  for (const o of [...g.children]) {
    if (o.material.name !== "spoke") continue; const s = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, a = s.attributes.position, tri = []; for (let i = 0; i < a.count; i += 3) tri.push([(a.getX(i) + a.getX(i + 1) + a.getX(i + 2)) / 3, i]); tri.sort((p, q) => p[0] - q[0]);
    const sets = [[]]; tri.forEach((q, i) => { if (i && q[0] - tri[i - 1][0] > .1) sets.push([]); sets.at(-1).push(q[1]); });
    for (const list of sets) { const n = new THREE.BufferGeometry(); for (const k of Object.keys(s.attributes)) { const b = s.attributes[k], z = b.itemSize, d = new Float32Array(list.length * 3 * z); list.forEach((i, j) => { for (let c = 0; c < 3 * z; c++) d[j * 3 * z + c] = b.array[i * z + c]; }); n.setAttribute(k, new THREE.BufferAttribute(d, z)); } n.computeBoundingBox(); const m = n.boundingBox.getCenter(V()), w = new THREE.Mesh(n.translate(-m.x, -m.y, -m.z), o.material), h = new THREE.Group(); w.castShadow = w.receiveShadow = true; h.applyMatrix4(o.matrix); const q = new THREE.Group(); q.position.copy(m); q.userData.turn = max(.2, n.boundingBox.max.y); q.add(w); h.add(q); g.add(h); out.push([q, max(.2, n.boundingBox.max.y)]); }
    g.remove(o);
  }
  return out;
};
const roll = (g, d) => { for (const [w, r] of wheels(g)) w.rotation.z = -d / r; };
const KID = /^(kid|kidboy|kid1|kid2)$/, LOUD = /angry|rage|shock|cry|sob|tears|laugh|hurt/, OPEN = ["chest", "reach", "listen", "count", "hips"];
const TALK = { happy: ["up", "reach", "chest", "count"], grin: ["chest", "shrug", "reach", "hips"], laugh: ["chest", "point", "cheer"], smug: ["chest", "shrug", "reach", "hips"], angry: ["hips", "point", "scold"], rage: ["point", "face", "scold"], shock: ["face", "reach"], worry: ["reach", "face", "listen"], sad: ["chest", "rest"], cry: ["cover", "wipe1"], sob: ["wipe1", "cover"], tears: ["chest", "wipe1"], bored: ["shrug", "rest"], hope: ["chest", "sampeah"], pout: ["cross", "pout"] };
const FEEL = { happy: "chest", grin: "hips", laugh: "cheer", angry: "scold", rage: "scold", shock: "face", worry: "chest", sad: "rest", cry: "wipe1", sob: "cover", tears: "wipe1", smug: "hips", pout: "pout", hope: "sampeah", bored: "rest" };

// What people can ride. v = metres a second, mid = the middle of the vehicle, seats = [forward, side, height] for each person: the driver is first
const RIDE = { bike: { v: 2.3, mid: -.3, seats: [[-.12, 0, .55], [-.60, .05, .55]] }, moto: { v: 4.2, mid: -.3, seats: [[-.08, 0, .46], [-.52, .05, .46]] }, remork: { v: 5, mid: 0, seats: [[1.64, 0, .46], [-.35, .45, .50], [-1.05, -.42, .50], [-1.6, .45, .50]] }, tuktuk_khmer: { v: 5, mid: 0, seats: [[1.17, 0, .46], [-1.42, .26, .46], [-1.42, -.26, .46], [-.2, .26, .46]] }, oxcart: { v: 1.25, mid: .9, seats: [[.95, 0, .78], [.12, .26, .84], [-.55, -.24, .84], [-1.05, .26, .84]], cows: [[2.35, .46], [2.35, -.46]] } };
// Where the camera is when people ride: a = angle from the front of the vehicle, d = how far, h = height, y = height it looks at, head = look at the person who talks
const DRIVE = { wide: [24, 9.6, 2.3, 1.15], two: [33, 8.0, 1.75, 1.15], side: [64, 6.4, 1.5, 1.1], medium: [30, 4.7, .35, 0, 1], close: [24, 3.3, .18, 0, 1], low: [26, 6.0, .55, 1.15], chase: [188, 9.2, 2.7, 1.5], top: [38, 11.5, 6.5, .8], front: [9, 8.4, 1.7, 1.15], fly: [24, 9.6, 2.3, 1.15], air: [24, 9.6, 2.3, 1.15], orbit: [14, 8.0, 1.9, 1.15], away: [30, 9, 2.2, 1.2] };

export function makePlayer(world, map, story) {
  if (story.signs) for (const [k, v] of Object.entries(story.signs)) map.sign(k, v);
  const life = makeLife(world), market = makeMarket(world, map), hall = makeHallPeople(world, map.badminton), animals = makeAnimals(world, map), beastOf = k => { const n = ALIASES[k] || k; return k !== "ducks" && animals.has(n) ? animals.make(n) : null; }, inStory = new Set(story.scenes.flatMap(q => q.cast.map(c => c.who))), flat = true /* people are always 2D: Songha's rule */, people = new Map(), ray = new THREE.Raycaster(), stools = [], mouth = story.mouth || {};
  // Animated flying Lok Lak explosion + spilled food mess on the sidewalk!
  const spillFX = (() => {
    const tex = (w, h, fn) => { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const g = cv.getContext("2d"); g.lineCap = g.lineJoin = "round"; fn(g, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
    const pieceTex = kind => tex(96, 96, c => {
      c.translate(48, 48); c.strokeStyle = "#15101c"; c.lineWidth = 4.5;
      if (kind === "beef") { c.fillStyle = "#8a3118"; c.beginPath(); c.roundRect(-20, -16, 40, 32, 8); c.fill(); c.stroke(); c.fillStyle = "#b54b28"; c.beginPath(); c.ellipse(-6, -5, 8, 5, -.3, 0, 7); c.fill(); }
      else if (kind === "tomato") { c.fillStyle = "#e83830"; c.beginPath(); c.arc(0, 0, 22, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#ff786e"; c.beginPath(); c.arc(0, 0, 13, 0, 7); c.fill(); c.fillStyle = "#ffe88a"; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(7 * cos(i * 1.05), 7 * sin(i * 1.05), 2.3, 0, 7); c.fill(); } }
      else if (kind === "lettuce") { c.fillStyle = "#48c25a"; c.beginPath(); c.moveTo(-22, 6); c.quadraticCurveTo(-18, -24, 4, -18); c.quadraticCurveTo(24, -14, 20, 10); c.quadraticCurveTo(6, 22, -22, 6); c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#2b8a3a"; c.lineWidth = 3; c.beginPath(); c.moveTo(-14, 4); c.quadraticCurveTo(0, -4, 14, -2); c.stroke(); }
      else if (kind === "egg") { c.fillStyle = "#fffaf0"; c.beginPath(); c.moveTo(-28, -4); c.quadraticCurveTo(-24, -26, 4, -22); c.quadraticCurveTo(30, -18, 26, 8); c.quadraticCurveTo(18, 26, -6, 22); c.quadraticCurveTo(-30, 18, -28, -4); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#ffb81c"; c.beginPath(); c.arc(2, -1, 11, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#fff6ba"; c.beginPath(); c.arc(-2, -5, 3.2, 0, 7); c.fill(); }
      else { c.fillStyle = "#6b2814"; c.beginPath(); c.moveTo(0, -18); c.quadraticCurveTo(16, 4, 0, 18); c.quadraticCurveTo(-16, 4, 0, -18); c.closePath(); c.fill(); c.stroke(); }
    });
    const kinds = ["egg", "beef", "tomato", "beef", "lettuce", "beef", "sauce", "tomato", "beef", "lettuce", "beef", "sauce", "tomato", "beef", "lettuce", "beef", "sauce", "beef"];
    const mats = {}; const pieces = kinds.map((k, i) => {
      const m = mats[k] ||= new THREE.SpriteMaterial({ map: pieceTex(k), transparent: true, depthWrite: false });
      const sp = new THREE.Sprite(m); sp.layers.set(1); sp.renderOrder = 4; sp.visible = false;
      const sz = k === "egg" ? .44 : k === "sauce" ? .20 : .27 + (i % 3) * .04; sp.scale.set(sz, sz, 1);
      world.scene.add(sp); return { sp, k, i, s: sz };
    });
    const puddleTex = tex(384, 384, c => {
      c.translate(192, 192);
      // Glossy dark pepper-lime Lok Lak sauce puddle on the sidewalk tiles
      c.fillStyle = "rgba(92,34,16,.84)"; c.beginPath(); c.ellipse(0, 0, 115, 72, .12, 0, 7); c.fill();
      c.fillStyle = "rgba(110,42,18,.78)"; c.beginPath(); c.ellipse(-78, 36, 42, 26, -.2, 0, 7); c.fill(); c.beginPath(); c.ellipse(92, -26, 36, 22, .3, 0, 7); c.fill();
      // Spilled fried egg splat on ground corner
      c.strokeStyle = "#15101c"; c.lineWidth = 4;
      c.fillStyle = "#48c25a"; for (const [x, y, r] of [[-52, -18, 22], [54, 22, 20], [-14, 42, 18]]) { c.beginPath(); c.ellipse(x, y, r, r * .65, x * .02, 0, 7); c.fill(); c.stroke(); }
      c.fillStyle = "#e83830"; for (const [x, y] of [[-26, 12], [44, -18], [6, -34]]) { c.beginPath(); c.arc(x, y, 16, 0, 7); c.fill(); c.stroke(); c.fillStyle = "#ff786e"; c.beginPath(); c.arc(x, y, 9, 0, 7); c.fill(); c.fillStyle = "#e83830"; }
      c.fillStyle = "#8a3118"; for (const [x, y] of [[-62, 18], [-12, -12], [18, 8], [66, -4], [-34, -36], [28, 38], [-4, 26], [82, 28]]) { c.beginPath(); c.roundRect(x - 13, y - 10, 26, 20, 5); c.fill(); c.stroke(); }
    });
    const puddle = new THREE.Mesh(new THREE.PlaneGeometry(1.95, 1.45).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: puddleTex, transparent: true, depthWrite: false, fog: false }));
    puddle.layers.set(1); puddle.renderOrder = 1; puddle.visible = false; world.scene.add(puddle);
    // Live sizzling kitchen stove fire + rising steam puffs!
    const puffTex = tex(64, 64, c => { const q = c.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, "rgba(255,255,255,.92)"); q.addColorStop(.5, "rgba(255,245,230,.45)"); q.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = q; c.fillRect(0, 0, 64, 64); });
    const flameTex = tex(96, 96, c => { c.translate(48, 78); c.fillStyle = "#ff6a1a"; c.beginPath(); c.moveTo(-24, 0); c.quadraticCurveTo(-28, -42, 0, -68); c.quadraticCurveTo(28, -42, 24, 0); c.closePath(); c.fill(); c.fillStyle = "#ffe052"; c.beginPath(); c.moveTo(-13, 0); c.quadraticCurveTo(-15, -26, 0, -44); c.quadraticCurveTo(15, -26, 13, 0); c.closePath(); c.fill(); });
    const smoke = Array.from({ length: 8 }, () => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false })); sp.layers.set(1); sp.renderOrder = 3; sp.visible = false; world.scene.add(sp); return sp; });
    const flame = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex, transparent: true, depthWrite: false })); flame.layers.set(1); flame.renderOrder = 3; flame.visible = false; world.scene.add(flame);
    return { pieces, puddle, smoke, flame };
  })();
  const actor = n => { if (!people.has(n)) people.set(n, (flat ? makeFlat : makeRound)(world, n, { tall: height(LOOKS[n]) * (KID.test(n) ? .0102 : .0117), ...(flat ? {} : { res: 1.5 }) })); return people.get(n); };
  const idOf = h => h.object.userData.pid ?? floor((h.object.geometry.attributes.pid?.getX(h.face.a) ?? 0) + .05);
  const hit = (a, b) => { const d = b.clone().sub(a), l = d.length(); ray.set(a, d.normalize()); ray.near = 0; ray.far = l; const h = ray.intersectObjects(map.solid, true).find(q => !map.small.has(idOf(q))); return h ? h.distance : l + 1; };
  // small things that stand between the camera and the people are not drawn in that shot
  const inFront = (pos, pts) => { const out = new Set(); for (const q of pts) { const d = q.clone().sub(pos), l = d.length(); ray.set(pos, d.normalize()); ray.near = 0; ray.far = l - .22; for (const h of ray.intersectObjects(map.solid.concat(map.soft), true)) if (map.small.has(idOf(h)) || map.stalls.has(idOf(h))) out.add(idOf(h)); } for (const [id, s] of map.stalls) if (s.box.distanceToPoint(pos.clone().setY(s.box.min.y)) < .45) out.add(id); for (const k of [...out]) map.stalls.get(k)?.kin.forEach(o => out.add(o)); return [...out].slice(0, 32); };
  const floorAt = (x, y, z) => { ray.set(V(x, y + .9, z), V(0, -1, 0)); ray.near = 0; ray.far = 3; const h = ray.intersectObjects(map.ground, true)[0]; return h ? h.point.y : null; };

  // ---------- get every scene ready ----------
  const prepare = (sc, si) => {
    if (PLACES[sc.place].court && !sc.match && sc.cast.length > 1 && !sc.cast.some(c => c.at || c.from || c.enter || c.sit)) sc = { ...sc, match: {} };      // on a court two people stand on the two sides of the net, also when they only talk
    const P = PLACES[sc.place], { p, yaw: yaw0 } = map.spot(P.spot), yaw = P.yaw === undefined ? yaw0 : P.yaw * PI / 180, f = V(sin(yaw), 0, cos(yaw)), r = V(cos(yaw), 0, -sin(yaw)), R = rng(11 + si * 7), m = (!sc.match && P.move) || [0, 0]; p.addScaledVector(r, m[0]).addScaledVector(f, m[1]); { const y = P.room ? null : floorAt(p.x, p.y, p.z); if (y !== null && y > p.y && y - p.y < .25) p.y = y; }
    const spot = (x, z) => p.clone().addScaledVector(r, x).addScaledVector(f, z), time = P.light ? P.light : P.room ? (/night|sunset/.test(sc.time || P.time || "day") ? "insideNight" : "inside") : sc.rain ? "rain" : sc.time || P.time || "day";
    const n = sc.cast.length, gap = n < 3 ? 1.12 : .98, cast = sc.cast.map((c, i) => {
      const row = n > 4 && i >= Math.ceil(n / 2) ? 1 : 0, N = n > 4 ? (row ? n - Math.ceil(n / 2) : Math.ceil(n / 2)) : n, j = row ? i - Math.ceil(n / 2) : i, at = c.at || [(j - (N - 1) / 2) * gap + (row ? .3 : 0), row ? -1.0 : n === 3 && i === 1 ? -.28 : 0];
      return { ...c, x: at[0], z: at[1], a: actor(c.who), id: i + si * 3, keys: [] };
    });
    // where each person is: keys = [time, x, z]
    const side = P.room ? 2.3 : 4.6, far = P.room ? 2.4 : .6, edge = c => [(c.x < 0 || (c.x === 0 && c.id % 2) ? -1 : 1) * side, far];
    for (const c of cast) {
      let here = c.from ? [...c.from] : c.enter ? edge(c) : [c.x, c.z]; c.keys.push([sc.start, ...here]); c.gone = [];
      const go = (t, to, v) => { const d = hypot(to[0] - here[0], to[1] - here[1]), e = t + max(.35, d / v); c.keys.push([t, ...here], [e, ...to]); here = to; return e; };
      if (c.enter || c.from) go(sc.start + .05, [c.x, c.z], c.enter === "run" ? 5.4 : 2.5);
      for (const b of sc.beats) {
        if (b.move?.[c.who]) go(b.start, b.move[c.who], 2.2);
        if (b.runTo?.[c.who]) go(b.start, b.runTo[c.who], 4.8);
        if (b.move?.[c.who] || b.runTo?.[c.who]) { c.home = here; c.off = false; }
        const d = b.acts?.[c.who];
        if (!d && b.say && !sc.still && !c.sit && !c.ride && !sc.ride && !sc.walk && cast.length > 1 && !b.move?.[c.who] && !b.runTo?.[c.who] && !/sleep|table|eat|umb|cook/.test(c.pose || "")) {      // one small step to the listener when somebody talks, and back again
          const h = c.home ?? here; if (b.who === c.who && !c.off) { const o = cast.filter(q => q !== c && !q.enter).sort((a, e) => abs(a.x - h[0]) - abs(e.x - h[0]))[0], near = o ? abs(o.x - h[0]) : 0, dir = o ? Math.sign(o.x - h[0]) : 0; c.home = h; go(b.start + .05, [h[0] + dir * clamp((near - .78) * .6, 0, .24), h[1] + .22], .8); c.keys.at(-1)[3] = 1; c.off = true; } else if (b.who !== c.who && c.off) { go(b.start + .25, h, .8); c.keys.at(-1)[3] = 1; c.off = false; } }
        if (!d) continue; if (/walk|run|come|step/.test(d)) { c.home = null; c.off = false; }
        if (d === "walk_in" || d === "run_in") { if (!c.enter && !c.from && here[0] === c.x) { here = edge(c); c.keys[0] = [sc.start, ...here]; } go(b.start - .1, [c.x, c.z], d === "run_in" ? 5.4 : 2.7); }
        if (d === "walk_out" || d === "run_out") go(b.start + .1, edge(c), d === "run_out" ? 5.4 : 2.7);
        if (d === "come_close") { const o = cast.find(q => q !== c && q.who === (b.to || b.who)) || cast.find(q => q !== c); go(b.start, [o.x + (here[0] < o.x ? -.65 : .65), o.z + .05], 2.4); }
        if (d === "step_back") go(b.start, [here[0] + (here[0] < 0 ? -.65 : .65), here[1] - .2], 2.4);
      }
    }
    // people in the background
    const eye = spot(0, 8).add(V(0, 2, 0)), ex = [], want = sc.extras ?? P.extras ?? (P.room ? 0 : 3), deck = CROWD.map(q => [R(), q]).sort((a, b) => a[0] - b[0]).map(q => q[1]).filter(q => !inStory.has(q));
    // first the people who really live or work here at this hour, then others
    const hour = /night/i.test(time) ? "night" : /sunset|golden/.test(time) ? "sunset" : "day", home = P.room || !want ? [] : Object.keys(LIVES).filter(n => !inStory.has(n) && LIVES[n][hour][0] === sc.place).slice(0, 2), does = CROWD_DOING(sc.place); deck.unshift(...home); const act = (n, k) => home.includes(n) ? LIVES[n][hour][1] : R() > .35 ? does[k % does.length] : null;
    for (let k = 0; k < 160 && ex.length < want; k++) {
      const z = -R(1.9, 7.5), x = R(-1, 1) * (1.2 + .36 * (8 - z)), w = spot(x, z); if (cast.some(c => abs(x * 8 / (8 - z) - c.x) < (flat ? .8 : .5)) || (abs(x) < .8 && z > -3.2)) continue; const y = floorAt(w.x, p.y, w.z); if (y === null || abs(y - p.y) > .35) continue; w.y = y;
      if (ex.some(e => e.w.distanceTo(w) < .95) || [0, 1, 2, 3].some(q => hit(w.clone().add(V(0, .7, 0)), w.clone().add(V(.5 * cos(q * PI / 2), .7, .5 * sin(q * PI / 2)))) < .5) || hit(w.clone().add(V(0, 1.2, 0)), eye) < w.distanceTo(eye) - .3) continue;
      const near = ex.find(e => !e.pair && e.w.distanceTo(w) < 1.9); if (near) near.pair = w; const nm = deck[ex.length]; ex.push({ w, x, z, does: act(nm, ex.length), a: actor(nm), id: 40 + ex.length, nm, pair: near?.w, mood: R(), hold: R() > .62 ? ["phone", "icedCup", "bag", "phone"][floor(R(0, 3.99))] : null });
    }
    let walkers = 0; if (!P.room && want > 1) for (let k = 0; k < 14; k++) { const z = -R(3.2, 6), a = spot(-7, z), b = spot(7, z), y = floorAt(...a.clone().setY(p.y).toArray()), y2 = floorAt(...b.clone().setY(p.y).toArray()); if (y === null || y2 === null || abs(y - y2) > .1 || abs(y - p.y) > .35 || hit(a.clone().setY(y + .6), b.clone().setY(y + .6)) < 14) continue; if (ex.some(e => abs(e.z - z) < .7)) continue; const q = deck[ex.length]; if (q) ex.push({ walk: [a.setY(y), b.setY(y2)], a: actor(q), id: 60 + walkers, z, late: walkers * 9 }); if (++walkers > 2) break; }
    // animals, bicycles and motorbikes that pass by, only where the way is free (also foreground street traffic when sc.traffic is set!)
    const passing = []; if (!P.room && (want > 0 || sc.traffic) && !/rain/.test(time)) for (const [j, kind] of (sc.traffic ? ["motorbike", "bicycle", "dog"] : PASSING(sc.place)).entries()) { if (passing.length > 2) break; const ride = /bike|bicycle/.test(kind), W = ride ? 13 : 7, pick = sc.traffic ? (ride ? [3.2, 4.0] : [2.1, 2.7]) : (ride ? [-5, -12] : [-1.5, -3.6]); for (let k = 0; k < 7; k++) { const z = R(pick[0], pick[1]), a = spot(-W, z), b = spot(W, z), ys = [-1, -.66, -.33, 0, .33, .66, 1].map(u => floorAt(...spot(W * u, z).setY(p.y).toArray())); if (ys.some(y => y === null || abs(y - p.y) > .45) || hit(a.clone().setY(p.y + .6), b.clone().setY(p.y + .6)) < W * 2 || ex.some(e => abs(e.z - z) < .8) || passing.some(e => abs(e.z - z) < .8)) continue; const beast = ride ? null : beastOf(kind), g = beast ? beast.root : map.part(kind), two = ride && R() > .5 ? deck[ex.length + passing.length + 9] : null; passing.push({ kind, g, beast, two: two ? actor(two) : null, z, W, ride, ys, fg: !!sc.traffic, late: R(0, 6) + j * 4.5, go: j % 2 ? -1 : 1, v: ride ? R(3.2, 4.4) : R(.9, 1.3), a: ride && deck[ex.length + passing.length] ? actor(deck[ex.length + passing.length]) : null }); break; } }
    const water = P.mirror === "water" ? RIVER : typeof P.mirror === "number" ? P.mirror : P.water ?? null, above = (x, y, z) => { const a = V(x, y, z), b = V(x, y + 6, z), d = hit(a, b); return d < 6 ? y + d : P.room ? y + 1.2 : null; };
    const props = build(sc.props, { map, scene: world.scene, sets: story.sets || {}, spot, yaw, ground: (x, y, z) => P.room ? p.y : floorAt(x, y, z), water, ceiling: above, baseY: p.y });
    for (const o of props) { const b = beastOf(o.part); if (!b) continue; [...o.g.children].forEach(c => { c.visible = false; }); b.root.visible = true; o.g.add(b.root); o.beast = b; }      // an animal in "props" is alive
    // animals that belong here: two or three stay in the background, where there is room
    const guests = []; if (!P.room && sc.extras !== 0 && !/rain/.test(time)) for (const kind of GUESTS(sc.place)) for (let k = 0; k < 9; k++) { const w = spot((R() > .5 ? 1 : -1) * R(1.3, 3.6), -R(2.4, 7.5)), y = floorAt(w.x, p.y, w.z); if (y === null || abs(y - p.y) > .5 || ex.some(e => e.w && e.w.distanceTo(w) < 1.3) || guests.some(g => g.p.distanceTo(w) < 1.4)) continue; guests.push(animals.home(kind, w.setY(y), guests.length + si * 3)); break; }
    const keep = [...cast.flatMap(c => c.keys.map(k => spot(k[1], k[2]))), ...ex.flatMap(e => e.walk ? [e.walk[0], e.walk[0].clone().lerp(e.walk[1], .5), e.walk[1]] : [e.w])];
    // "ride": two people on one bicycle or motorbike. Everybody, and the camera, moves along the road
    let ride = null;
    if (sc.ride || sc.walk) {      // "walk": the same, but on foot: people walk and talk, and the camera walks in front of them
      const walk = !sc.ride, kind = walk ? "walk" : sc.ride === true ? "bike_old" : sc.ride, K = walk ? { v: 1.0, mid: 0, seats: cast.map((c, i) => [i % 2 ? -.30 : .05, (i - (n - 1) / 2) * .86, 0]) } : RIDE[kind] || (/moto/.test(kind) ? RIDE.moto : RIDE.bike), g = walk ? new THREE.Group() : map.part(kind), holes = walk ? [] : sc.beats.filter(b => b.sfx === "boing" || b.bump).map(b => b.start + .10), air = (w, T, h) => w > 0 && w < T ? h * 4 * (w / T) * (1 - w / T) : 0, hop = (t, late, h) => holes.reduce((s, q) => s + air(t - q - late, .46, h) + air(t - q - late - .46, .26, h * .32), 0), long = (sc.end ?? story.scenes[si + 1]?.start ?? story.length) - sc.start, v = min(P.road ? K.v * 1.15 : K.v, (P.road || 50) / max(1, long)), from = p.clone(), seat = kind === "bike_old" ? [[-.12, 0, .55], [-.62, .05, .55]] : K.seats, bumps = [...map.marks].filter(([n]) => /^bump_\d+$/.test(n)).map(([, o]) => o.getWorldPosition(V())); g.rotation.y = atan2(r.x, r.z) - PI / 2;
      const cows = (K.cows || []).map(([x, z]) => ({ x, z, b: animals.make("cow") }));
      cast.slice(0, seat.length).forEach((c, i) => { c.x = seat[i][0]; c.z = seat[i][1]; if (walk) c.walk = true; else c.ride = seat[i][2] + (KID.test(c.who) ? .2 : 0); c.front = !i || walk; c.keys = [[sc.start, c.x, c.z]]; });
      ride = { g, v, K, cows, from, walk, hop, holes, show: on => { g.visible = on; cows.forEach(c => { c.b.root.visible = on; }); }, move(t) { const d = v * max(-(sc.travel || 0), t - sc.start); /* it already drives while the camera flies down to it */ p.copy(from).addScaledVector(r, d); const y = floorAt(p.x, from.y, p.z); if (y !== null) p.y = y; for (const q of bumps) { const e = q.distanceTo(p); if (e < 6) p.y += .07 * exp(-(((q.x - p.x) * r.x + (q.z - p.z) * r.z) ** 2) / .5); } g.position.copy(p); g.position.y += (P.road ? .012 * sin(d * 2.1) + .007 * sin(d * 5.3) : 0) + .004 * sin(t * 21); g.rotation.z = P.road ? .006 * sin(d * 1.3) : 0; for (const q of holes) { const w = t - q; if (w > -.10 && w < 1.2) { g.position.y += (w < 0 ? -.05 * (w + .1) / .1 : -.05 * max(0, 1 - w / .06)) + .022 * sin(w * 26) * exp(-w * 4) * (w > .4 ? 1 : 0); g.rotation.z += .085 * sin(w * 9.5) * exp(-max(0, w) * 3.4) * (w > 0 ? 1 : 0); } } g.position.y += hop(t, 0, .20); roll(g, d); for (const c of cows) { c.b.root.position.copy(p).addScaledVector(r, c.x).addScaledVector(f, c.z); c.b.root.rotation.y = atan2(r.x, r.z); animals.pose(c.b, { t: t + c.z, id: c.z * 9, mv: 1, step: d + c.z }); } return p.clone().sub(from); } };
      // other traffic comes the other way on the long roads
      if (P.road && sc.extras !== 0) ["moto_dream", "remork", "bike_old", "tuktuk_khmer", "moto_scooter"].filter(k => k !== kind).slice(0, 4).forEach((k, i) => passing.push({ kind: k, g: map.part(k), beast: null, two: i % 2 ? null : actor(deck.at(-1 - i)), z: P.lane, W: 95, ride: true, ys: Array(7).fill(0), still: true, late: 48 * i + 30, go: -1, v: v + (/bike/.test(k) ? 2.5 : 5), turnOf: /bike/.test(k) ? 2.5 : 5, seat: RIDE[k]?.seats[0], a: actor(deck.at(-6 - i)) }));
    }
    const out = { ...sc, ride, props, keep, guests, passing, n: si, P, p, yaw, f, r, spot, cast, ex, time }; if (sc.match) out.game = makeGame(out, world); return out;
  };

  // ---------- what one person is doing at time t ----------
  const placeOf = (c, t) => { let small = false, x = c.keys[0][1], z = c.keys[0][2], d = 0, mv = 0, dx = 0, dz = 0; for (let i = 1; i < c.keys.length; i++) { const [a, x0, z0] = c.keys[i - 1], [b, x1, z1] = c.keys[i], L = hypot(x1 - x0, z1 - z0); if (t <= a) break; const u = clamp((t - a) / max(.001, b - a)), e = mix(u, ease(u), .5); x = mix(x0, x1, e); z = mix(z0, z1, e); d += L * e; if (u < 1 && L > .02) { mv = clamp(min((t - a) / .12, (b - t) / .15)); small = !!c.keys[i][3]; dx = (x1 - x0) / L; dz = (z1 - z0) / L; } } return { x, z, step: d / .40 * PI, mv, dx, dz, small }; };
  function state(sc, c, t) {
    let face = c.face || "soft", pose = "rest", was = "rest", at = -9, hands = { ...(c.hold ? { R: c.hold } : {}), ...(c.holdL ? { L: c.holdL } : {}) }, sit = !!c.sit, splat = !!c.splat, act = null, actAt = 0, actEnd = 0, talk = 0, seen = null, down = false;
    const statue = sc.still || sit || /sleep|table|eat|umb|cook|drive/.test(c.pose || "");
    const setPose = (q, when) => { if (q !== pose) { was = pose; pose = q; at = when; } };
    if (c.pose) pose = was = c.pose;
    for (const b of sc.beats) {
      if (t < b.start - .12) break; const mine = b.who === c.who, re = b.react?.[c.who], q = mine ? b : re;
      if (b.who && b.who !== "nar") seen = b.who;
      if (q?.face) face = q.face;
      if (q?.hold !== undefined) { hands = { ...hands }; if (q.hold) hands.R = q.hold; else delete hands.R; }
      if (q?.holdL !== undefined) { hands = { ...hands }; if (q.holdL) hands.L = q.holdL; else delete hands.L; }
      if (q?.splat !== undefined) splat = !!q.splat;
      const on = t < b.end + .12, lead = b.start - .1;
      if (mine && b.say) { const F = b.face || face; setPose(b.pose || (on ? FEEL[F] || OPEN[(b.n + c.id) % OPEN.length] : c.pose || "rest"), on ? lead : b.end + .12);
        if (!statue && !hands.R) { const L = [b.pose || FEEL[F] || OPEN[(b.n + c.id) % OPEN.length], ...(TALK[F] || TALK.happy)]; for (let k = 1, T = b.start + 1.15; T < min(t, b.end - .35); k++, T += 1.15 + .25 * sin(k * 2.1 + c.id)) setPose(L[k % L.length], T); } }      // another gesture about every second, as in real talking
      else if (q?.pose) setPose(q.pose, lead); else if (on) setPose(LOUD.test(face) && re ? FEEL[face] || "rest" : c.pose || (pose === "rest" ? "rest" : pose), lead);
      const d = b.acts?.[c.who]; if (d) { act = d; actAt = b.start; actEnd = b.end; if (d === "sit") sit = true; if (d === "stand") sit = false; if (d === "splatted") splat = true; if (d === "faint" || d === "fall") down = b.start; if (d === "stand") down = false; }
      // Auto-trigger splat on the spill target right as flying food impacts!
      const sp = Object.entries(b.acts || {}).find(([, a]) => a === "spill");
      if (sp && (b.to === c.who) && t >= b.start + 1.82) splat = true;
    }
    const P = placeOf(c, sc.game ? sc.game.clock(t) : t), h = floor(t * 30), m = mouth[c.who]; talk = m ? m[h] || 0 : 0; const B = (t + c.id * 1.7) % 3.4, u = ease((t - at) / .2), s = { t, id: c.id, face, talk, blink: B < .11, hands: { ...hands }, sit, splat, step: P.step, move: P.mv, pose: blend(POSE[was] || POSE.rest, POSE[pose] || POSE.rest, u), beat: talk * .5 };
    if ((hands.R === "wok" || hands.R === "wokEmpty") && pose === "rest") s.pose = blend(s.pose, POSE.cook, 1);
    else if (/phone|drinkCan|icedCup|bowl|book|mic|teacup|coco|money|angpao|flower|corn|skewer|clipboard/.test(hands.R || "") && pose === "rest") s.pose = blend(s.pose, POSE.mic, 1);
    // small changes in the hands while talking, so nobody is frozen
    if (talk > .05 && !hands.R) { const k = .5 + .5 * sin(t * 3.1 + c.id); s.pose = blend(s.pose, { L: s.pose.L.map((v, i) => v - [0, 3, 0][i]), R: s.pose.R.map((v, i) => v - [-2, 5, 0][i]) }, k); }
    s.nod = talk * .05; s.lean = statue ? .012 * sin(t * 1.3 + c.id * 2) : .026 * sin(t * 1.05 + c.id * 2) + .012 * sin(t * 2.3 + c.id) + talk * .03 * sin(t * 4.1 + c.id); s.beat += .05 + .05 * sin(t * 2.2 + c.id * 1.9);
    if (!statue && !talk && seen && seen !== c.who) { const q = (t * .42 + c.id * .37) % 1; if (q < .22) s.headY = 3 * abs(sin(q / .22 * PI * 2)); }      // the others listen and nod
    if (/worry|shock/.test(face)) s.sweat = 1; if (/rage/.test(face)) { s.red = 1; s.steam = 1; } if (face === "angry") s.red = .45; if (/cry|sob|tears|hurt/.test(face)) s.tear = face === "tears" ? 1.5 : 3;
    const w = t - actAt, on = t < actEnd + .05;
    if (act && w > -.1) {
      if (act === "jump" && w < 1) s.jump = .30 * abs(sin(PI * w / .5)); if (act === "shake" && on) { s.headTurn = .5 * sin(w * 11); s.turn = .5 * sin(w * 11); } if (act === "nod" && w < 1.2) s.headY = 4 * abs(sin(w * 7));
      if (act === "laugh" && on) { s.beat = abs(sin(w * 15)); s.headY = -2 - 2 * sin(w * 15); } if (act === "tremble" && on) s.shiver = .012 * sin(t * 62); if (act === "dance" && on) { const k = .5 + .5 * sin(w * 7.5); s.pose = blend(POSE.dance1, POSE.dance2, ease(k)); s.beat = abs(sin(w * 7.5)); s.lean = .12 * sin(w * 7.5); s.notes = 1; }
      if (act === "steav" && on) { const ph = w % 2.4; if (ph < 1.25) { const k = .5 + .5 * sin(w * 10); s.pose = blend(POSE.steav1, POSE.steav2, ease(k)); } else { const k = .5 + .5 * sin(w * 9); s.pose = blend(POSE.steavUp, POSE.hero, ease(k) * .25); } s.beat = abs(sin(w * 10)); s.lean = .12 * sin(w * 5); s.stance = .42; s.notes = 1; }
      if (act === "cook" && on) { const k = .5 + .5 * sin(w * 11); s.pose = blend(POSE.cook, POSE.cookToss, ease(k)); s.beat = abs(sin(w * 11)) * .65; s.lean = .06 * sin(w * 5.5); s.hands = { ...s.hands, rot: -.25 * sin(w * 11) }; }
      if (act === "spill" && on) {
        if (w < .85) { const k = .5 + .5 * sin(w * 11); s.pose = blend(POSE.cook, POSE.cookToss, ease(k)); s.beat = abs(sin(w * 11)) * .6; }
        else if (w < 1.15) { const u1 = (w - .85) / .30; s.pose = blend(POSE.cook, POSE.knees, ease(u1)); s.lean = -.14 * ease(u1); }
        else { const u2 = clamp((w - 1.15) / .35); s.pose = blend(POSE.cookToss, POSE.steavUp, ease(u2)); s.lean = .18 * ease(u2); s.jump = .24 * sin(PI * clamp((w - 1.15) / .45)); s.hands = { ...s.hands, R: "wokEmpty", rot: -.95 * ease(u2) }; }
      }
      if (act === "bow" && w < 1.5) { const k = sin(PI * clamp(w / 1.5)); s.nod = .55 * k; s.headY = 9 * k; s.pose = POSE.sampeah; } if (act === "spin" && w < .9) s.spin = 2 * PI * ease(w / .9); if (act === "hide") s.crouch = .8 * ease(w / .25); if (act === "love" && on) s.heart = 1; if (act === "dizzy" && on) s.stars = 1; if (act === "sing" && on) s.notes = 1; if (act === "confused" && on) s.huh = 1; if (act === "idea" && on) s.idea = 1;
    }
    if (down !== false && t > down) { const k = clamp((t - down) / .5); s.rot = (c.x < 0 ? 1 : -1) * 1.5 * back(k); s.fall = k; s.stars = t - down < 2.4; }
    return { s, P, seen };
  }

  // ---------- cameras ----------
  // Is the way from a to b free, leaves included, and can the camera always see the people?
  const any = (a, b) => { const e = b.clone().sub(a), l = e.length(); ray.set(a, e.normalize()); ray.near = 0; ray.far = l; return ray.intersectObjects([...map.solid, ...map.soft], true).length > 0; };
  const openAir = (a, b, look) => [0, .12, .25, .4, .55, .7, .85].every(k => { const p = a.clone().lerp(b, k); return !any(p, look.clone().lerp(p, .2)) && [[1.1, 0, 0], [-1.1, 0, 0], [0, 1.1, 0], [0, -1.1, 0], [0, 0, 1.1], [0, 0, -1.1]].every(q => !any(p, p.clone().add(V(...q)))); });
  const headOf = (sc, c, t) => { const q = placeOf(c, sc.game ? sc.game.clock(t) : t); return sc.spot(q.x, q.z).add(V(0, c.a.top * .80 - (c.sit ? .18 : 0) + (c.ride ? c.ride - .17 : 0), 0)); };
  function view(sc, b, i) {
    { const tv = b.shot || (sc.game && autoShot(sc, b, i)); if (TV.includes(tv)) return tvView(sc, b, tv, sc.game, headOf); const q = sc.game && talkView(sc, b, i, headOf); if (q) return q; }
    const leaves = /_out$/.test(b.acts?.[b.who] || ""), goes = leaves || b.move?.[b.who] || b.runTo?.[b.who], t = leaves ? b.start : min(b.end, b.start + .9), who = sc.cast.find(c => c.who === b.who), all = sc.cast.map(c => placeOf(c, max(t, b.start + .2))), inside = all.filter(q => abs(q.x) < 3.2), xs = (inside.length ? inside : all).map(q => q.x), mid = (min(...xs) + max(...xs)) / 2, span = max(...xs) - min(...xs);
    let shot = b.shot; const prev = sc.beats[i - 1]; if (!shot && goes && !sc.ride && i) shot = "wide"; /* somebody walks or runs: show all of it */
    if (sc.ride && story.camera !== "cut") {
      const last = sc.beats.length - 1; if (!shot) shot = i === 0 ? "wide" : !who ? ["chase", "side", "wide", "orbit"][(i + sc.n) % 4] : LOUD.test(b.face || "") ? "close" : ["two", "medium", "front", "two", "medium", "side"][(i + sc.n) % 6]; if (shot === "over") shot = "medium"; if (/medium|close/.test(shot) && !who) shot = "two";
      const [a, d, h, y, head] = DRIVE[shot] || DRIVE.two, W = sc.P.road ? 4.3 : 6.5, A = (a + (head && !who.front ? (sc.ride.K.cows ? 26 : 14) : 0)) * PI / 180, H = head ? headOf(sc, who, t) : null, cx = H ? who.x : sc.ride.K.mid, look = H ? H.clone().add(V(0, shot === "medium" ? -.28 : -.10, 0)) : sc.spot(cx, 0).add(V(0, y, 0)), long_ = sc.ride.walk && !head ? .74 : sc.ride.K.cows && !head ? 1.25 : 1, side = min(W, d * long_ * sin(A)), pos = sc.spot(cx + (cos(A) < 0 ? -1 : 1) * Math.sqrt(max(.1, (d * long_) ** 2 - side * side)), side + (H ? who.z : 0)).setY((H ? look.y + (sc.ride.K.cows && !who.front ? .55 : 0) : sc.p.y) + h);
      return { shot, pos, look, d: pos.distanceTo(look), turn: shot === "orbit" ? .9 : (i % 2 ? -1 : 1) * (head ? .10 : .16), slow: true };
    }
    const turnTo = { orbit: "two", away: "wide", chase: "wide" }[shot]; if (turnTo) { const v = view(sc, { ...b, shot: turnTo }, i); v.shot = shot === "orbit" ? "two" : "wide"; if (shot === "orbit") v.turn = 1.0; if (shot === "away") v.to = v.look.clone().add(v.pos.clone().sub(v.look).multiplyScalar(2.1)).add(V(0, 3.6, 0)); return v; }
    if (!shot && story.camera !== "cut" && i && i === sc.beats.length - 1 && sc.n === story.scenes.length - 1 && !sc.P.room && !LOUD.test(b.face || "")) return view(sc, { ...b, shot: "away" }, i);
    if (!shot) shot = i === 0 ? sc.P.air && sc.time !== "rain" && !story.scenes.slice(0, sc.n).some(q => q.place === sc.place) ? "air" : (sc.n === 0 && !sc.P.room ? "fly" : "wide") : !who ? "wide" : LOUD.test(b.face || "") ? "close" : sc.cast.length === 1 ? ["medium", "close", "wide"][i % 3] : prev?.who === b.who ? "close" : ["two", "medium", "over", "front", "close", "two"][(i + sc.n) % 6];
    if (!b.shot && sc.travel && /air|fly/.test(shot)) shot = "wide"; /* already flown here */
    if (shot === "air" && !sc.P.air) shot = "fly";
    if (shot === "air") { const at = ([x, y, z]) => sc.spot(x, z).add(V(0, y, 0)), pos = at(sc.P.air[0]), to = at(sc.P.air[1]); return { shot, pos, look: to, d: pos.distanceTo(to), from: pos.clone().add(V(0, pos.distanceTo(to) * .05, 0)).addScaledVector(sc.r, pos.distanceTo(to) * .07) }; }
    if (shot === "over" && (sc.cast.length < 2 || !who || who.sit)) shot = "medium"; if (/close|medium|low|front/.test(shot) && !who) shot = "two";
    const g = V(0, 0, 0), dir = o => sc.f.clone().multiplyScalar(cos(o)).addScaledVector(sc.r, sin(o)); let look, d, h, o = [0, .22, -.22, .45, -.45], fromY;
    if (/close|medium|low/.test(shot)) { look = headOf(sc, who, t); const z = shot === "medium" ? 3.5 : 2.35; d = z; look.y -= shot === "medium" ? .28 : .10; h = shot === "low" ? -.75 : .08; const q = who.x < mid - .1 ? .24 : who.x > mid + .1 ? -.24 : .12; o = [q, 0, -q, q * 2.2, -q * 2.2]; }
    else if (shot === "front") { const A = headOf(sc, who, t), q = who.x < mid - .1 ? 1 : who.x > mid + .1 ? -1 : 1, pos = A.clone().addScaledVector(sc.f, 2.65).addScaledVector(sc.r, .24 * q).add(V(0, .06, 0)), to = pos.clone().addScaledVector(sc.f, -6).add(V(0, -.75, 0)); if (hit(A, pos) > A.distanceTo(pos)) return { shot, pos, look: to, d: 2.65 }; return view(sc, { ...b, shot: "close" }, i); }
    else if (shot === "over") { const other = sc.cast.filter(c => c !== who).sort((a, c) => abs(a.x - who.x) - abs(c.x - who.x))[0], A = headOf(sc, who, t), B = headOf(sc, other, t), e = B.clone().sub(A).setY(0).normalize(), q = e.clone().cross(V(0, 1, 0)); if (q.dot(sc.f) < 0) q.negate(); const pos = B.clone().addScaledVector(e, .95).addScaledVector(q, .98).add(V(0, .16, 0)); if (hit(A, pos) > A.distanceTo(pos)) return { shot, pos, look: A.add(V(0, -.16, 0)), d: pos.distanceTo(A), hide: null, over: other.who }; return view(sc, { ...b, shot: "two" }, i); }
    else { look = sc.spot(mid, sc.game ? 1.7 : 0); const wide = shot !== "two"; d = max(wide ? sc.P.far || 7.0 : 4.5, (span + (wide ? 2.3 : 1.05)) / .40); look.y += wide ? 1.22 + max(0, (sc.P.far || 7) - 7) * .16 : .98; h = wide ? .9 + (sc.P.up || 0) : .42; if (wide && sc.P.tilt) look.y += sc.P.tilt; if (shot === "top") { h = 4.6; d *= .9; } }
    let best = null; for (const a of o) { const pos = look.clone().addScaledVector(dir(a), d).add(V(0, h, 0)), L = pos.distanceTo(look), q = hit(look, pos) - .25; if (q >= L - .3) { best = { pos, a, q: L }; break; } if (!best || q > best.q) best = { pos: look.clone().lerp(pos, max(.2, q / L)), a, q }; }
    const v = { shot, pos: best.pos, look, d: best.pos.distanceTo(look) };
    if (shot === "fly") for (const k of [.5, -.5, .25, -.25, 0]) { const from = look.clone().addScaledVector(dir(best.a + k), d * 2.6).add(V(0, 8.5, 0)); if (openAir(from, v.pos, look)) { v.from = from; break; } }
    return v;
  }
  // One camera that never stops: in one scene it glides in a bow from person to person (no cuts), and always turns a little round them.
  // "camera": "cut" in story.json gives the old cuts back.
  const smooth = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); }, span = (sc, i) => { const next = story.scenes[sc.n + 1]; return [i ? sc.beats[i].start - .12 : sc.start, i + 1 < sc.beats.length ? sc.beats[i + 1].start - .12 : (next?.start ?? story.length) - (next?.travel || 0)]; };
  const still = (v, u) => { const p = v.from ? v.from.clone().lerp(v.pos, ease(clamp(u * 1.25))) : v.pos.clone().lerp(v.look, .055 * min(u, 1.3)); if (v.to) p.lerp(v.to, smooth((u - .30) / .70)); if (v.turn) { const a = v.turn * min(u, 1.3), x = p.x - v.look.x, z = p.z - v.look.z; p.x = v.look.x + x * cos(a) + z * sin(a); p.z = v.look.z - x * sin(a) + z * cos(a); } return p; };
  const bow = (A, B, e, way) => { const look = A.look.clone().lerp(B.look, e), a = A.pos.clone().sub(A.look), b = B.pos.clone().sub(B.look), ra = hypot(a.x, a.z), rb = hypot(b.x, b.z), ta = atan2(a.z, a.x); let d = atan2(b.z, b.x) - ta; d = atan2(sin(d), cos(d)); if (way !== undefined) d = way + atan2(sin(d - way), cos(d - way)); /* keeps going the same way round */ const r = mix(ra, rb, e), h = ta + d * e; return { look, pos: V(look.x + r * cos(h), look.y + mix(a.y, b.y, e), look.z + r * sin(h)) }; };
  const eyeOf = (sc, i, T) => { const v = sc.views[i], [a, z] = span(sc, i), u = max(0, (T - a) / max(.1, z - a)), me = { pos: still(v, u), look: v.look.clone() }; if (!v.glide || T - a >= v.glide) return me; return bow(eyeOf(sc, i - 1, T), me, smooth((T - a) / v.glide), v.way); };
  const eyeAt = (sc, T) => { const i = max(0, sc.beats.findLastIndex(b => T >= b.start - .12)), tv = sc.views[i]; if (tv.tv) { const m = tv.move?.(T); return { pos: (m?.pos ?? tv.pos).clone(), look: (m?.look ?? tv.look).clone() }; } const q = eyeOf(sc, i, T), d = sc.views[i].d; q.pos.addScaledVector(sc.r, .002 * d * sin(T * .7)); q.pos.y += .006 * sin(T * 1.1); if (sc.ride && sc.P.road) { const s = q.pos.clone().sub(sc.ride.from).dot(sc.f), a = abs(s); if (a > 3.4) q.pos.addScaledVector(sc.f, Math.sign(s) * (3.4 + .9 * Math.tanh((a - 3.4) / .9) - a)); /* stays on the road: no tree in front of the camera */ for (const h of sc.ride.holes) { const w = T - h; if (w > 0 && w < .8) q.pos.y += .05 * sin(w * 38) * exp(-w * 5); } } return q; };
  const plan = sc => { if (story.camera === "cut") return; sc.views.forEach((v, i) => {
    const free = p => hit(v.look, p) >= p.distanceTo(v.look) - .25; if (v.turn === undefined) v.turn = /fly|air|front|over/.test(v.shot) ? 0 : (/close/.test(v.shot) ? .07 : sc.P.room ? .08 : .17) * ((i + sc.n) % 2 ? -1 : 1); if (v.turn && !v.slow) for (const k of [1, -1, .5, -.5, 0]) { const q = { ...v, turn: v.turn * k }; if (!k || [.35, .7, 1].every(u => free(still(q, u)))) { v.turn *= k; break; } } if (v.to) for (const k of [1, .7, .45, .2, 0]) { const to = v.pos.clone().lerp(v.to, k); if (!k || free(to)) { v.to = to; break; } }
    if (!i || sc.beats[i].cut || v.tv || sc.views[i - 1].tv) return; const [a, z] = span(sc, i), L = LOUD.test(sc.beats[i].face || "") && /close/.test(v.shot), D = min(v.slow ? 2.4 : L ? .5 : 1.5, max(.3, (z - a) * .62)), A = { pos: still(sc.views[i - 1], 1), look: sc.views[i - 1].look }, B = { pos: still(v, D / max(.1, z - a)), look: v.look }, wide_ = abs(atan2(sin(atan2(B.pos.z - B.look.z, B.pos.x - B.look.x) - atan2(A.pos.z - A.look.z, A.pos.x - A.look.x)), cos(atan2(B.pos.z - B.look.z, B.pos.x - B.look.x) - atan2(A.pos.z - A.look.z, A.pos.x - A.look.x)))), heads = sc.ride ? [] : sc.cast.map(c => headOf(sc, c, a)); let last = null; if (sc.ride && wide_ > 1.5) return; /* from the front to the back of a vehicle: cut, do not fly round it through the trees */
    for (let k = 0; k <= 10; k++) { const q = bow(A, B, k / 10); if (!sc.ride && (hit(q.look, q.pos) < q.pos.distanceTo(q.look) - .3 || (last && hit(last, q.pos) < last.distanceTo(q.pos)) || heads.some(h => hypot(h.x - q.pos.x, h.z - q.pos.z) < .62 && abs(h.y - q.pos.y) < 1))) return; last = q.pos; }
    { const ang = q => atan2(q.pos.z - q.look.z, q.pos.x - q.look.x), d = ang(B) - ang(A); v.way = atan2(sin(d), cos(d)); }
    v.glide = L ? D : max(D, min(wide_ * 1.7, (z - a) * .85)); }); };
  const made = [], scene = i => { if (made[i]) return made[i]; const sc = made[i] = prepare(story.scenes[i], i); sc.views = sc.beats.map((b, j) => { const v = view(sc, b, j), pts = []; for (const c of sc.cast) { const q = placeOf(c, min(b.end, b.start + 1)); for (const x of [-.34, -.17, 0, .17, .34]) for (const y of [.12, .6, 1.05, 1.5]) pts.push(sc.spot(q.x + x, q.z).add(V(0, y, 0))); } for (const x of [-1, 0, 1]) for (const y of [-.5, 0, .5]) pts.push(v.look.clone().addScaledVector(sc.r, x * v.d * .16).add(V(0, y * v.d * .4, 0))); v.hid = inFront(v.pos, pts); const ahead = v.look.clone().sub(v.pos), D = hypot(ahead.x, ahead.z); ahead.y = 0; ahead.normalize(); for (const [id, c, w] of map.tall) { const e = c.clone().sub(v.pos).setY(0), z = e.dot(ahead), side = abs(ahead.x * e.z - ahead.z * e.x); if (z > -.5 && z < D - .6 && side < z * .24 + w + .1 && v.hid.length < 32 && !v.hid.includes(id)) v.hid.push(id); } return v; }); plan(sc); sc.views.forEach((v, j) => { if (v.tv) v.hid = []; if (!sc.ride && (v.turn || v.to)) { const end = still(v, 1); for (const id of inFront(end, sc.cast.flatMap(c => [.4, 1, 1.4].map(y => { const q = placeOf(c, sc.beats[j].end); return sc.spot(q.x, q.z).add(V(0, y, 0)); })))) if (v.hid.length < 32 && !v.hid.includes(id)) v.hid.push(id); } }); return sc; };

  // flights between places: "travel" seconds before a scene (sound.py sets it). The first half shows the old place, the second half the new one.
  const flights = [], flight = i => flights[i] ??= (() => { const F = route(i), P = F.path(16), ids = new Set(); for (let k = 1; k < P.length; k++) if (P[k].distanceTo(P[k - 1]) < 20) for (const o of [[0, 0], [.5, 0], [-.5, 0], [0, .5], [0, -.6]]) { const a = P[k - 1].clone().add(V(o[0], o[1], 0)), d = P[k].clone().sub(P[k - 1]), l = d.length(); if (l < .01) continue; ray.set(a, d.normalize()); ray.near = 0; ray.far = l; for (const h of ray.intersectObjects(map.solid.concat(map.soft), true)) if (map.small.has(idOf(h))) ids.add(idOf(h)); } for (const q of F.path(60)) for (const [k, z] of map.hang) if (z.containsPoint(q)) ids.add(k); for (const q of [scene(i).views[0], i ? scene(i - 1).views.at(-1) : null]) q?.hid.forEach(k => { if (!map.stalls.has(k)) ids.add(k); }); F.hid = [...ids].slice(0, 32); return F; })();      // small things on the way are not drawn
  const route = i => (() => { const A = i ? scene(i - 1) : null, B = scene(i), v = B.views[0], w = A?.views.at(-1), rideEnd = A?.ride ? A.ride.move(A.end) : null, to = { pos: v.from ?? v.pos.clone(), look: v.look, along: B.ride && B.P.road ? B.r : null, low: B.P.low }, off = q => rideEnd ? q.clone().add(rideEnd) : q; const Z = w && !A.P.room ? eyeAt(A, B.start - (B.travel || 0)) : null; return makeFlight(Z ? { pos: off(Z.pos), look: off(Z.look) } : null, to, (a, b) => { const d = b.clone().sub(a), l = d.length(); d.normalize(); const s = V(d.z, 0, -d.x).normalize().multiplyScalar(1.5); for (const o of a.y > B.p.y + 2.6 ? [V(0, 0, 0), V(0, -1.6, 0)] : [V(0, 0, 0)]) { ray.set(a.clone().add(o), d); ray.near = 0; ray.far = l + 1.5; if (ray.intersectObjects(map.solid.concat(map.soft), true).some(h => !map.small.has(idOf(h)))) return false; } for (let k = 0; k <= 4; k++) { const q = a.clone().lerp(b, k / 4); if (q.y > B.p.y + 2.6 && map.crowns.some(z => z.containsPoint(q))) return false; } return true; }); })();
  let time = null, before = null;
  return {
    scene, people, eye: (i, T) => eyeAt(scene(i), T),      // where the camera is, for tests
    draw(t) {
      const way_ = story.scenes.findIndex(s => s.travel && t >= s.start - s.travel && t < s.start), fu = way_ < 0 ? 0 : 1 - (story.scenes[way_].start - t) / story.scenes[way_].travel, fl = way_ < 0 ? null : flight(way_), one = way_ > 0 && !scene(way_ - 1).P.room; /* fl: the camera is flying now */
      const sc = scene(way_ >= 0 ? (one && fu < .45 ? way_ - 1 : way_) : max(0, story.scenes.findLastIndex(s => t >= s.start))), scenes = story.scenes, bi = max(0, sc.beats.findLastIndex(b => t >= b.start - .12)), b = sc.beats[bi], v = sc.views[bi], next = scenes[sc.n + 1];
      if (time !== sc.time) world.setTime(time = sc.time); const camAt = T => eyeAt(sc, T); people.forEach(a => a.hide()); if (before !== sc) { before = sc; map.rooms(!!sc.P.room); for (const m of map.movers) { const e = m.position.clone().sub(sc.p), x = e.dot(sc.r), z = e.dot(sc.f); m.visible = /^ceiling_/.test(m.name) || !(z > -.9 && z < 9.5 && abs(x) < 2.3); } } /* parked motorbikes do not stand in front of the people */ made.forEach(q => { q?.props.forEach(o => { o.g.visible = q === sc; }); q?.passing.forEach(o => { o.g.visible = q === sc; }); }); life.draw(t, sc.p); { const c = v.from ?? v.pos, way = c.y > sc.p.y + 4.5 ? [] : [v.pos, c].flatMap(a => [0, .2, .4, .6, .8].map(u => a.clone().lerp(v.look, u))); animals.draw(t, sc.p, c, sc.P.room ? [] : [...sc.keep, ...way], /night/i.test(sc.time), sc.guests); } const movers = []; made.forEach(q => { if (q?.ride) q.ride.show(q === sc); }); const moved = sc.ride ? sc.ride.move(t) : null, now_ = eyeAt(sc, t), look_ = moved ? now_.look.clone().add(moved) : now_.look;
      for (const o of sc.props) { if (o.beast) { const go = o.to && t > sc.start + o.from && t < sc.start + o.from + (o.sec || (sc.end ?? story.length) - sc.start), A = o.beast.A; animals.pose(o.beast, { t, id: o.x * 3 + o.z, mv: go ? 1 : 0, step: go ? (t - sc.start) * A.v : 0, act: go ? "look" : A.does[floor(t / 7 + o.x * 5 + 90) % A.does.length], on: ease(clamp(min((t / 7 + o.x * 5 + 90) % 1, 1 - (t / 7 + o.x * 5 + 90) % 1) * 9)) }); } const k = o.to ? clamp((t - sc.start - o.from) / (o.sec || (sc.end ?? story.length) - sc.start)) : 0, w = sc.spot(mix(o.x, (o.to?.[0] ?? 0) + o.off[0], k), mix(o.z, (o.to?.[1] ?? 0) + o.off[1], k)), q = o.float ? t * 1.3 + o.x * 2 : 0; o.g.position.set(w.x, o.y + (o.float ? .025 * sin(q) : 0), w.z); if (o.float) { o.g.rotation.x = .018 * sin(q * .8); o.g.rotation.z = .022 * sin(q * .9 + 1); } } glowPainted(); map.light(sc.props);
      const a = bi ? b.start - .12 : sc.start, z = bi + 1 < sc.beats.length ? sc.beats[bi + 1].start - .12 : (next?.start ?? story.length) - (next?.travel || 0), u = clamp((t - a) / max(.1, z - a)), cam = world.camera;
      cam.position.copy(now_.pos); { const q = fl ? 40 : v.fov ?? 40; if (cam.fov !== q) { cam.fov = q; cam.updateProjectionMatrix(); } }
      if (b.acts && Object.values(b.acts).some(q => /fall|faint/.test(q)) && t - b.start > .35 && t - b.start < .7) cam.position.y += .05 * sin(t * 70);
      if (moved) { cam.position.add(moved); const k = floor((t - sc.start) * 4); v.along ??= new Map(); if (!v.along.has(k)) { const ids = new Set(); for (const e of [0, .5, 1]) { const T = sc.start + (k + e) / 4, m = sc.ride.move(T), q = eyeAt(sc, T).pos.add(m); inFront(q, [-.9, 0, .9].flatMap(x => [.3, .9, 1.6].map(y => sc.spot(x, 0).add(V(0, y, 0))))).forEach(i => ids.add(i)); } sc.ride.move(t); v.along.set(k, [...ids].slice(0, 32)); } } const hid = moved ? v.along.get(floor((t - sc.start) * 4)) : v.glide && t - a < v.glide ? [...new Set([...v.hid, ...sc.views[bi - 1].hid])].slice(0, 32) : v.hid;
      // market stalls between the camera and the people step aside, with their signs
      const from_ = fl && fu < .25 && way_ > 0 ? scene(way_ - 1).views.at(-1).hid : fl ? (fu > .72 ? scene(way_).views[0].hid : []) : hid, aside = from_.filter(k => map.stalls.has(k)), gone_ = fl ? [...aside, ...fl.hid] : hid; for (const s of map.stalls.values()) s.signs.forEach(o => { o.visible = true; }); aside.forEach(k => map.stalls.get(k).signs.forEach(o => { o.visible = false; }));
      for (let i = 0; i < 32; i++) U.hid.value[i] = gone_[i] ?? -9; cam.lookAt(look_); let high = 0; const with_ = fl && moved && sc.n === way_ ? (way_ ? ease(clamp((fu - .5) / .4)) : 1) : 0; if (fl) { const q = fl.at(fu); cam.position.copy(q.p); if (with_) cam.position.addScaledVector(moved, with_); cam.quaternion.copy(q.q); high = clamp((q.high - 5) / 10); } cam.updateMatrixWorld(); const right = V(1, 0, 0).applyQuaternion(cam.quaternion), seats = [];
      for (const c of sc.cast) {
        const { s, P, seen } = state(sc, c, t), w = sc.spot(P.x, P.z), y = floorAt(w.x, sc.p.y, w.z); if (abs(P.x) > 4.3 && P.mv < .02) continue;
        const mate = seen && seen !== c.who ? sc.cast.find(q => q.who === seen) : b.to === "camera" ? null : sc.cast.find(q => q.who === b.to) || sc.cast.filter(q => q !== c).sort((m, n) => abs(m.x - c.x) - abs(n.x - c.x))[0], o = mate && placeOf(mate, t), face = o ? clamp(atan2(o.x - P.x, max(.25, o.z - P.z + 1.25)), -.95, .95) : 0;
        let yaw = sc.yaw + face * (v.over ? 1.25 : .62); if (P.mv > .02 && !P.small) { const q = sc.r.clone().multiplyScalar(P.dx).addScaledVector(sc.f, P.dz); let d = atan2(q.x, q.z) - yaw; d = atan2(sin(d), cos(d)); yaw += d * P.mv; } if (s.spin) yaw += s.spin;
        if (sc.game) yaw = sc.game.act(c, s, t, yaw, P.x, P);
        const look = V(sin(yaw), 0, cos(yaw)), k = look.dot(right), toCam = look.dot(cam.position.clone().sub(w).setY(0).normalize()); s.turn = s.turn ?? clamp(k * 1.25, -1, 1); s.dir = P.mv > .02 && !P.small ? k : 0; s.look = o ? clamp(k * 2, -1, 1) * .7 : 0; if (flat && (toCam < -.25 || (v.over === c.who && !(v.glide && t - a < v.glide * .62)))) s.back = true; if (flat && s.fall) s.turn = 0;
        Object.assign(s, { x: w.x + (s.shiver || 0), y: y === null || abs(y - sc.p.y) > .6 ? sc.p.y : y, z: w.z, yaw }); if (s.fall) s.y += .22 * s.fall;
        if (c.walk) { const k = sc.r.dot(right), d = sc.ride.v * (t - sc.start); Object.assign(s, { sit: false, move: 1, step: d / .40 * PI + c.id * 1.3, yaw: atan2(sc.r.x, sc.r.z), dir: k, turn: clamp(k * .9, -1, 1), back: sc.r.dot(cam.position.clone().sub(w).setY(0).normalize()) < -.3 }); c.a.show(s); continue; }
        if (c.ride) { const k = sc.r.dot(right), q = sc.ride.v * (t - sc.start); s.lean = (s.lean || 0) + .030 * sin(q * .9 + c.id * 1.7) + .012 * sin(q * 2.3 + c.id); s.jump = sc.ride.hop(t, c.front ? .02 : .05 + .03 * c.id, c.front ? .30 : .52) + (sc.P.road ? .010 * abs(sin(q * 1.9 + c.id)) : 0); Object.assign(s, { y: sc.p.y + c.ride, sit: true, move: 0, step: 0, back: flat && c.front && sc.r.dot(cam.position.clone().sub(w).setY(0).normalize()) < -.3, yaw: atan2(sc.r.x, sc.r.z) - .35, dir: k * .8, turn: k * (c.front ? .78 : .42), look: c.front ? 0 : .5 }); if (c.front) s.pose = s.talk > .02 || s.pose !== POSE.rest && !LOUD.test(s.face) ? { L: POSE.drive.L, R: blend(POSE.drive, s.pose, .75).R } : POSE.drive; /* the driver keeps one hand on the handlebar */ c.a.show(s); continue; }
        c.a.show(s); if (s.sit) seats.push([s, yaw]);
      }
      made.forEach(q => { if (q?.game && q !== sc) q.game.hide(); }); sc.game?.draw(t); if (sc.P.hall) hall.draw(t, sc.p, sc.game); else hall.hide();
      for (const e of sc.passing) { const L = e.W * 2 + 5, q = ((t - sc.start) * e.v + e.late + (e.ride ? 0 : 3)) % L, x = (q - L / 2) * e.go, u = clamp((x / e.W + 1) / 2) * 6, i = min(5, floor(u)), w = sc.spot(x, e.z), f = sc.r.clone().multiplyScalar(e.go); w.y = e.still ? sc.p.y : mix(e.ys[i], e.ys[i + 1], u - i); const hideFg = e.fg && /close|medium|over/.test(v.shot); e.g.visible = !hideFg && abs(x) < e.W; e.g.position.copy(w); if (e.beast) animals.pose(e.beast, { t, id: e.z, mv: 1, step: q }); else if (!e.ride) e.g.position.y += .035 * abs(sin(t * 9)); else roll(e.g, e.turnOf ? (t - sc.start) * e.turnOf : q); if (e.ride && e.g.visible) { const q = f.clone().multiplyScalar(e.turnOf ?? e.v); movers.push([e.g, q, e.v]); for (const a of [e.a, e.two]) if (a?.card || a?.root) movers.push([a.card || a.root, q]); } e.g.rotation.y = atan2(f.x, f.z) - (e.beast || /dog|cat/.test(e.kind) ? 0 : PI / 2);
        if (e.a && e.g.visible) { const k = f.dot(right); e.a.show({ t, id: 80, x: w.x + f.x * (e.seat?.[0] ?? -.12), y: w.y + (e.seat?.[2] ?? .34), z: w.z + f.z * (e.seat?.[0] ?? -.12), yaw: atan2(f.x, f.z), dir: k, turn: k, sit: 1, face: "calm", pose: POSE.drive, blink: t % 3 < .1 }); if (e.two) e.two.show({ t, id: 81, x: w.x + f.x * (e.seat ? -.35 : -.58), y: w.y + (e.seat ? .5 : .42), z: w.z + f.z * (e.seat ? -.35 : -.58), yaw: atan2(f.x, f.z), dir: k, turn: k * .5, sit: 1, face: "happy", pose: POSE.rest, blink: (t + 1) % 3 < .1 }); } }
      for (const e of sc.ex) {
        if (e.walk) { const L = 14, q = ((t - sc.start) * (1.25 - .1 * (e.id - 60)) + 3 + e.late) % (L * 2), go = q < L, k = (go ? q : 2 * L - q) / L, w = e.walk[0].clone().lerp(e.walk[1], k), d = go ? 1 : -1, f = sc.r.clone().multiplyScalar(d), kk = f.dot(right); e.a.show({ t, id: e.id, x: w.x, y: w.y, z: w.z, step: q / .4 * PI, move: 1, dir: kk, turn: kk, yaw: atan2(f.x, f.z), face: "calm", blink: (t + 1) % 3.1 < .1 }); continue; }
        if (/close/.test(v.shot) && e.w.distanceTo(cam.position) < 1.6) continue;
        const D = DOING[e.does]; if (D) { const q = .5 + .5 * sin(t * D.speed + e.id), yaw = atan2(sc.f.x, sc.f.z) + (e.x > 0 ? -.45 : .45) + .12 * sin(t * .4 + e.id), k = V(sin(yaw), 0, cos(yaw)).dot(right), sh = (D.step || 0) * sin(t * D.speed * .5 + e.id); e.a.show({ t, id: e.id, x: e.w.x + sc.r.x * sh, y: e.w.y + (D.hop || 0) * abs(sin(t * D.speed + e.id)), z: e.w.z + sc.r.z * sh, yaw, turn: clamp(k, -1, 1), face: ["happy", "calm", "soft", "grin"][e.id % 4], talk: D.talk ? max(0, .4 * sin(t * 12 + e.id) * (sin(t * .8 + e.id) > -.2 ? 1 : 0)) : 0, blink: (t + e.id) % 3.3 < .1, hands: D.hold ? { R: D.hold } : {}, pose: blend(POSE[D.pose[0]], POSE[D.pose[1]], ease(q)) }); continue; }
        const to = e.pair ? e.pair.clone().sub(e.w) : sc.f.clone().multiplyScalar(-.25).addScaledVector(sc.r, e.mood > .5 ? .8 : -.8).addScaledVector(sc.f, .6), yaw = atan2(to.x, to.z) + .1 * sin(t * .5 + e.id), q = V(sin(yaw), 0, cos(yaw)), k = q.dot(right), chat = e.pair && sin(t * .9 + e.id * 2.4) > 0; e.a.show({ t, id: e.id, x: e.w.x, y: e.w.y, z: e.w.z, yaw, turn: clamp(k, -1, 1), face: ["happy", "calm", "grin", "soft"][e.id % 4], talk: chat ? .35 + .3 * sin(t * 13 + e.id) : 0, blink: (t + e.id) % 3.3 < .1, hands: e.hold ? { R: e.hold } : {}, pose: e.hold === "bag" ? POSE.rest : e.hold ? POSE.mic : chat ? blend(POSE.rest, POSE.chest, .5 + .5 * sin(t * 2 + e.id)) : POSE.rest });
      }
      seats.forEach(([s, yaw], i) => { if (!stools[i]) { stools[i] = makeProp(i % 2 ? "stoolRed" : "stool"); stools[i].traverse(o => { o.visible = true; }); world.scene.add(stools[i]); } const g = stools[i], h = flat ? .33 : .45; g.visible = true; g.scale.set(.011, h / 27, .011); g.position.set(s.x, s.y + h - .01, s.z).addScaledVector(V(sin(yaw), 0, cos(yaw)), flat ? -.10 : -.03); g.rotation.y = yaw; }); for (let i = seats.length; i < stools.length; i++) stools[i].visible = false;
      // Live sizzling kitchen stove fire & rising steam puffs whenever a stove is in the scene!
      const fire = PLACES[sc.place]?.stove, stoveProp = sc.props.find(o => o.part === "stove") || (fire && { x: fire[0], z: fire[1], y: sc.p.y });
      spillFX.flame.visible = !!stoveProp;
      spillFX.smoke.forEach(sp => { sp.visible = !!stoveProp; });
      if (stoveProp) {
        const sw = sc.spot(stoveProp.x, stoveProp.z);
        spillFX.flame.position.set(sw.x, stoveProp.y + .82 + .03 * sin(t * 19), sw.z + .04);
        spillFX.flame.scale.set(.38 + .07 * sin(t * 16), .42 + .10 * cos(t * 21), 1);
        spillFX.smoke.forEach((sp, i) => {
          const ph = (t * .55 + i / 8) % 1;
          sp.position.set(sw.x + .14 * sin(t * 2.5 + i * 1.9) + ph * .22, stoveProp.y + .90 + ph * 1.45, sw.z + .04);
          const sc0 = .26 + ph * .65; sp.scale.set(sc0, sc0, 1); sp.material.opacity = .44 * sin(ph * PI);
        });
      }
      // Render flying Lok Lak food explosion & permanent sidewalk splatter mess!
      spillFX.pieces.forEach(p => { p.sp.visible = false; }); spillFX.puddle.visible = false;
      const spBeat = sc.beats.find(q => Object.values(q.acts || {}).includes("spill"));
      const splatCast = sc.cast.find(c => c.splat);
      if (spBeat && t >= spBeat.start + 1.15) {
        const srcWho = Object.entries(spBeat.acts).find(([, a]) => a === "spill")[0];
        const srcC = sc.cast.find(c => c.who === srcWho) || sc.cast[0];
        const dstC = sc.cast.find(c => c.who === spBeat.to) || sc.cast.find(c => c !== srcC) || srcC;
        const srcP = placeOf(srcC, spBeat.start + 1.15), dstP = placeOf(dstC, spBeat.start + 1.85);
        const A = sc.spot(srcP.x + .25, srcP.z + .1).add(V(0, 1.15, 0)), B = sc.spot(dstP.x, dstP.z + .06).add(V(0, dstC.a.top * .86, 0));
        const elapsed = t - (spBeat.start + 1.15);
        for (const p of spillFX.pieces) {
          const delay = (p.i % 6) * .04, dur = p.k === "egg" ? .65 : .55 + (p.i % 4) * .07, u2 = (elapsed - delay) / dur;
          if (u2 >= 0 && u2 <= 1.05) {
            const k = clamp(u2), spread = ((p.i * 7 % 11) - 5) * .11, low = p.i % 3 === 0 ? -.95 : .05;
            const end = B.clone().addScaledVector(sc.r, spread).add(V(0, low * k, ((p.i % 5) - 2) * .08));
            const pos = A.clone().lerp(end, k); pos.y += (1.25 + (p.i % 4) * .30) * 4 * k * (1 - k);
            p.sp.visible = true; p.sp.position.copy(pos); p.sp.material.rotation = (p.i % 2 ? 1 : -1) * k * 8.5;
          }
        }
        if (elapsed >= .62) {
          const gnd = sc.spot(dstP.x, dstP.z + .24), gy = floorAt(gnd.x, sc.p.y, gnd.z) ?? sc.p.y;
          spillFX.puddle.visible = true; spillFX.puddle.position.set(gnd.x, gy + .018, gnd.z);
          const sc0 = ease(clamp((elapsed - .62) / .18)); spillFX.puddle.scale.set(sc0, 1, sc0);
        }
      } else if (splatCast) {
        const gnd = sc.spot(splatCast.x, splatCast.z + .24), gy = floorAt(gnd.x, sc.p.y, gnd.z) ?? sc.p.y;
        spillFX.puddle.visible = true; spillFX.puddle.position.set(gnd.x, gy + .018, gnd.z); spillFX.puddle.scale.set(1, 1, 1);
      }
      const edge = fl ? 0 : min(t - sc.start, next ? next.start - t : 9), same = q => q && q.place === sc.place && q.time === sc.time, dark = fl ? max(fl.dip(fu), one && scene(way_ - 1).time !== scene(way_).time ? 1 - abs(fu - .45) / .13 : 0, way_ && !one ? 1 - (t - (sc.start - sc.travel)) / .25 : 0) : sc.travel && t - sc.start < .2 ? 0 : next?.travel && !sc.P.room ? 0 : next?.travel ? 1 - (next.start - next.travel - t) / .2 : t - sc.start < .2 ? (sc.n && !same(scenes[sc.n - 1]) ? 1 - (t - sc.start) / .2 : 0) : next && next.start - t < .2 && !same(next) ? 1 - (next.start - t) / .2 : 0;
      const wet = sc.time === "rain", night = /night/i.test(sc.time), mirror = sc.P.mirror && !/close/.test(v.shot) ? [sc.P.mirror === "water" ? RIVER : sc.P.mirror, sc.P.mirror === "water" ? 1 : -1] : sc.P.matte ? null : sc.P.room ? [sc.p.y, .75] : [sc.p.y, wet ? 1 : night ? .8 : .7], mood = sc.mood, k = clamp((t - sc.start) / .6);
      const gone = sc.ride && moved ? sc.r.clone().multiplyScalar(sc.ride.v * SHUTTER) : null, was_ = camAt(v.glide || !bi ? t - SHUTTER : max(a, t - SHUTTER)), eye = { p: was_.pos, look: was_.look }; if (moved) { eye.p.add(moved); eye.look.add(moved); } if (gone) { eye.p.sub(gone); eye.look.sub(gone); movers.push([sc.ride.g, sc.r.clone().multiplyScalar(sc.ride.v), sc.ride.v]); for (const c of sc.ride.cows) movers.push([c.b.root, sc.r.clone().multiplyScalar(sc.ride.v)]); for (const c of sc.cast.slice(0, 4)) movers.push([c.a.card || c.a.root, sc.r.clone().multiplyScalar(sc.ride.v)]); }
      if (fl) { const q = fl.at(max(0, fu - SHUTTER * .22 / story.scenes[way_].travel)); eye.p.copy(q.p); if (with_) eye.p.addScaledVector(moved, with_).sub(gone); eye.look.copy(eye.p).add(V(0, 0, -1).applyQuaternion(q.q)); }
      { const near = high > .02 ? cam.position.clone().addScaledVector(V(0, 0, -1).applyQuaternion(cam.quaternion).setY(0).normalize(), 22).setY(sc.p.y) : sc.p; sc.free ??= [...sc.cast.map(q => ({ p: sc.spot(...(q.at || [0, 0])), r: 1.1 })), { p: sc.p, r: 2 }, ...[1.5, 3, 4.5, 6, 7.5, 9].map(z => ({ p: sc.spot(0, z), r: 1.5 })), ...sc.views.flatMap(v => [.2, .4, .6, .8, 1].map(f => ({ p: sc.p.clone().lerp(v.pos, f), r: 1.2 }))), ...sc.ex.filter(q => q.w).map(q => ({ p: q.w, r: .8 }))]; market.draw(t, near, { time: sc.time, crowd: !sc.P.room && sc.extras !== 0, keep: high > .02 ? [] : sc.free, avoid: [...inStory, ...sc.ex.map(q => q.nm)], most: high > .02 ? 46 : 30 }); }
      { const d = look_.clone().sub(cam.position).setY(0), l = max(.1, d.length()); CUT.a.value.copy(cam.position); CUT.b.value.copy(cam.position).addScaledVector(d, (l + 1) / l); CUT.r.value = high > .02 ? .01 : /close|front/.test(v.shot) ? .55 : .9; }
      world.render(t, high > .02 ? cam.position.clone().addScaledVector(V(0, 0, -1).applyQuaternion(cam.quaternion).setY(0).normalize(), 22).setY(sc.p.y) : sc.p, { movers, eye, mirror: fl && high > .3 ? null : mirror, clear: max(high, sc.P.clear || 0), focus: v.shot === "front" ? 2.65 : cam.position.distanceTo(look_), blur: fl ? .12 * (1 - high) : v.shot === "front" ? .55 : /close/.test(v.shot) ? 1 : /medium|over/.test(v.shot) ? .8 : v.tv ? .12 : .35, dark: clamp(dark), sad: /sad/.test(mood) ? .75 * k : 0, warm: /warm|love|happy/.test(mood) ? .7 * k : 0, raining: wet && !sc.P.room, inAir: sc.P.room ? [] : [...(sc.time === "night" ? ["fireflies", ...(sc.P.mirror === "water" ? ["lanterns"] : [])] : wet || sc.time === "golden" ? [] : ["petals"]), ...(sc.sky === "fireworks" ? ["fireworks"] : [])], skyAt: sc.p.clone().addScaledVector(cam.position.clone().sub(v.look).setY(0).normalize(), -48) });
      return v.shot;
    },
  };
}
