// Walk around the map like in a game. Start it with: python3 tools/walk.py
import * as THREE from "three";
import { makeWorld, V, RIVER } from "./engine.js";
import { loadMap } from "./map.js";
import { PLACES } from "./places.js";
import { LIVES, DOING } from "./world.js";
import { makeLife } from "./life.js";
import { makeAnimals } from "./animals.js"; import { makeMarket } from "./market.js"; import { makeHallPeople } from "./badminton.js";
import { LOOKS, POSE, blend, height, clamp, ease, makeFlat } from "./people2d.js";
const { sin, cos, PI, abs, min, max, hypot, atan2 } = Math, $ = id => document.getElementById(id), wrap = a => atan2(sin(a), cos(a)), G = 9.8, RADIUS = .34;
const canvas = $("scene"), ask = new URLSearchParams(location.search), scale = min(1, (Number(ask.get("quality")) || 1100) / innerHeight), size = [innerWidth, innerHeight].map(v => max(320, Math.round(v * scale / 2) * 2));
await document.fonts.ready;
const world = makeWorld(canvas, true, size), map = await loadMap(world), life = makeLife(world), animals = makeAnimals(world, map), market = makeMarket(world, map), hall = makeHallPeople(world, map.badminton), cam = world.camera; cam.fov = 46; cam.updateProjectionMatrix();
const makeActor = n => makeFlat(world, n, { res: 2, tall: height(LOOKS[n]) * (/^(kid|kidboy|kid1|kid2)$/.test(n) ? .0102 : .0117) });

// ---------- what is near: only these things are asked "are you in the way?" ----------
const ray = new THREE.Raycaster(), ball = new THREE.Sphere(), each = [], DOWN = V(0, -1, 0); ray.layers.enableAll();
for (const [list, floor] of [[map.solid, false], [map.ground, true]]) for (const top of list) top.traverse(o => { if (!o.isMesh) return; o.updateWorldMatrix(true, false); if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); ball.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld); each.push({ o, floor, c: ball.center.clone(), r: ball.radius }); });
let near = { wall: [], floor: [] }, nearAt = V(1e9, 0, 0);
const gather = p => { if (p.distanceTo(nearAt) < 3) return; nearAt.copy(p); near = { wall: [], floor: [] }; for (const q of each) if (q.c.distanceTo(p) < q.r + 13) near[q.floor ? "floor" : "wall"].push(q.o); };
const cast = (list, from, dir, far) => { ray.set(from, dir); ray.near = 0; ray.far = far; return ray.intersectObjects(list, false)[0]; };
const floorAt = (x, y, z, up = .6, far = 60) => cast(near.floor, V(x, y + up, z), DOWN, far)?.point.y ?? null;
const waterAt = (x, z) => hypot(x + 55, z + 173) < 12.6 ? 4.18 : hypot(x + 106, z + 126) < 15.5 ? .5 : abs(x - 58 - 5 * sin(-z / 26)) < 8 && z > -100 ? RIVER : -99;

// ---------- you ----------
const me = { who: LOOKS[ask.get("who")] ? ask.get("who") : "songha", p: V(), vy: 0, yaw: PI, step: 0, move: 0, land: true }, view = { yaw: 0, tilt: .16, far: 6.2, now: 6.2 }; let actor = makeActor(me.who), time = "day", hour = "day", room = false, fly = false, base = V();
const keys = new Set(), people = [];
function go(name) {
  const P = PLACES[name], { p, yaw } = map.spot(P.spot), a = P.yaw === undefined ? yaw : P.yaw * PI / 180; me.p.copy(p); base.copy(p); nearAt.set(1e9, 0, 0); gather(me.p); if (!P.room) { const y = floorAt(p.x, p.y, p.z); if (y !== null) me.p.y = y; }
  me.vy = 0; me.yaw = a + PI; view.yaw = a; view.tilt = .16; view.now = 2.5; room = !!P.room; $("place").value = name; setTime(time);
}
function setTime(t) { time = t; hour = t === "night" ? "night" : /sunset|golden/.test(t) ? "sunset" : "day"; world.setTime(PLACES[$("place").value]?.light && room ? PLACES[$("place").value].light : room ? (t === "night" ? "insideNight" : "inside") : t); settle(); }

