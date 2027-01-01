// Plays a story: puts people in places, moves them, points the camera. Reads window.STORY, made by tools/story.py.
import * as THREE from "three";
import { V, U, rng, RIVER } from "./engine.js";
import { PLACES } from "./places.js";
import { LIVES, DOING, CROWD_DOING, PASSING } from "./world.js";
import { makeLife } from "./life.js";
import { build, glowPainted } from "./build.js";
import { LOOKS, POSE, FACE, blend, height, clamp, ease, mix, back, makeFlat } from "./people2d.js";
import { makeRound, makeProp } from "./people3d.js";
const { sin, cos, PI, abs, min, max, hypot, atan2, floor } = Math, CROWD = Object.keys(LOOKS).filter(n => /^c\d+$/.test(n));
const KID = /^(kid|kidboy|kid1|kid2)$/, LOUD = /angry|rage|shock|cry|sob|tears|laugh|hurt/, OPEN = ["chest", "reach", "listen", "count", "hips"];
const FEEL = { happy: "chest", grin: "hips", laugh: "cheer", angry: "scold", rage: "scold", shock: "face", worry: "chest", sad: "rest", cry: "wipe1", sob: "cover", tears: "wipe1", smug: "hips", pout: "pout", hope: "sampeah", bored: "rest" };

