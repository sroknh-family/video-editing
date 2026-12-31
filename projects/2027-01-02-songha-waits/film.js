// «Songha Waits», Part 3: he waits in the café the way Lina once waited for him.
import * as THREE from "three";
import { makeWorld, play, V } from "./engine.js";
import { makeSet, C } from "./set.js";
import { makeWeather } from "./weather.js";
import { makeActor, track, POSE, blend, clamp, ease, mix, back } from "./people.js";
import { makeOverlay } from "./overlay.js";

const { sin, cos, PI, abs, min, max, floor, exp } = Math;
const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], at = (n, p) => mix(S(n), E(n), p);
const on = (t, a, b) => t >= a && t < b, up = (t, a, d = .4) => ease((t - a) / d);
const talk = (who, t) => mouth[who]?.[floor(t * 30)] || 0;
const last = (t, keys) => { let v = keys[0][1]; for (const [a, x] of keys) if (t >= a) v = x; return v; };
const acting = (t, keys, d = .3) => {
  let i = 0; for (let k = 0; k < keys.length; k++) if (t >= keys[k][0]) i = k;
  const b = POSE[keys[i][1]]; return i ? blend(POSE[keys[i - 1][1]], b, back((t - keys[i][0]) / d)) : b;
};
const curve = (t, keys) => { if (t <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return mix(keys[i - 1][1], keys[i][1], ease((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]))); return keys.at(-1)[1]; };
// Uneven sobs: a few quick shakes, then a breath
const sob = t => clamp(1.25 * sin(t * 1.55) + .45) * Math.pow(max(0, sin(t * 11.5)), 2);
const crying = (t, k = 1) => { const s = sob(t); return { sob: s, headY: 6 * k + 3.4 * s * k, headX: .9 * s * k * sin(t * 37), squash: .034 * s * k, tear: 3, blush: 1 }; };