// ---------- the people who live here: each one is where the plan of the day says ----------
function settle() {
  for (const q of people) q.a?.hide(); const old = new Map(people.map(q => [q.n, q.a])), seats = {}; people.length = 0;
  for (const [n, l] of Object.entries(LIVES)) { const [place, does] = l[hour]; if (n === me.who || !PLACES[place]) continue; const P = PLACES[place], { p, yaw } = map.spot(P.spot), a = P.yaw === undefined ? yaw : P.yaw * PI / 180, k = seats[place] = (seats[place] ?? -1) + 1; people.push({ n, a: old.get(n), does, l, yaw: a, id: people.length + 1, home: p.clone(), side: [1.5, -1.5, 2.7, -2.7, .2][k % 5], placed: false }); }
}
const seat = q => { const r = V(cos(q.yaw), 0, -sin(q.yaw)), f = V(sin(q.yaw), 0, cos(q.yaw)); for (const [x, z] of [[q.side, -.7], [q.side, .4], [-q.side, -.5], [q.side * .6, .2], [0, 0]]) { const w = q.home.clone().addScaledVector(r, x).addScaledVector(f, z), y = floorAt(w.x, w.y, w.z); if (y === null || abs(y - q.home.y) > .5) continue; const up = V(w.x, y + .7, w.z); if ([0, 1, 2, 3].some(i => cast(near.wall, up, V(cos(i * PI / 2), 0, sin(i * PI / 2)), .4))) continue; q.p = w.setY(y); break; } q.p ??= q.home.clone(); q.placed = true; };

// ---------- keys, mouse and menus ----------
const LETTER = { KeyW: "up", ArrowUp: "up", KeyS: "down", ArrowDown: "down", KeyA: "left", ArrowLeft: "left", KeyD: "right", ArrowRight: "right", ShiftLeft: "run", ShiftRight: "run", Space: "jump", KeyC: "sink" };
addEventListener("keydown", e => { if (/SELECT/.test(e.target.tagName)) return; if (e.code === "KeyF" && !e.repeat) $("fly").click(); const k = LETTER[e.code]; if (k && !(e.target.tagName === "BUTTON" && k === "jump")) { keys.add(k); e.preventDefault(); } });
addEventListener("keyup", e => keys.delete(LETTER[e.code])); addEventListener("blur", () => keys.clear());
canvas.addEventListener("pointerdown", e => { canvas.setPointerCapture(e.pointerId); canvas.focus(); }); canvas.addEventListener("pointermove", e => { if (!e.buttons) return; view.yaw -= e.movementX * .005; view.tilt = clamp(view.tilt + e.movementY * .004, -.35, 1.3); });
canvas.addEventListener("wheel", e => { e.preventDefault(); view.far = clamp(view.far * Math.exp(e.deltaY * .001), 2.2, 30); }, { passive: false });
const nice = n => n.replace(/_/g, " ").replace(/^./, c => c.toUpperCase()), fill = (el, names) => names.forEach(n => el.add(new Option(nice(n), n)));
fill($("place"), Object.keys(PLACES)); fill($("me"), Object.keys(LIVES)); $("me").value = me.who;
$("place").onchange = e => { go(e.target.value); canvas.focus(); }; $("time").onchange = e => { setTime(e.target.value); canvas.focus(); };
$("me").onchange = e => { actor.hide(); me.who = e.target.value; actor = makeActor(me.who); settle(); canvas.focus(); };
$("fly").onclick = () => { fly = !fly; $("fly").setAttribute("aria-pressed", fly); me.vy = 0; $("help").textContent = fly ? "Fly: W A S D. Up: Space. Down: C. Faster: Shift. Press F to walk again." : "Walk: W A S D or arrows. Run: Shift. Jump: Space. Look: drag the mouse. Zoom: wheel."; canvas.focus(); };