export function makePlayer(world, map, story) {
  const life = makeLife(world), inStory = new Set(story.scenes.flatMap(q => q.cast.map(c => c.who))), flat = story.style !== "3d", people = new Map(), ray = new THREE.Raycaster(), stools = [], mouth = story.mouth || {};
  const actor = n => { if (!people.has(n)) people.set(n, (flat ? makeFlat : makeRound)(world, n, { tall: height(LOOKS[n]) * (KID.test(n) ? .0102 : .0117), ...(flat ? {} : { res: 1.5 }) })); return people.get(n); };
  const idOf = h => h.object.userData.pid ?? floor((h.object.geometry.attributes.pid?.getX(h.face.a) ?? 0) + .05);
  const hit = (a, b) => { const d = b.clone().sub(a), l = d.length(); ray.set(a, d.normalize()); ray.near = 0; ray.far = l; const h = ray.intersectObjects(map.solid, true).find(q => !map.small.has(idOf(q))); return h ? h.distance : l + 1; };
  // small things that stand between the camera and the people are not drawn in that shot
  const inFront = (pos, pts) => { const out = new Set(); for (const q of pts) { const d = q.clone().sub(pos), l = d.length(); ray.set(pos, d.normalize()); ray.near = 0; ray.far = l - .22; for (const h of ray.intersectObjects(map.solid.concat(map.soft), true)) if (map.small.has(idOf(h))) out.add(idOf(h)); } return [...out].slice(0, 32); };
  const floorAt = (x, y, z) => { ray.set(V(x, y + .9, z), V(0, -1, 0)); ray.near = 0; ray.far = 3; const h = ray.intersectObjects(map.ground, true)[0]; return h ? h.point.y : null; };

  // ---------- get every scene ready ----------
  const prepare = (sc, si) => {
    const P = PLACES[sc.place], { p, yaw: yaw0 } = map.spot(P.spot), yaw = P.yaw === undefined ? yaw0 : P.yaw * PI / 180, f = V(sin(yaw), 0, cos(yaw)), r = V(cos(yaw), 0, -sin(yaw)), R = rng(11 + si * 7), m = P.move || [0, 0]; p.addScaledVector(r, m[0]).addScaledVector(f, m[1]); { const y = P.room ? null : floorAt(p.x, p.y, p.z); if (y !== null && y > p.y && y - p.y < .25) p.y = y; }
    const spot = (x, z) => p.clone().addScaledVector(r, x).addScaledVector(f, z), time = P.room ? (/night|sunset/.test(sc.time || P.time || "day") ? "insideNight" : "inside") : sc.rain ? "rain" : sc.time || P.time || "day";
    const n = sc.cast.length, gap = n < 3 ? 1.12 : .98, cast = sc.cast.map((c, i) => {
      const row = n > 4 && i >= Math.ceil(n / 2) ? 1 : 0, N = n > 4 ? (row ? n - Math.ceil(n / 2) : Math.ceil(n / 2)) : n, j = row ? i - Math.ceil(n / 2) : i, at = c.at || [(j - (N - 1) / 2) * gap + (row ? .3 : 0), row ? -1.0 : n === 3 && i === 1 ? -.28 : 0];
      return { ...c, x: at[0], z: at[1], a: actor(c.who), id: i + si * 3, keys: [] };
    });
    // where each person is: keys = [time, x, z]
    const side = P.room ? 2.3 : 4.6, far = P.room ? 2.4 : .6, edge = c => [(c.x < 0 || (c.x === 0 && c.id % 2) ? -1 : 1) * side, far];
    for (const c of cast) {
      let here = c.enter ? edge(c) : [c.x, c.z]; c.keys.push([sc.start, ...here]); c.gone = [];
      const go = (t, to, v) => { const d = hypot(to[0] - here[0], to[1] - here[1]), e = t + max(.35, d / v); c.keys.push([t, ...here], [e, ...to]); here = to; return e; };
      if (c.enter) go(sc.start + .05, [c.x, c.z], c.enter === "run" ? 5.4 : 2.7);
      for (const b of sc.beats) { const d = b.acts?.[c.who]; if (!d) continue; if (d === "walk_in" || d === "run_in") { if (!c.enter && here[0] === c.x) { here = edge(c); c.keys[0] = [sc.start, ...here]; } go(b.start - .1, [c.x, c.z], d === "run_in" ? 5.4 : 2.7); } if (d === "walk_out" || d === "run_out") go(b.start + .1, edge(c), d === "run_out" ? 5.4 : 2.7); if (d === "come_close") { const o = cast.find(q => q !== c && q.who === (b.to || b.who)) || cast.find(q => q !== c); go(b.start, [o.x + (c.x < o.x ? -.62 : .62), o.z + .05], 2.2); } if (d === "step_back") go(b.start, [here[0] + (c.x < 0 ? -.6 : .6), here[1] - .2], 2.2); }
    }
    // people in the background
    const eye = spot(0, 8).add(V(0, 2, 0)), ex = [], want = sc.extras ?? P.extras ?? (P.room ? 0 : 3), deck = CROWD.map(q => [R(), q]).sort((a, b) => a[0] - b[0]).map(q => q[1]).filter(q => !inStory.has(q));
    // first the people who really live or work here at this hour, then others
    const hour = /night/i.test(time) ? "night" : time === "sunset" ? "sunset" : "day", home = P.room || !want ? [] : Object.keys(LIVES).filter(n => !inStory.has(n) && LIVES[n][hour][0] === sc.place).slice(0, 2), does = CROWD_DOING(sc.place); deck.unshift(...home); const act = (n, k) => home.includes(n) ? LIVES[n][hour][1] : R() > .35 ? does[k % does.length] : null;
    for (let k = 0; k < 160 && ex.length < want; k++) {
      const z = -R(1.9, 7.5), x = R(-1, 1) * (1.2 + .36 * (8 - z)), w = spot(x, z); if (cast.some(c => abs(x * 8 / (8 - z) - c.x) < (flat ? .8 : .5)) || (abs(x) < .8 && z > -3.2)) continue; const y = floorAt(w.x, p.y, w.z); if (y === null || abs(y - p.y) > .35) continue; w.y = y;
      if (ex.some(e => e.w.distanceTo(w) < .95) || [0, 1, 2, 3].some(q => hit(w.clone().add(V(0, .7, 0)), w.clone().add(V(.5 * cos(q * PI / 2), .7, .5 * sin(q * PI / 2)))) < .5) || hit(w.clone().add(V(0, 1.2, 0)), eye) < w.distanceTo(eye) - .3) continue;
      const near = ex.find(e => !e.pair && e.w.distanceTo(w) < 1.9); if (near) near.pair = w; const nm = deck[ex.length]; ex.push({ w, x, z, does: act(nm, ex.length), a: actor(nm), id: 40 + ex.length, pair: near?.w, mood: R(), hold: R() > .62 ? ["phone", "icedCup", "bag", "phone"][floor(R(0, 3.99))] : null });
    }
    let walkers = 0; if (!P.room && want > 1) for (let k = 0; k < 14; k++) { const z = -R(3.2, 6), a = spot(-7, z), b = spot(7, z), y = floorAt(...a.clone().setY(p.y).toArray()), y2 = floorAt(...b.clone().setY(p.y).toArray()); if (y === null || y2 === null || abs(y - y2) > .1 || abs(y - p.y) > .35 || hit(a.clone().setY(y + .6), b.clone().setY(y + .6)) < 14) continue; if (ex.some(e => abs(e.z - z) < .7)) continue; const q = deck[ex.length]; if (q) ex.push({ walk: [a.setY(y), b.setY(y2)], a: actor(q), id: 60 + walkers, z, late: walkers * 9 }); if (++walkers > 2) break; }
    // animals, bicycles and motorbikes that pass by, only where the way is free
    const passing = []; if (!P.room && want > 0 && !/rain/.test(time)) for (const [j, kind] of PASSING(sc.place).entries()) { if (passing.length > 2) break; const ride = /bike|bicycle/.test(kind), W = ride ? 13 : 6, pick = ride ? [-5, -12] : [-1.5, -3.6]; for (let k = 0; k < 7; k++) { const z = R(pick[0], pick[1]), a = spot(-W, z), b = spot(W, z), ys = [-1, -.66, -.33, 0, .33, .66, 1].map(u => floorAt(...spot(W * u, z).setY(p.y).toArray())); if (ys.some(y => y === null || abs(y - p.y) > .3) || hit(a.clone().setY(p.y + .5), b.clone().setY(p.y + .5)) < W * 2 || ex.some(e => abs(e.z - z) < .8) || passing.some(e => abs(e.z - z) < .8)) continue; const g = map.part(kind); passing.push({ kind, g, z, W, ride, ys, late: R(0, 9), go: R() > .5 ? 1 : -1, v: ride ? R(3, 4.4) : R(.5, .9), a: ride && deck[ex.length + passing.length] ? actor(deck[ex.length + passing.length]) : null }); break; } }
    const water = P.mirror === "water" ? RIVER : typeof P.mirror === "number" ? P.mirror : P.water ?? null, above = (x, y, z) => { const a = V(x, y, z), b = V(x, y + 6, z), d = hit(a, b); return d < 6 ? y + d : P.room ? y + 1.2 : null; };
    const props = build(sc.props, { map, scene: world.scene, sets: story.sets || {}, spot, yaw, ground: (x, y, z) => P.room ? p.y : floorAt(x, y, z), water, ceiling: above, baseY: p.y });
    return { ...sc, props, passing, n: si, P, p, yaw, f, r, spot, cast, ex, time };
  };

  // ---------- what one person is doing at time t ----------
  const placeOf = (c, t) => { let x = c.keys[0][1], z = c.keys[0][2], d = 0, mv = 0, dx = 0, dz = 0; for (let i = 1; i < c.keys.length; i++) { const [a, x0, z0] = c.keys[i - 1], [b, x1, z1] = c.keys[i], L = hypot(x1 - x0, z1 - z0); if (t <= a) break; const u = clamp((t - a) / max(.001, b - a)), e = mix(u, ease(u), .5); x = mix(x0, x1, e); z = mix(z0, z1, e); d += L * e; if (u < 1 && L > .02) { mv = clamp(min((t - a) / .12, (b - t) / .15)); dx = (x1 - x0) / L; dz = (z1 - z0) / L; } } return { x, z, step: d / .40 * PI, mv, dx, dz }; };
  function state(sc, c, t) {
    let face = c.face || "soft", pose = "rest", was = "rest", at = -9, hands = c.hold ? { R: c.hold } : {}, sit = !!c.sit, act = null, actAt = 0, actEnd = 0, talk = 0, seen = null, down = false;
    const setPose = (q, when) => { if (q !== pose) { was = pose; pose = q; at = when; } };
    if (c.pose) pose = was = c.pose;
    for (const b of sc.beats) {
      if (t < b.start - .12) break; const mine = b.who === c.who, re = b.react?.[c.who], q = mine ? b : re;
      if (b.who && b.who !== "nar") seen = b.who;
      if (q?.face) face = q.face; if (q?.hold !== undefined) hands = q.hold ? { R: q.hold } : {};
      const on = t < b.end + .12, lead = b.start - .1;
      if (mine && b.say) { const F = b.face || face; setPose(b.pose || (on ? FEEL[F] || OPEN[(b.n + c.id) % OPEN.length] : c.pose || "rest"), on ? lead : b.end + .12); }
      else if (q?.pose) setPose(q.pose, lead); else if (on) setPose(LOUD.test(face) && re ? FEEL[face] || "rest" : c.pose || (pose === "rest" ? "rest" : pose), lead);
      const d = b.acts?.[c.who]; if (d) { act = d; actAt = b.start; actEnd = b.end; if (d === "sit") sit = true; if (d === "stand") sit = false; if (d === "faint" || d === "fall") down = b.start; if (d === "stand") down = false; }
    }
    const P = placeOf(c, t), h = floor(t * 30), m = mouth[c.who]; talk = m ? m[h] || 0 : 0; const B = (t + c.id * 1.7) % 3.4, u = ease((t - at) / .2), s = { t, id: c.id, face, talk, blink: B < .11, hands, sit, step: P.step, move: P.mv, pose: blend(POSE[was] || POSE.rest, POSE[pose] || POSE.rest, u), beat: talk * .5 };
    if (/phone|drinkCan|icedCup|bowl|book|mic|teacup|coco|money|angpao|flower|corn|skewer|clipboard/.test(hands.R || "") && pose === "rest") s.pose = blend(s.pose, POSE.mic, 1);
    // small changes in the hands while talking, so nobody is frozen
    if (talk > .05 && !hands.R) { const k = .5 + .5 * sin(t * 3.1 + c.id); s.pose = blend(s.pose, { L: s.pose.L.map((v, i) => v - [0, 3, 0][i]), R: s.pose.R.map((v, i) => v - [-2, 5, 0][i]) }, k); }
    s.nod = talk * .05; s.lean = .012 * sin(t * 1.3 + c.id * 2);
    if (/worry|shock/.test(face)) s.sweat = 1; if (/rage/.test(face)) { s.red = 1; s.steam = 1; } if (face === "angry") s.red = .45; if (/cry|sob|tears|hurt/.test(face)) s.tear = face === "tears" ? 1.5 : 3;
    const w = t - actAt, on = t < actEnd + .05;
    if (act && w > -.1) {
      if (act === "jump" && w < 1) s.jump = .30 * abs(sin(PI * w / .5)); if (act === "shake" && on) { s.headTurn = .5 * sin(w * 11); s.turn = .5 * sin(w * 11); } if (act === "nod" && w < 1.2) s.headY = 4 * abs(sin(w * 7));
      if (act === "laugh" && on) { s.beat = abs(sin(w * 15)); s.headY = -2 - 2 * sin(w * 15); } if (act === "tremble" && on) s.shiver = .012 * sin(t * 62); if (act === "dance" && on) { const k = .5 + .5 * sin(w * 7.5); s.pose = blend(POSE.dance1, POSE.dance2, ease(k)); s.beat = abs(sin(w * 7.5)); s.lean = .12 * sin(w * 7.5); s.notes = 1; }
      if (act === "bow" && w < 1.5) { const k = sin(PI * clamp(w / 1.5)); s.nod = .55 * k; s.headY = 9 * k; s.pose = POSE.sampeah; } if (act === "spin" && w < .9) s.spin = 2 * PI * ease(w / .9); if (act === "hide") s.crouch = .8 * ease(w / .25); if (act === "love" && on) s.heart = 1; if (act === "dizzy" && on) s.stars = 1; if (act === "sing" && on) s.notes = 1; if (act === "confused" && on) s.huh = 1; if (act === "idea" && on) s.idea = 1;
    }
    if (down !== false && t > down) { const k = clamp((t - down) / .5); s.rot = (c.x < 0 ? 1 : -1) * 1.5 * back(k); s.fall = k; s.stars = t - down < 2.4; }
    return { s, P, seen };
  }

  // ---------- cameras ----------
  // Is the way from a to b free, leaves included, and can the camera always see the people?
  const any = (a, b) => { const e = b.clone().sub(a), l = e.length(); ray.set(a, e.normalize()); ray.near = 0; ray.far = l; return ray.intersectObjects([...map.solid, ...map.soft], true).length > 0; };
  const openAir = (a, b, look) => [0, .12, .25, .4, .55, .7, .85].every(k => { const p = a.clone().lerp(b, k); return !any(p, look.clone().lerp(p, .2)) && [[1.1, 0, 0], [-1.1, 0, 0], [0, 1.1, 0], [0, -1.1, 0], [0, 0, 1.1], [0, 0, -1.1]].every(q => !any(p, p.clone().add(V(...q)))); });
  const headOf = (sc, c, t) => { const q = placeOf(c, t); return sc.spot(q.x, q.z).add(V(0, c.a.top * .80 - (c.sit ? .18 : 0), 0)); };
  function view(sc, b, i) {
    const t = min(b.end, b.start + .9), who = sc.cast.find(c => c.who === b.who), all = sc.cast.map(c => placeOf(c, max(t, b.start + .2))), inside = all.filter(q => abs(q.x) < 3.2), xs = (inside.length ? inside : all).map(q => q.x), mid = (min(...xs) + max(...xs)) / 2, span = max(...xs) - min(...xs);
    let shot = b.shot; const prev = sc.beats[i - 1];
    if (!shot) shot = i === 0 ? sc.P.air && sc.time !== "rain" && !story.scenes.slice(0, sc.n).some(q => q.place === sc.place) ? "air" : (sc.n === 0 && !sc.P.room ? "fly" : "wide") : !who ? "wide" : LOUD.test(b.face || "") ? "close" : sc.cast.length === 1 ? ["medium", "close", "wide"][i % 3] : prev?.who === b.who ? "close" : ["two", "medium", "over", "front", "close", "two"][(i + sc.n) % 6];
    if (shot === "air" && !sc.P.air) shot = "fly";
    if (shot === "air") { const at = ([x, y, z]) => sc.spot(x, z).add(V(0, y, 0)), pos = at(sc.P.air[0]), to = at(sc.P.air[1]); return { shot, pos, look: to, d: pos.distanceTo(to), from: pos.clone().add(V(0, pos.distanceTo(to) * .05, 0)).addScaledVector(sc.r, pos.distanceTo(to) * .07) }; }
    if (shot === "over" && (sc.cast.length < 2 || !who || who.sit)) shot = "medium"; if (/close|medium|low|front/.test(shot) && !who) shot = "two";
    const g = V(0, 0, 0), dir = o => sc.f.clone().multiplyScalar(cos(o)).addScaledVector(sc.r, sin(o)); let look, d, h, o = [0, .22, -.22, .45, -.45], fromY;
    if (/close|medium|low/.test(shot)) { look = headOf(sc, who, t); const z = shot === "medium" ? 3.5 : 2.35; d = z; look.y -= shot === "medium" ? .28 : .10; h = shot === "low" ? -.75 : .08; const q = who.x < mid - .1 ? .24 : who.x > mid + .1 ? -.24 : .12; o = [q, 0, -q, q * 2.2, -q * 2.2]; }
    else if (shot === "front") { const A = headOf(sc, who, t), q = who.x < mid - .1 ? 1 : who.x > mid + .1 ? -1 : 1, pos = A.clone().addScaledVector(sc.f, 2.65).addScaledVector(sc.r, .24 * q).add(V(0, .06, 0)), to = pos.clone().addScaledVector(sc.f, -6).add(V(0, -.75, 0)); if (hit(A, pos) > A.distanceTo(pos)) return { shot, pos, look: to, d: 2.65 }; return view(sc, { ...b, shot: "close" }, i); }
    else if (shot === "over") { const other = sc.cast.filter(c => c !== who).sort((a, c) => abs(a.x - who.x) - abs(c.x - who.x))[0], A = headOf(sc, who, t), B = headOf(sc, other, t), e = B.clone().sub(A).setY(0).normalize(), q = e.clone().cross(V(0, 1, 0)); if (q.dot(sc.f) < 0) q.negate(); const pos = B.clone().addScaledVector(e, .95).addScaledVector(q, .98).add(V(0, .16, 0)); if (hit(A, pos) > A.distanceTo(pos)) return { shot, pos, look: A.add(V(0, -.16, 0)), d: pos.distanceTo(A), hide: null, over: other.who }; return view(sc, { ...b, shot: "two" }, i); }
    else { look = sc.spot(mid, 0); const wide = shot !== "two"; d = max(wide ? sc.P.far || 7.0 : 4.5, (span + (wide ? 2.3 : 1.05)) / .40); look.y += wide ? 1.22 + max(0, (sc.P.far || 7) - 7) * .16 : .98; h = wide ? .9 + (sc.P.up || 0) : .42; if (wide && sc.P.tilt) look.y += sc.P.tilt; if (shot === "top") { h = 4.6; d *= .9; } }
    let best = null; for (const a of o) { const pos = look.clone().addScaledVector(dir(a), d).add(V(0, h, 0)), L = pos.distanceTo(look), q = hit(look, pos) - .25; if (q >= L - .3) { best = { pos, a, q: L }; break; } if (!best || q > best.q) best = { pos: look.clone().lerp(pos, max(.2, q / L)), a, q }; }
    const v = { shot, pos: best.pos, look, d: best.pos.distanceTo(look) };
    if (shot === "fly") for (const k of [.5, -.5, .25, -.25, 0]) { const from = look.clone().addScaledVector(dir(best.a + k), d * 2.6).add(V(0, 8.5, 0)); if (openAir(from, v.pos, look)) { v.from = from; break; } }
    return v;
  }
  const made = [], scene = i => { if (made[i]) return made[i]; const sc = made[i] = prepare(story.scenes[i], i); sc.views = sc.beats.map((b, j) => { const v = view(sc, b, j), pts = []; for (const c of sc.cast) { const q = placeOf(c, min(b.end, b.start + 1)); for (const x of [-.34, -.17, 0, .17, .34]) for (const y of [.12, .6, 1.05, 1.5]) pts.push(sc.spot(q.x + x, q.z).add(V(0, y, 0))); } for (const x of [-1, 0, 1]) for (const y of [-.5, 0, .5]) pts.push(v.look.clone().addScaledVector(sc.r, x * v.d * .16).add(V(0, y * v.d * .4, 0))); v.hid = inFront(v.pos, pts); const ahead = v.look.clone().sub(v.pos), D = hypot(ahead.x, ahead.z); ahead.y = 0; ahead.normalize(); for (const [id, c, w] of map.tall) { const e = c.clone().sub(v.pos).setY(0), z = e.dot(ahead), side = abs(ahead.x * e.z - ahead.z * e.x); if (z > -.5 && z < D - .6 && side < z * .24 + w + .1 && v.hid.length < 32 && !v.hid.includes(id)) v.hid.push(id); } return v; }); return sc; };

  let time = null, before = null;
  return {
    scene, people,
    draw(t) {
      const sc = scene(max(0, story.scenes.findLastIndex(s => t >= s.start))), scenes = story.scenes, bi = max(0, sc.beats.findLastIndex(b => t >= b.start - .12)), b = sc.beats[bi], v = sc.views[bi], next = scenes[sc.n + 1];
      if (time !== sc.time) world.setTime(time = sc.time); people.forEach(a => a.hide()); if (before !== sc) { before = sc; for (const m of map.movers) { const e = m.position.clone().sub(sc.p), x = e.dot(sc.r), z = e.dot(sc.f); m.visible = !(z > -.9 && z < 9.5 && abs(x) < 2.3); } } /* parked motorbikes do not stand in front of the people */ made.forEach(q => { q?.props.forEach(o => { o.g.visible = q === sc; }); q?.passing.forEach(o => { o.g.visible = q === sc; }); }); life.draw(t, sc.p);
      for (const o of sc.props) { const k = o.to ? clamp((t - sc.start - o.from) / (o.sec || (sc.end ?? story.length) - sc.start)) : 0, w = sc.spot(mix(o.x, (o.to?.[0] ?? 0) + o.off[0], k), mix(o.z, (o.to?.[1] ?? 0) + o.off[1], k)), q = o.float ? t * 1.3 + o.x * 2 : 0; o.g.position.set(w.x, o.y + (o.float ? .025 * sin(q) : 0), w.z); if (o.float) { o.g.rotation.x = .018 * sin(q * .8); o.g.rotation.z = .022 * sin(q * .9 + 1); } } glowPainted(); map.light(sc.props);
      const a = bi ? b.start - .12 : sc.start, z = bi + 1 < sc.beats.length ? sc.beats[bi + 1].start - .12 : next?.start ?? story.length, u = clamp((t - a) / max(.1, z - a)), cam = world.camera;
      cam.position.copy(v.from ? v.from.clone().lerp(v.pos, ease(clamp(u * 1.25))) : v.pos.clone().lerp(v.look, .055 * u)); cam.position.addScaledVector(sc.r, .02 * v.d * .1 * sin(t * .7)); cam.position.y += .006 * sin(t * 1.1);
      if (b.acts && Object.values(b.acts).some(q => /fall|faint/.test(q)) && t - b.start > .35 && t - b.start < .7) cam.position.y += .05 * sin(t * 70);
      for (let i = 0; i < 32; i++) U.hid.value[i] = v.hid[i] ?? -9; cam.lookAt(v.look); cam.updateMatrixWorld(); const right = V(1, 0, 0).applyQuaternion(cam.quaternion), seats = [];
      for (const c of sc.cast) {
        const { s, P, seen } = state(sc, c, t), w = sc.spot(P.x, P.z), y = floorAt(w.x, sc.p.y, w.z); if (abs(P.x) > 4.3 && P.mv < .02) continue;
        const mate = seen && seen !== c.who ? sc.cast.find(q => q.who === seen) : b.to === "camera" ? null : sc.cast.find(q => q.who === b.to) || sc.cast.filter(q => q !== c).sort((m, n) => abs(m.x - c.x) - abs(n.x - c.x))[0], o = mate && placeOf(mate, t), face = o ? clamp(atan2(o.x - P.x, max(.25, o.z - P.z + 1.25)), -.95, .95) : 0;
        let yaw = sc.yaw + face * (v.over ? 1.25 : .62); if (P.mv > .02) { const q = sc.r.clone().multiplyScalar(P.dx).addScaledVector(sc.f, P.dz); let d = atan2(q.x, q.z) - yaw; d = atan2(sin(d), cos(d)); yaw += d * P.mv; } if (s.spin) yaw += s.spin;
        const look = V(sin(yaw), 0, cos(yaw)), k = look.dot(right), toCam = look.dot(cam.position.clone().sub(w).setY(0).normalize()); s.turn = s.turn ?? clamp(k * 1.25, -1, 1); s.dir = P.mv > .02 ? k : 0; s.look = o ? clamp(k * 2, -1, 1) * .7 : 0; if (flat && (toCam < -.25 || (v.over === c.who))) s.back = true; if (flat && s.fall) s.turn = 0;
        Object.assign(s, { x: w.x + (s.shiver || 0), y: y === null || abs(y - sc.p.y) > .6 ? sc.p.y : y, z: w.z, yaw }); if (s.fall) s.y += .22 * s.fall; c.a.show(s); if (s.sit) seats.push([s, yaw]);
      }
      for (const e of sc.passing) { const L = e.W * 2 + 5, q = ((t - sc.start) * e.v + e.late + (e.ride ? 0 : 3)) % L, x = (q - L / 2) * e.go, u = clamp((x / e.W + 1) / 2) * 6, i = min(5, floor(u)), w = sc.spot(x, e.z), f = sc.r.clone().multiplyScalar(e.go); w.y = mix(e.ys[i], e.ys[i + 1], u - i); e.g.visible = abs(x) < e.W; e.g.position.copy(w); if (!e.ride) e.g.position.y += .035 * abs(sin(t * 9)); e.g.rotation.y = atan2(f.x, f.z) - (/dog|cat/.test(e.kind) ? 0 : PI / 2);
        if (e.a && e.g.visible) { const k = f.dot(right); e.a.show({ t, id: 80, x: w.x - f.x * .12, y: w.y + .34, z: w.z - f.z * .12, yaw: atan2(f.x, f.z), dir: k, turn: k, sit: 1, face: "calm", pose: POSE.drive, blink: t % 3 < .1 }); } }
      for (const e of sc.ex) {
        if (e.walk) { const L = 14, q = ((t - sc.start) * (1.25 - .1 * (e.id - 60)) + 3 + e.late) % (L * 2), go = q < L, k = (go ? q : 2 * L - q) / L, w = e.walk[0].clone().lerp(e.walk[1], k), d = go ? 1 : -1, f = sc.r.clone().multiplyScalar(d), kk = f.dot(right); e.a.show({ t, id: e.id, x: w.x, y: w.y, z: w.z, step: q / .4 * PI, move: 1, dir: kk, turn: kk, yaw: atan2(f.x, f.z), face: "calm", blink: (t + 1) % 3.1 < .1 }); continue; }
        if (/close/.test(v.shot) && e.w.distanceTo(cam.position) < 1.6) continue;
        const D = DOING[e.does]; if (D) { const q = .5 + .5 * sin(t * D.speed + e.id), yaw = atan2(sc.f.x, sc.f.z) + (e.x > 0 ? -.45 : .45) + .12 * sin(t * .4 + e.id), k = V(sin(yaw), 0, cos(yaw)).dot(right), sh = (D.step || 0) * sin(t * D.speed * .5 + e.id); e.a.show({ t, id: e.id, x: e.w.x + sc.r.x * sh, y: e.w.y + (D.hop || 0) * abs(sin(t * D.speed + e.id)), z: e.w.z + sc.r.z * sh, yaw, turn: clamp(k, -1, 1), face: ["happy", "calm", "soft", "grin"][e.id % 4], talk: D.talk ? max(0, .4 * sin(t * 12 + e.id) * (sin(t * .8 + e.id) > -.2 ? 1 : 0)) : 0, blink: (t + e.id) % 3.3 < .1, hands: D.hold ? { R: D.hold } : {}, pose: blend(POSE[D.pose[0]], POSE[D.pose[1]], ease(q)) }); continue; }
        const to = e.pair ? e.pair.clone().sub(e.w) : sc.f.clone().multiplyScalar(-.25).addScaledVector(sc.r, e.mood > .5 ? .8 : -.8).addScaledVector(sc.f, .6), yaw = atan2(to.x, to.z) + .1 * sin(t * .5 + e.id), q = V(sin(yaw), 0, cos(yaw)), k = q.dot(right), chat = e.pair && sin(t * .9 + e.id * 2.4) > 0; e.a.show({ t, id: e.id, x: e.w.x, y: e.w.y, z: e.w.z, yaw, turn: clamp(k, -1, 1), face: ["happy", "calm", "grin", "soft"][e.id % 4], talk: chat ? .35 + .3 * sin(t * 13 + e.id) : 0, blink: (t + e.id) % 3.3 < .1, hands: e.hold ? { R: e.hold } : {}, pose: e.hold === "bag" ? POSE.rest : e.hold ? POSE.mic : chat ? blend(POSE.rest, POSE.chest, .5 + .5 * sin(t * 2 + e.id)) : POSE.rest });
      }
      seats.forEach(([s, yaw], i) => { if (!stools[i]) { stools[i] = makeProp(i % 2 ? "stoolRed" : "stool"); stools[i].traverse(o => { o.visible = true; }); world.scene.add(stools[i]); } const g = stools[i], h = flat ? .33 : .45; g.visible = true; g.scale.set(.011, h / 27, .011); g.position.set(s.x, s.y + h - .01, s.z).addScaledVector(V(sin(yaw), 0, cos(yaw)), flat ? -.10 : -.03); g.rotation.y = yaw; }); for (let i = seats.length; i < stools.length; i++) stools[i].visible = false;
      const edge = min(t - sc.start, next ? next.start - t : 9), same = q => q && q.place === sc.place && q.time === sc.time, dark = t - sc.start < .2 ? (sc.n && !same(scenes[sc.n - 1]) ? 1 - (t - sc.start) / .2 : 0) : next && next.start - t < .2 && !same(next) ? 1 - (next.start - t) / .2 : 0;
      const wet = sc.time === "rain", night = /night/i.test(sc.time), mirror = sc.P.mirror && !/close/.test(v.shot) ? [sc.P.mirror === "water" ? RIVER : sc.P.mirror, sc.P.mirror === "water" ? 1 : -1] : sc.P.room ? [sc.p.y, .75] : wet || night ? [sc.p.y, wet ? 1 : .8] : null, mood = sc.mood, k = clamp((t - sc.start) / .6);
      world.render(t, sc.p, { mirror, focus: v.shot === "front" ? 2.65 : cam.position.distanceTo(v.look), blur: v.shot === "front" ? .55 : /close/.test(v.shot) ? 1 : /medium|over/.test(v.shot) ? .8 : .35, dark: clamp(dark), sad: /sad/.test(mood) ? .75 * k : 0, warm: /warm|love|happy/.test(mood) ? .7 * k : 0, raining: wet && !sc.P.room, inAir: sc.P.room ? [] : [...(sc.time === "night" ? ["fireflies", ...(sc.P.mirror === "water" ? ["lanterns"] : [])] : wet ? [] : ["petals"]), ...(sc.sky === "fireworks" ? ["fireworks"] : [])], skyAt: sc.p.clone().addScaledVector(cam.position.clone().sub(v.look).setY(0).normalize(), -48) });
      return v.shot;
    },
  };
}