play(M.length, async () => {
  await Promise.all([document.fonts.load("60px KKoulen", "ផ្សារ"), document.fonts.load("700 60px KBat", "ផ្សារ"), document.fonts.load("700 60px Latin", "a")]);
  const w = makeWorld(document.getElementById("scene")), set = makeSet(w), weather = makeWeather(w), cam = w.camera, over = makeOverlay();
  const CX = C.cafeX, RX = C.roomX, SX = CX + .86, SZ = -.36, GX = CX - .86;
  const mk = (look, res, tall) => makeActor(w, look, { res, tall });
  const A = { songha: mk("songha", 7.2, 1.72), lina: mk("lina", 7.2, 1.60), student: mk("waiter", 6.6, 1.60) };
  const crowd = Array.from({ length: 12 }, (_, i) => mk("c" + i, 4.2));

  // A dawn sky for the morning
  const nightSky = w.dome.material.map, dawn = (() => {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const g = c.getContext("2d"), q = g.createLinearGradient(0, 0, 0, 290);
    [["#3c5fae", 0], ["#7f86c8", .45], ["#f0a08c", .78], ["#ffd890", 1]].forEach(([s, a]) => q.addColorStop(a, s)); g.fillStyle = q; g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 46; i++) { const x = (i * 197) % 1024, y = 130 + (i * 61) % 110; g.fillStyle = "rgba(255,214,190,.16)"; g.beginPath(); g.ellipse(x, y, 60 + (i * 13) % 60, 5 + i % 6, 0, 0, 7); g.fill(); }
    const m = new THREE.CanvasTexture(c); m.colorSpace = THREE.SRGBColorSpace; return m;
  })();

  // Puddle of light under him when he falls, and his breath of hope: one soft moving light
  const spot = new THREE.PointLight("#9fb8ff", 0, 9, 1.4); w.scene.add(spot);

  // ---------- Songha ----------
  const FX = -.15, FZ = 2.3;                    // where he falls, in front of the palace
  const DOOR = [6.05, -.35], MEET = [5.62, 2.35]; // the café door, and where they meet
  function songha(t) {
    const b = { t, id: 1, talk: talk("songha", t), blink: (t * .29) % 1 < .03, nohat: 1, neck: 1 };
    const seat = { x: SX, z: SZ, sit: 1 };
    if (t < M.out) { // morning in his room: he closes the computer
      const type = structuredClone(POSE.type), q = t < M.shut - .4 ? sin(t * 22) * 2.2 : 0; type.L[1] += q; type.R[1] -= q;
      const stand = up(t, M.shut + 1.1, .6);
      return { ...b, x: RX, z: -.48, y: .22 * (1 - stand), sit: stand > .5 ? 0 : 1, tired: 1, nohat: t > M.shut + .5 ? 1 : 0, neck: t > M.shut + .5 ? 1 : 0,
        pose: t < M.shut - .3 ? type : acting(t, [[0, "type"], [M.shut - .3, "stop"], [M.shut + .1, "table"], [M.shut + .8, "chest"]], .3),
        face: last(t, [[0, "focus"], [M.shut, "serious"], [M.shut + 1.1, "sadsmile"]]), squash: .10 * sin(up(t, M.shut + .95, .5) * PI), headY: 4 * (1 - up(t, M.shut + .6)) };
    }
    if (t < M.sit) { const p = track([[M.out - .4, 4.3, 3.9], [M.sit + .5, DOOR[0], -.2]], t, { stride: .44 }); return { ...b, ...p, back: 1, dir: .35, pose: POSE.run, lean: .05, wind: -.7 }; }
    if (t < M.song) { // he waits
      return { ...b, ...seat, hands: on(t, M.sit, M.ask) ? { R: "phone" } : {},
        pose: acting(t, [[0, "phone"], [at(2, .5), "listen"], [E(2) + .1, "phone"], [M.ask, "rest"], [S(4) - .1, "stop"], [at(4, .3), "pointL"], [E(4) + .2, "table"], [M.lapse + 1.2, "think"], [M.lapse + 2.4, "hips"], [M.lapse + 3.6, "table"], [M.lapse + 4.6, "think"], [S(6), "rest"], [S(7) + .2, "stop"], [at(7, .4), "heart"], [S(8), "pointL"], [at(8, .55), "heart"], [E(8) - .5, "cover"]], .4),
        face: last(t, [[0, "soft"], [at(2, .6), "sadsmile"], [M.ask, "calm"], [S(4) + .3, "sadsmile"], [M.lapse + 1.2, "soft"], [M.lapse + 2.8, "serious"], [M.lapse + 4.2, "gloom"], [S(7) - .3, "sadsmile"], [at(7, .4), "gloom"], [S(8), "tears"]]),
        tear: t > at(8, .5) ? 1.5 : 0, turn: on(t, M.ask, S(5) - .8) || on(t, S(6) - .5, at(7, .3)) ? .05 : on(t, S(2) - 1, E(2)) ? -.1 : -.55, look: t > S(7) ? -.8 : 0, headY: 3 * up(t, S(7)), lean: -.04 * up(t, S(8)), headX: -1.5 * up(t, S(8)) };
    }
    if (t < M.rain) { // the song, inside the café
      if (t < M.open) return { ...b, ...seat, tear: 1.5, tired: 1, face: "gloom", pose: acting(t, [[0, "cover"], [M.song + 2.2, "table"], [M.song + 4.2, "heart"]], .9), turn: -.5 * up(t, M.song + 1.5, 1.2), headY: 5, bow: 2, lean: .03 * sin(t) };
      if (t < M.sink + .1) { // the bell rings: he jumps up. It is not her.
        const j = up(t, M.open + .30, .28), dn = up(t, M.sink - .9, .8);
        return { ...b, x: SX + .02, z: SZ + .10 * j, sit: j > .4 && dn < .6 ? 0 : 1, tear: 1.5, turn: .85, look: 1, face: last(t, [[0, "hope"], [M.open + 1.5, "worry"], [M.open + 2.3, "gloom"]]),
          pose: acting(t, [[0, "stop"], [M.open + .5, "reach"], [M.open + 2.2, "slump"]], .35), squash: -.13 * sin(clamp((t - M.open - .15) / .5) * PI) + .10 * sin(dn * PI), headY: -3 * j * (1 - dn) + 6 * dn, lean: .09 * j * (1 - dn) };
      }
      if (t < M.ghost + .9) { const k = up(t, M.sink, 1); return { ...b, ...seat, tired: 1, ...crying(t, .55 * k), bow: 3 * k, turn: -.1, face: last(t, [[0, "gloom"], [M.sink + 1.6, "cry"]]), pose: acting(t, [[0, "slump"], [M.sink + 1.0, "wipe1"], [M.sink + 2.4, "wipe2"], [M.sink + 3.8, "heart"]], .5) }; }
      if (t < M.gone + .35) { // he sees her in her old chair
        const r = up(t, M.gone - 2.6, 2.1); return { ...b, x: SX - .16 * r, z: SZ, sit: 1, tear: 1.5, turn: -.85, look: -1, lean: -.16 * r, face: last(t, [[0, "hope"], [M.ghost + 2.2, "tears"], [M.ghost + 3.4, "sadsmile"], [M.gone - .05, "hope"]]), pose: blend(POSE.heart, POSE.reachL, r), headX: -3 * r }; }
      if (t < M.seen) { const d = up(t, M.gone + .4, 1.1), k = up(t, M.sob, .6); return { ...b, x: SX - .16 * (1 - d), z: SZ, sit: 1, ...crying(t, 1.25 * k + .2), bow: 4 * k, turn: -.85 * (1 - d), lean: -.16 * (1 - d) + .06 * sin(t * 1.1) * k - .10 * k, face: t < M.sob ? "cry" : "sob",
        pose: t < M.sob ? blend(POSE.reachL, POSE.slump, d) : acting(t, [[0, "slump"], [M.sob, "cover"], [M.sob + 1.5, "wipe2"], [M.sob + 3.3, "cover"]], .35) }; }
      if (t < M.run) { const j = up(t, M.seen + .55, .25); return { ...b, x: SX + .05 * j, z: SZ + .15 * j, sit: j > .4 ? 0 : 1, tear: 1.5, face: "hope", turn: -.9, look: -1, pose: acting(t, [[0, "cover"], [M.seen + .25, "stop"], [M.seen + .8, "reachL"]], .22), squash: -.14 * sin(clamp((t - M.seen - .4) / .5) * PI), lean: -.10 * j }; }
      const p = track([[M.run, SX + .05, SZ + .15], [M.run + .5, CX + 1.75, -.4], [M.rain - .1, CX + 2.4, -3.3]], t, { stride: .55 }); return { ...b, ...p, back: 1, dir: .6, pose: POSE.run, lean: .16, wind: -1, face: "worry" };
    }
    if (t < M.songEnd) { // the rain
      const wetness = up(t, M.rain, 1.2);
      if (t < M.lost) { const p = track([[M.rain - .3, DOOR[0], DOOR[1]], [M.lost, FX, FZ]], t, { stride: .62 }); return { ...b, ...p, wet: wetness, tear: 3, wind: 1.1, lean: -.20 * p.move, pose: blend(POSE.run, POSE.reachL, .35 + .35 * sin(t * 9)), face: "hope", turn: -.7, jump: .05 * abs(sin(p.step)) * p.move }; }
      if (t < M.fall) { const u = (t - M.lost) / (M.fall - M.lost), a = sin(u * PI * 3.1); return { ...b, x: FX, z: FZ, wet: 1, tear: 3, wind: a > 0 ? -1 : 1, turn: .95 * a, look: a, step: t * 5, move: .28, dir: a, pose: acting(t, [[0, "reach"], [M.lost + 1.0, "reachL"], [M.lost + 2.1, "heart"], [M.lost + 3.3, "stop"]], .4), face: last(t, [[0, "hope"], [M.lost + 2.1, "worry"], [M.lost + 3.2, "sob"]]), sob: sob(t), headY: -4 * up(t, M.lost + 3.2), lean: .08 * a }; }
      const f = up(t, M.fall + .10, .38), scream = up(t, M.fall + 1.6, .5) * (1 - up(t, M.fall + 3.5, .8));
      const c = crying(t, 1.2); return { ...b, x: FX, z: FZ, wet: 1, wind: -.9, ...c, crouch: f, headY: c.headY * (1 - scream) + 8 * f * (1 - scream) - 5 * scream, bow: 4 - 9 * scream, lean: .07 * sin(t * .8), face: "sob", sob: max(c.sob, scream),
        pose: acting(t, [[0, "stop"], [M.fall + .35, "knees"], [M.fall + 1.6, "cheer"], [M.fall + 3.5, "cover"], [M.far + 2.6, "knees"]], .4), squash: c.squash + .16 * exp(-max(0, t - M.fall - .4) * 5) * (t > M.fall + .4 ? 1 : 0) };
    }
    if (t < M.leave) { // wet, with a dry krama from the student. The phone rings.
      const stand = up(t, S(12) - .4, .5), bow = up(t, at(12, .02), .5) * (1 - up(t, at(12, .34), .5));
      return { ...b, ...seat, z: SZ + .14 * stand, sit: stand > .5 ? 0 : 1, shawl: 1, neck: 0, wet: .55, tired: 1, blush: 1, tear: t > at(10, .4) && t < E(10) + .6 || t > at(12, .5) ? 1.5 : 0, hands: on(t, M.call + .5, M.quiet + .3) ? { R: "phone" } : {},
        pose: acting(t, [[0, "slump"], [M.call + .5, "phone"], [M.quiet + .3, "table"], [S(11) - .3, "slump"], [S(12) - .1, "sampeah"], [at(12, .42), "heart"], [E(12) + .1, "slump"]], .4),
        face: last(t, [[0, "gloom"], [S(9), "serious"], [at(10, .1), "gloom"], [at(10, .7), "serious"], [S(12), "sadsmile"], [at(12, .5), "tears"]]), bow: 5 * bow, headY: 3 + 7 * bow, lean: .02, turn: on(t, S(11) - .4, E(12)) ? .15 : -.12, lookY: on(t, M.call + .5, M.quiet) ? 1 : 0, look: on(t, M.quiet + .5, S(11)) ? -1 : 0 };
    }
    if (t < M.walk) { // outside: her voice
      const p = track([[M.leave + .6, DOOR[0], DOOR[1]], [M.umb - .1, ...MEET]], t, { stride: .36 }), turn = up(t, S(13) + .35, .55), fall = up(t, S(17) - .5, .5);
      const c = t > S(17) - .6 ? crying(t, .8) : {};
      return { ...b, ...p, shawl: 1, neck: 0, blush: 1, wet: t < S(13) ? .8 : .3, tear: t > at(13, .6) ? 1.5 : 0, ...c, turn: .85 * turn, look: turn, bow: 5 * fall * (1 - up(t, S(18) + .6, .6)), headY: (c.headY || 0) + 4 * (1 - turn),
        hands: t > at(18, .52) ? { R: "umbrella" } : {},
        pose: p.move > .05 ? POSE.slump : acting(t, [[0, "slump"], [S(13) + .4, "stop"], [S(14) - .1, "heart"], [S(16), "chest"], [S(17) - .5, "sampeah"], [S(18) + .5, "heart"], [at(18, .40), "umb"]], .35),
        face: last(t, [[0, "gloom"], [S(13) + .35, "shock"], [S(14) - .15, "hope"], [S(15) + .4, "tears"], [S(17) - .5, "cry"], [S(18) + .5, "tears"], [at(18, .6), "sadsmile"], [E(18) - .4, "soft"]]),
        squash: -.09 * exp(-max(0, t - S(13) - .35) * 6) * (t > S(13) + .35 ? 1 : 0) };
    }
    const p = track([[M.walk - .3, .44, 3.6], [M.length + 1.4, .44, -5.6]], t, { stride: .40 }); // home, together
    return { ...b, ...p, back: 1, shawl: 1, neck: 0, hands: { R: "umbrella" }, pose: POSE.umbGive, tilt: -.05 * up(t, M.walk + 3, 1) };
  }

  // ---------- Lina: outside the window from the first five minutes ----------
  function lina(t) {
    const b = { t, id: 2, talk: talk("lina", t), blink: (t * .27 + .2) % 1 < .03 };
    if (t < M.sit) return null;
    if (on(t, at(8, .05), E(8) + .6)) { const g = up(t, at(8, .05), .9) * (1 - up(t, E(8), .6)); return { ...b, talk: 0, x: GX, z: SZ, sit: 1, alpha: .42 * g, pose: POSE.think, face: "sad", turn: .8, look: 1 }; }
    if (on(t, M.ghost, M.gone + 1.3)) { // the memory of her
      const g = ease((t - M.gone) / 1.1);
      return { ...b, talk: 0, x: GX - .05 * g, z: SZ, y: .30 * g, sit: 1, alpha: .93 * up(t, M.ghost, 1.5) * (1 - g), pose: acting(t, [[0, "think"], [M.ghost + 2.2, "wave"], [M.ghost + 4.2, "holdL"]], .7), face: last(t, [[0, "sad"], [M.ghost + 1.9, "soft"], [M.ghost + 2.8, "happy"]]), turn: .7, look: 1, blush: 1 };
    }
    if (on(t, S(15) + .15, at(15, .52))) return { ...b, x: CX - .78, z: -3.15, hands: { R: "umbrella" }, pose: POSE.umb, face: "tears", tear: 1.5, turn: .5, look: 1, lean: .03 };
    if (t < M.seen) return { ...b, x: t < M.sob ? CX - 1.55 : CX - 1.72, z: t < M.sob ? -5.2 : -4.2, hands: t > M.lapseEnd ? { R: "umbrella" } : {}, pose: t > M.lapseEnd ? POSE.umb : POSE.chest, face: t < M.lapse ? "serious" : "gloom", turn: .4, look: .6 };
    if (t < M.rain) { const p = track([[M.seen + .75, CX - 1.72, -4.2], [M.rain + .8, CX - 4.6, -4.4]], t, { stride: .36 }); return { ...b, ...p, hands: { R: "umbrella" }, pose: POSE.umb, back: t > M.seen + .75 ? 1 : 0, face: "tears", turn: .5 }; }
    if (t < M.songEnd) return t > M.far - .2 ? { ...b, x: 2.55, z: -.6, hands: { R: "umbrella" }, pose: POSE.umb, face: "tears", tear: 1.5, turn: -.5, look: -1 } : null;
    if (t < M.leave) return { ...b, x: CX - 1.55, z: -4.6, hands: { R: "umbrella" }, pose: POSE.umb, face: "tears", turn: .5 };
    if (t < M.walk) {
      const p = track([[M.umb - .7, 9.0, 1.9], [S(13) + .2, 7.02, 2.15], [E(16) - .1, 7.02, 2.15], [S(17) - .2, 6.72, 2.30]], t, { stride: .34 }), give = t > at(18, .42);
      return { ...b, ...p, hands: give ? {} : { R: "umbrella" }, blush: 1, tear: on(t, S(15), E(17) + .8) ? 1.5 : 0, turn: -.75, look: -1,
        pose: give ? acting(t, [[0, "rest"], [at(18, .42), "umbOut"], [at(18, .60), "chest"]], .3) : acting(t, [[0, "umb"], [at(18, .15), "umbGive"]], .4),
        face: last(t, [[0, "sadsmile"], [S(15), "gloom"], [at(15, .55), "tears"], [S(16), "serious"], [at(16, .5), "gloom"], [S(17) + .2, "tears"], [S(18), "sadsmile"], [at(18, .55), "soft"]]) };
    }
    const p = track([[M.walk - .3, -.36, 3.6], [M.length + 1.4, -.36, -5.6]], t, { stride: .38 });
    return { ...b, ...p, back: 1, pose: acting(t, [[0, "rest"], [M.walk + 3.2, "point"]], .8), tilt: .10 * up(t, M.walk + 3.2, 1.2) };
  }

  // ---------- The student who works at the café ----------
  function student(t) {
    const b = { t, id: 8, talk: talk("student", t), blink: (t * .3 + .5) % 1 < .03 };
    if (on(t, M.ask, S(5) - .8)) { const p = track([[M.ask, CX - 2.2, .12], [S(3) - .05, CX - .52, -.02], [at(4, .16), CX - .52, -.02], [at(4, .44), CX - 2.4, .1]], t, { stride: .4 }); return { ...b, ...p, pose: p.move ? POSE.holdL : acting(t, [[0, "wave"], [at(3, .5), "pointUp"], [S(4), "holdL"]]), hands: { L: "book" }, face: t < S(4) + 1.4 ? "grin" : "soft", turn: .5 }; }
    if (on(t, M.lapseEnd - .3, S(8) - .3)) { const p = track([[M.lapseEnd - .2, CX - 2.2, .12], [S(6) - .1, CX - .50, -.02]], t, { stride: .4 }); return { ...b, ...p, pose: p.move ? POSE.rest : acting(t, [[0, "offer"], [at(6, .6), "umbOut"], [E(6) + .2, "chest"]]), face: t < at(7, .4) ? "worry" : "gloom", turn: .5, look: .6 }; }
    if (on(t, S(11) - 1.3, M.leave)) { const p = track([[S(11) - 1.3, CX - 2.2, .12], [S(11) - .1, CX - .50, -.02]], t, { stride: .4 }), y = up(t, at(12, .1), .4) * (1 - up(t, at(12, .4), .4)); return { ...b, ...p, pose: p.move ? POSE.rest : acting(t, [[0, "sampeah"], [E(11) + .3, "rest"], [at(12, .1), "sampeah"], [at(12, .45), "chest"]]), face: "gloom", bow: 4 * y, headY: 6 * y + 4 * (t < E(11) ? 1 : 0), turn: .5 }; }
    return null;
  }

  // ---------- Everybody else: people passing in the street, couples with umbrellas ----------
  function other(i, t) {
    const b = { t, id: 20 + i, blink: (t * .35 + i * .31) % 1 < .03 };
    if (t < M.out) return null;
    if (t < M.sit) return i < 4 ? { ...b, ...track([[M.out - 2, -3 + i * 1.6, 1.2 - i * 1.9], [M.sit + 2, -5 + i * 2.6, -.4 - i * 2.1]], t), pose: POSE.run, face: "happy" } : null;
    if (on(t, M.lapse, M.lapseEnd)) { // the hours fly: people race past the window and sit where nobody waits long
      const u = (t - M.lapse) * (1.0 + (i % 4) * .28) + i * .73, q = i % 2 ? 1 : -1, x = q * (((u * 3.6) % 11) - 5.5);
      return { ...b, x: CX + x, z: -3.7 - (i % 3) * .5, step: u * 16, move: 1, dir: q, pose: POSE.run, face: "happy", turn: q * .7, hands: t > M.lapse + 3.4 && i % 3 === 0 ? { R: "umbrella" } : {} };
    }
    if (on(t, M.open - .2, M.sink + .6) && i < 2) { // the door opens: a happy couple, not her
      const p = track([[M.open - .1, CX + 2.35 + i * .1, -3.7 - i * .5], [M.open + 1.5, CX + 2.0 + i * .62, -1.45 - i * .2], [M.open + 2.6, CX + 2.0 + i * .62, -1.45 - i * .2], [M.sink + .6, CX + 4.0 + i * .5, -.6]], t, { stride: .4 });
      return { ...b, ...p, heart: i ? 0 : 1, pose: i ? POSE.heartR : POSE.heartL, face: "laugh", turn: i ? -.4 : .4 };
    }
    if (on(t, M.sit, M.rain) || on(t, M.songEnd, M.leave)) { // slow evening street
      if (i < 2 || i > 6) return null; const q = i % 2 ? 1 : -1, x = q * (((t * .55 + i * 2.7) % 9) - 4.5);
      return { ...b, x: CX + x, z: -6.0 - i * .22, step: t * 4.5 + i, move: .8, dir: q, pose: POSE.rest, face: "happy", turn: q * .6, hands: t > M.song ? { R: "umbrella" } : {} };
    }
    if (on(t, M.rain, M.songEnd)) { // couples under umbrellas walk past him and do not see him
      if (i > 9) return null; const c = floor(i / 2), side = c % 2 ? 1 : -1, x = side * ((((t - M.rain) * .62 + c * 3.1) % 13) - 6.5);
      return { ...b, x: x + (i % 2 ? .27 : -.27), z: -2.6 - c * 1.5, step: t * 5 + i, move: .8, dir: side, pose: i % 2 ? POSE.umb : POSE.rest, hands: i % 2 ? { R: "umbrella" } : {}, face: "happy", heart: i % 2 ? 0 : 1, turn: i % 2 ? -.3 : .3 };
    }
    return null;
  }

  // ---------- Camera ----------
  const go = (p0, l0, p1, l1, f0 = 42, f1 = f0, e = 0) => (t, u) => {
    const k = e === 1 ? 1 - Math.pow(1 - u, 3) : e === 2 ? u * u * u : mix(u, ease(u), .84);
    cam.position.set(...p0).lerp(V(...p1), k); const l = V(...l0).lerp(V(...l1), k); cam.fov = mix(f0, f1, k); return l;
  };
  // Circle around a point: angle and distance change, so the background sweeps past him
  const orbit = (c, a0, a1, r0, r1, y0, y1, ly, f0 = 42, f1 = f0) => (t, u) => { const k = mix(u, ease(u), .7), a = mix(a0, a1, k), r = mix(r0, r1, k); cam.position.set(c[0] + r * sin(a), mix(y0, y1, k), c[1] + r * cos(a)); cam.fov = mix(f0, f1, k); return V(c[0], ly, c[1]); };
  const day = { warm: .30, sad: 0 }, nightIn = { sad: .42, warm: .10 };
  const SH = [
    [0, go([RX + .9, 2.1, 4.1], [RX, 1.55, -1.2], [RX + .15, 1.62, 2.55], [RX, 1.42, -.6], 48, 42), { blur: .5, focus: 3.3, warm: .1, sad: .15 }],
    [M.shut + .15, go([RX - .1, 1.42, 2.7], [RX, 1.40, -.5], [RX - .5, 1.60, 2.1], [RX, 1.52, -.5], 42, 40, 1), { blur: .8, focus: 2.6, warm: .16, shake: M.shut + .1, k: .03 }],
    [M.out, go([5.0, 6.6, 12.2], [4.8, 4.2, -3], [6.0, 1.50, 9.6], [5.35, 1.95, -1.2], 48, 46), { blur: .15, focus: 9, warm: .12, roll: [-.05, 0] }],
    [M.sit, go([CX + .3, 1.55, 4.9], [CX + .15, 1.40, -.5], [CX + .72, 1.44, 3.1], [SX - .06, 1.30, -.36], 45, 41), { blur: .6, focus: 4.2, ...day }],
    [M.ask, go([CX + .1, 1.62, 5.3], [CX + .1, 1.36, -.3], [CX + .05, 1.58, 4.75], [CX + .08, 1.34, -.3], 45), { blur: .5, focus: 4.9, ...day }],
    [S(4) + .1, go([CX + 1.0, 1.46, 3.2], [SX, 1.30, -.36], [CX + .9, 1.42, 2.6], [SX - .02, 1.28, -.36], 40, 38), { blur: .85, focus: 3.0, ...day }],
    [at(4, .42), go([CX + .2, 1.45, 3.1], [CX + .25, 1.2, -.36], [CX - .75, 1.40, 2.9], [GX + .02, 1.18, -.36], 42, 42), { blur: .7, focus: 3.3, ...day, sad: .2 }],
    [M.lapse, orbit([CX, -.5], -.42, .40, 5.0, 5.2, 1.5, 1.95, 1.62, 50, 46), { blur: .25, focus: 5.2, ...day, roll: [-.05, .05] }],
    [M.lapseEnd, go([CX + .1, 1.60, 5.2], [CX + .1, 1.36, -.3], [CX + .06, 1.55, 4.7], [CX + .1, 1.34, -.3], 45), { blur: .5, focus: 4.9, ...nightIn }],
    [at(6, .55), go([CX + .10, 1.50, 1.6], [CX + .30, 1.02, -.2], [CX + .20, 1.34, .95], [CX + .36, .98, -.2], 40, 36), { blur: .8, focus: 1.3, ...nightIn }],
    [S(7) - .25, go([CX + .8, 1.45, 3.1], [SX, 1.30, -.36], [CX + .85, 1.38, 2.25], [SX, 1.28, -.36], 40, 37), { blur: .9, focus: 2.8, ...nightIn, sad: .5 }],
    [S(8) - .3, go([CX + .1, 1.55, 4.9], [CX + .0, 1.36, -.4], [CX - .06, 1.48, 4.1], [CX - .02, 1.30, -.4], 45, 43), { blur: .65, focus: 4.6, sad: .62, warm: .1 }],
    // ---- the song ----
    [M.song - .35, orbit([CX, -.3], .52, -.40, 5.8, 4.6, 2.5, 1.5, 1.42, 48, 44), { blur: .5, focus: 5, sad: .66, dark: .08, roll: [.04, -.02] }],
    [M.open, go([CX + .35, 1.42, 2.6], [CX + 1.45, 1.38, -1.0], [CX + .15, 1.46, 3.0], [CX + 1.75, 1.40, -1.4], 46, 46, 1), { blur: .35, focus: 3.6, sad: .35, warm: .2 }],
    [M.sink - 1.0, go([CX + .8, 1.55, 3.5], [SX, 1.38, -.3], [CX + .9, 1.30, 1.95], [SX, 1.24, -.36], 42, 38), { blur: 1, focus: 2.6, sad: .74, dark: .12 }],
    [M.ghost, orbit([CX, -.36], .34, -.20, 5.4, 4.9, 1.5, 1.36, 1.26, 44, 43), { blur: .7, focus: 4.5, sad: .15, warm: .55, gold: .20, petal: .85 }],
    [M.gone + .25, go([CX + .05, 1.48, 4.2], [CX - .02, 1.26, -.36], [CX + .2, 1.60, 5.0], [CX + .1, 1.3, -.36], 43, 45, 1), { blur: .6, focus: 4.6, sad: .85, dark: .2, petal: .12 }],
    [M.sob, go([CX + .95, 1.62, 4.2], [SX - .05, 1.30, -.36], [CX + .82, 1.26, 1.65], [SX - .08, 1.22, -.36], 44, 40), { blur: 1, focus: 2.4, sad: .88, dark: .16, shake: M.sob, k: .07, roll: [.05, -.06] }],
    [M.seen, go([CX + 1.35, 1.52, 2.6], [CX + .1, 1.42, -2.0], [CX + 1.15, 1.50, 1.9], [CX - .3, 1.44, -2.6], 46, 42, 1), { blur: .12, focus: 4.0, sad: .5, shake: M.seen + .6, k: .06 }],
    [M.run - .1, go([CX + .2, 1.5, 3.0], [CX + 1.5, 1.35, -1.2], [CX + 1.4, 1.42, 1.3], [CX + 2.35, 1.3, -2.8], 47, 50), { blur: .1, focus: 4, sad: .5, hand: 1 }],
    [M.rain, (t, u) => { const p = songha(t); cam.position.set(p.x - .9 + 1.0 * u, 1.05 + .15 * u, p.z + 4.7 - .3 * u); cam.fov = 48; return V(p.x - .15, 1.42, p.z); }, { blur: .28, focus: 4.7, sad: .60, hand: 1.3, roll: [.07, -.05] }],
    [M.lost, orbit([FX, FZ], -.95, .95, 3.9, 3.4, 1.05, .95, 1.42, 48, 46), { blur: .45, focus: 3.6, sad: .74, dark: .05, hand: 1, roll: [-.09, .09] }],
    [M.fall - .15, go([FX + .1, .95, FZ + 3.5], [FX, 1.35, FZ], [FX + .02, .34, FZ + 3.9], [FX, 1.65, FZ - 1], 44, 50, 1), { blur: .22, focus: 3.9, sad: .78, dark: .04, shake: M.fall + .42, k: .10 }],
    [M.fall + 2.7, go([FX + .5, .80, FZ + 3.0], [FX, .74, FZ], [FX + .15, .72, FZ + 2.3], [FX, .72, FZ], 42, 38), { blur: .9, focus: 2.6, sad: .86, dark: .10, roll: [-.05, .04] }],
    [M.far, go([FX + .2, 1.1, FZ + 4.0], [FX + .2, .95, FZ - .5], [FX + 1.0, 3.7, FZ + 11.6], [FX + .8, 4.1, -8], 44, 54), { blur: .12, focus: 9, sad: .82, dark: .06 }],
    // ---- after the song ----
    [M.songEnd, go([CX + .75, 1.50, 3.9], [SX - .05, 1.28, -.36], [CX + .80, 1.44, 3.2], [SX - .05, 1.28, -.36], 42, 40), { blur: .8, focus: 3.7, sad: .60 }],
    [S(10) - .3, go([CX + .90, 1.40, 2.9], [SX, 1.28, -.36], [CX + .86, 1.36, 2.2], [SX, 1.27, -.36], 40, 37), { blur: 1, focus: 2.7, sad: .55, dark: .04 }],
    [M.quiet + .6, go([CX + .1, 1.60, 5.3], [CX + .08, 1.36, -.3], [CX + .05, 1.52, 4.5], [CX + .08, 1.32, -.3], 45, 44), { blur: .55, focus: 4.7, sad: .52, dark: .05 }],
    [M.leave, go([5.4, 2.7, 9.2], [6.1, 2.1, -.6], [5.35, 1.55, 6.9], [5.5, 1.35, 2.3], 47, 43), { blur: .35, focus: 6, sad: .62 }],
    [S(13) - .15, go([5.35, 1.45, 5.7], [5.45, 1.32, 2.35], [6.2, 1.52, 8.2], [6.30, 1.40, 2.2], 42, 45, 1), { blur: .45, focus: 5.6, sad: .28, warm: .08 }],
    [S(14) - .25, go([5.85, 1.45, 5.3], [5.66, 1.34, 2.35], [5.78, 1.42, 4.7], [5.66, 1.33, 2.35], 40, 37), { blur: .95, focus: 2.6, sad: .22, warm: .08 }],
    [S(15) - .1, go([6.75, 1.50, 5.6], [7.02, 1.42, 2.15], [6.77, 1.49, 5.5], [7.02, 1.42, 2.15], 41), { blur: .95, focus: 3.2, sad: .2, warm: .1 }],
    [S(15) + .15, go([CX - 1.75, 1.95, 1.5], [CX - .95, 1.62, -2.9], [CX - 1.25, 1.92, .1], [CX - .80, 1.52, -3.0], 46, 43), { blur: .15, focus: 4.4, sad: .35, warm: .35 }],
    [at(15, .52), go([6.78, 1.48, 5.3], [7.02, 1.40, 2.15], [6.88, 1.44, 4.8], [7.02, 1.38, 2.15], 40, 38), { blur: .95, focus: 2.9, sad: .2, warm: .1 }],
    [S(16) - .3, go([6.25, 1.55, 8.0], [6.32, 1.42, 2.2], [6.15, 1.52, 7.4], [6.24, 1.40, 2.3], 45, 44), { blur: .5, focus: 5.4, sad: .25, warm: .1 }],
    [S(17) - .6, go([5.7, 1.42, 5.4], [5.80, 1.28, 2.35], [5.72, 1.36, 4.9], [5.74, 1.24, 2.35], 42, 40), { blur: .9, focus: 2.9, sad: .3, warm: .08 }],
    [S(18) - .5, go([6.05, 1.58, 7.9], [6.20, 1.50, 2.3], [6.1, 1.54, 7.0], [6.18, 1.48, 2.3], 45, 44), { blur: .55, focus: 5.0, warm: .16, gold: .12, petal: .25 }],
    [M.walk, go([.05, 1.35, 7.6], [.04, 1.75, 0], [.0, 4.6, 12.6], [0, 4.1, -9], 46, 50), { blur: .08, focus: 9, warm: .35, gold: .26, petal: .8 }],
  ];

  const keyI = w.key.intensity, bkI = w.back.intensity, hemI = w.hemi.intensity, hemiC = w.hemi.color.clone(), DAWN = new THREE.Color("#ffd6b8"), DAYC = new THREE.Color("#fff2dc");
  const flashes = [[M.sob - .25, 1], [M.fall - .5, 1.25], [M.fall + 2.65, .7], [M.far + .45, .8]];
  const ALL = [[A.songha, songha], [A.lina, lina], [A.student, student], ...crowd.map((a, i) => [a, t => other(i, t)])];

  return t => {
    let i = 0; while (i + 1 < SH.length && t >= SH[i + 1][0]) i++;
    const [a, move, o] = SH[i], b = SH[i + 1]?.[0] ?? M.length, u = clamp((t - a) / max(.001, b - a));
    const look = move(t, u), h = .010 + .022 * (o.hand || 0);
    cam.position.x += h * sin(t * (o.hand ? 5.3 : .9)); cam.position.y += h * .8 * sin(t * (o.hand ? 7.1 : 1.15) + 1);
    if (o.shake && t > o.shake) { const q = o.k * exp(-(t - o.shake) * 3.6); cam.position.x += q * sin(t * 61); cam.position.y += q * sin(t * 53); }
    const roll = o.roll ? mix(...o.roll, ease(u)) : 0; cam.up.set(sin(roll), cos(roll), 0); cam.updateProjectionMatrix(); cam.lookAt(look); cam.updateMatrixWorld();

    const inside = cam.position.x > 30 || cam.position.x < -30, cafe = cam.position.x > 30, morning = t < M.sit;
    const eve = curve(t, [[M.lapse + .5, 0], [M.lapse + 2.6, 1]]), night = curve(t, [[M.lapse + 3.0, 0], [M.lapse + 5.0, 1]]);
    let rain = curve(t, [[M.lapseEnd + 1, 0], [M.song + 2, .5], [M.sob, 1], [M.songEnd, 1], [M.leave, .6], [S(15), .42], [E(18), .16], [M.walk + 3, 0]]);
    if (on(t, S(15) + .1, at(15, .52))) rain = .6;
    const flash = flashes.reduce((s, [q, k]) => { const d = t - q; return s + (d < 0 ? 0 : k * (exp(-d * 9) + .7 * (d > .16 ? exp(-(d - .16) * 5) : 0))); }, 0);
    const light = cafe ? 1 - night : 0;

    w.dome.material.map = morning && !inside ? dawn : nightSky;
    w.key.intensity = inside ? 0 : keyI * (morning ? .42 : 1); w.back.intensity = inside ? 0 : bkI;
    w.hemi.color.copy(hemiC).lerp(cafe ? DAYC : DAWN, cafe ? light : morning && !inside ? .9 : 0);
    w.hemi.intensity = (inside ? hemI * (.72 + 1.15 * light) : hemI * (morning ? 1.15 : 1)) * (t > M.close && t < M.leave ? .82 : 1) + flash * (inside ? .9 : 2.6);
    const kneel = on(t, M.fall - .2, M.songEnd); spot.intensity = kneel ? 9 : t > S(13) - .2 && t < M.walk ? 7 : 0; spot.color.set(kneel ? "#a8c0ff" : "#ffc890"); spot.position.set(kneel ? FX + .8 : 6.3, 2.4, kneel ? FZ + 2 : 4.4);

    const flashWindow = on(t, S(15) + .1, at(15, .52));
    set.update(t, { hours: curve(t, [[M.lapse, 8], [M.lapseEnd - .3, 19.5], [M.songEnd, 20], [M.close, 21]]), melt: curve(t, [[M.lapse + .5, 0], [M.lapseEnd + .5, 1]]), eve: flashWindow ? 1 : eve, night: flashWindow ? 0 : night,
      open: curve(t, [[M.open, 0], [M.open + .4, 1], [M.open + 2.2, 1], [M.open + 3.2, 0], [M.run + .5, 0], [M.run + .85, 1.1], [M.songEnd, 1], [M.songEnd + .01, 0]]), screens: 1 - up(t, M.shut, .12), lampK: t > M.close + .35 && t < M.leave ? .74 : morning && !inside ? .22 : 1, palaceGlow: inside ? 0 : morning ? .25 : 1 + flash * .4 });
    set.chair.rotation.z = t > M.seen + .6 && t < M.songEnd ? -PI / 2 * back((t - M.seen - .6) / .4) : 0; set.chair.position.y = t > M.seen + .6 && t < M.songEnd ? .24 * up(t, M.seen + .6, .3) : 0;

    weather(t, { rain: morning ? 0 : rain, inside: cafe, wind: curve(t, [[M.rain, 3.4], [M.fall, 2.2], [M.leave, 1.2]]), at: [look.x, look.z], petal: o.petal || 0, petalAt: cafe ? [CX, 1.7, .4] : [look.x, 1.9, look.z + 2.2] });
    for (const [act, f] of ALL) { const s = f(t); if (!s) { act.hide(); continue; } s.tint = (cafe ? mix(.90, 1.02, light) : morning ? 1 : .94) + min(.1, flash * .08); act.show(s); }
    w.render(t, { mirror: "floor", blur: o.blur, focus: o.focus, line: 1, gold: o.gold || 0, sad: o.sad || 0, warm: o.warm || 0, dark: (o.dark || 0) + (t < .5 ? 1 - ease(t / .5) : 0) });
    over(t);
  };
});