// ---------- one moment ----------
function walk(dt) {
  const x = (keys.has("right") ? 1 : 0) - (keys.has("left") ? 1 : 0), z = (keys.has("up") ? 1 : 0) - (keys.has("down") ? 1 : 0), on = x || z, run = keys.has("run"), f = V(-sin(view.yaw), 0, -cos(view.yaw)), r = V(cos(view.yaw), 0, -sin(view.yaw)), d = f.multiplyScalar(z).addScaledVector(r, x); if (on) d.normalize();
  const speed = fly ? (run ? 34 : 13) : run ? 6.2 : 2.9; me.move += ((on ? 1 : 0) - me.move) * min(1, dt * 12); if (on) { me.yaw += wrap(atan2(d.x, d.z) - me.yaw) * min(1, dt * 12); me.step += speed * dt / (run ? .62 : .40) * PI; }
  if (fly) { me.p.addScaledVector(d, speed * dt); me.p.y = clamp(me.p.y + ((keys.has("jump") ? 1 : 0) - (keys.has("sink") ? 1 : 0)) * speed * .6 * dt, .1, 120); gather(me.p); return; }
  gather(me.p); let left = on ? speed * dt : 0;
  while (left > 0) {      // small steps, and slide along a wall
    const s = min(.12, left); left -= s; for (const a of [V(d.x, 0, 0), V(0, 0, d.z)]) { const L = a.length() * s; if (L < 1e-5) continue; a.normalize(); const blocked = [.62, 1.15].some(h => [-.2, 0, .2].some(q => cast(near.wall, V(me.p.x + a.z * q, me.p.y + h, me.p.z + a.x * q), a, RADIUS + L))); if (blocked) continue; const n = me.p.clone().addScaledVector(a, L), y = room ? base.y : floorAt(n.x, n.y, n.z); if (y === null) continue; me.p.x = n.x; me.p.z = n.z; }
  }
  const floor = room ? base.y : max(floorAt(me.p.x, me.p.y, me.p.z) ?? me.p.y, waterAt(me.p.x, me.p.z) - .62);
  if (me.land && keys.has("jump")) { me.vy = 4.1; me.land = false; } me.vy -= G * dt; me.p.y += me.vy * dt;
  if (me.p.y <= floor || (me.land && me.p.y - floor < .32)) { me.p.y = me.land ? me.p.y + (floor - me.p.y) * min(1, dt * 18) : floor; if (me.p.y < floor - .5) me.p.y = floor; me.vy = 0; me.land = true; } else me.land = false;
}
let before = performance.now(), T = 0, n = 0;
function frame(now) {
  const dt = min(.05, (now - before) / 1000); before = now; T += dt; n++; walk(dt);
  const head = me.p.clone().add(V(0, 1.25, 0)), back = V(sin(view.yaw) * cos(view.tilt), sin(view.tilt), cos(view.yaw) * cos(view.tilt)), want = room ? min(view.far, 4.2) : view.far, h = fly ? null : cast(near.wall, head, back, want + .3), free = h ? max(1.1, h.distance - .3) : want; view.now += (free - view.now) * (free < view.now ? 1 : min(1, dt * 4));
  cam.position.copy(head).addScaledVector(back, view.now); if (!room && !fly) { const y = floorAt(cam.position.x, cam.position.y, cam.position.z, 1.5, 6); if (y !== null && cam.position.y < y + .25) cam.position.y = y + .25; } cam.lookAt(head); cam.updateMatrixWorld(); const right = V(1, 0, 0).applyQuaternion(cam.quaternion);
  const body = (yaw, p) => { const look = V(sin(yaw), 0, cos(yaw)), k = look.dot(right); return { k, back: look.dot(cam.position.clone().sub(p).setY(0).normalize()) < -.25 }; }, b = body(me.yaw, me.p), run = keys.has("run");
  actor.show({ t: T, id: 1, x: me.p.x, y: me.p.y, z: me.p.z, yaw: me.yaw, turn: clamp(b.k * 1.25, -1, 1), dir: me.move > .1 ? b.k : 0, back: b.back, step: me.step, move: me.move, face: me.land ? "happy" : "grin", blink: T % 3.3 < .1, talk: 0, hands: {}, pose: me.land ? run && me.move > .5 ? POSE.run : POSE.rest : POSE.up });
  let close = null, best = 2.6;
  for (const q of people) {
    const D = q.home.distanceTo(me.p); if (D > 42) { q.a?.hide(); continue; } if (!q.placed) { if (D > 11) { if (!q.p) { const keep = nearAt.clone(); nearAt.set(1e9, 0, 0); gather(q.home); seat(q); nearAt.set(1e9, 0, 0); gather(me.p); } } else seat(q); } if (!q.a) { if (n % 3) continue; q.a = makeActor(q.n); } if ((n + q.id) % 2) continue;
    const A = DOING[q.does] || DOING.rest, d = q.p.distanceTo(me.p), u = .5 + .5 * sin(T * A.speed + q.id), to = d < 3.2 ? atan2(me.p.x - q.p.x, me.p.z - q.p.z) : q.yaw + .12 * sin(T * .4 + q.id), B = body(to, q.p); if (d < best) { best = d; close = q; }
    q.a.show({ t: T, id: q.id, x: q.p.x, y: q.p.y + (A.hop || 0) * abs(sin(T * A.speed + q.id)), z: q.p.z, yaw: to, turn: clamp(B.k, -1, 1), back: B.back, face: d < 3.2 ? "happy" : ["happy", "calm", "soft", "grin"][q.id % 4], talk: A.talk ? max(0, .4 * sin(T * 12 + q.id)) : 0, blink: (T + q.id) % 3.3 < .1, hands: A.hold ? { R: A.hold } : {}, pose: d < 2.6 ? POSE.wave : blend(POSE[A.pose[0]], POSE[A.pose[1]], ease(u)) });
  }
  if (n % 10 === 0) $("who").textContent = close ? `${nice(close.n)}: ${close.l.work}. Family: ${close.l.family}.` : "";
  hall.draw(T, me.p); life.draw(T, me.p); animals.draw(T, me.p, world.camera.position, [], time === "night"); market.draw(T, me.p, { time, step: n + 1, far: 24, most: 20, avoid: [me.who] }); const lake = hypot(me.p.x + 106, me.p.z + 126) < 45 ? .5 : hypot(me.p.x + 55, me.p.z + 165) < 40 ? 4.18 : null, river = abs(me.p.x - 58) < 32 && me.p.z > -100, wet = time === "rain", night = time === "night";
  world.render(T, me.p, { mirror: room || fly ? null : lake !== null ? [lake, -1] : river ? [RIVER, 1] : [me.p.y, wet || night ? .8 : .7], focus: max(2, view.now), blur: .15, raining: wet && !room, inAir: room || wet ? [] : night ? ["fireflies", ...(river ? ["lanterns"] : [])] : ["petals"] });
  window.WALK.fps += ((1 / max(.001, dt)) - window.WALK.fps) * .05; 
}
const loop = now => { frame(now); requestAnimationFrame(loop); };
// a window of another shape needs a new picture size: open the page again at the same place
let resized; addEventListener("resize", () => { clearTimeout(resized); resized = setTimeout(() => { if (abs(innerWidth / innerHeight / (size[0] / size[1]) - 1) > .12) { ask.set("place", $("place").value); ask.set("who", me.who); location.search = ask; } }, 600); });
// step(sec) moves time forward by hand, for tests
window.WALK = { step: sec => { for (let i = 0; i < sec * 60; i++) walk(1 / 60); }, me, view, people, go, setTime, keys, fps: 60, size };
go(PLACES[ask.get("place")] ? ask.get("place") : "village"); $("wait").remove(); canvas.focus(); requestAnimationFrame(loop);
