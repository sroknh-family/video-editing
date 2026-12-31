// 'Alone in Front of the Palace' — Phnom Penh Royal Palace New Year's Eve 2027 (Sroknh & Sroknh Edu).
// Unified deterministic timeline across 3 full 3D locations (Royal Palace Riverfront, Dec 12 Dev Room,
// Dec 14 Date Café), 8 speaking/featured characters + 16 riverside visitors, fireworks & dynamic shaders.
import * as THREE from "three";
import { makeWorld, play, V, rng } from "./engine.js";
import { makeSet, C } from "./set.js";
import { makeActor, track, POSE, blend, clamp, ease, mix, back } from "./people.js";
import { makeOverlay } from "./overlay.js";

const { sin, cos, PI, abs, min, max, floor } = Math;
const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], at = (n, p) => mix(S(n), E(n), p);
const on = (t, a, b) => t >= a && t < b, up = (t, a, d = .4) => ease((t - a) / d);
const talk = (who, t) => mouth[who]?.[floor(t * 30)] || 0;
const last = (t, keys) => { let v = keys[0][1]; for (const [a, x] of keys) if (t >= a) v = x; return v; };
const acting = (t, keys, d = .26) => {
  let i = 0; for (let k = 0; k < keys.length; k++) if (t >= keys[k][0]) i = k;
  const b = POSE[keys[i][1]];
  return i ? blend(POSE[keys[i - 1][1]], b, back((t - keys[i][0]) / d)) : b;
};
const hit = (t, a, d = .3) => t < a ? 0 : Math.exp(-(t - a) / d * 3) * sin((t - a) * 24);

play(M.length, async () => {
  await Promise.all([
    document.fonts.load("60px KKoulen", "ផ្សារ"),
    document.fonts.load("700 60px KBat", "ផ្សារ"),
    document.fonts.load("700 60px Latin", "a"),
  ]);

  const w = makeWorld(document.getElementById("scene")), set = makeSet(w), cam = w.camera;
  const [TX, TZ] = C.table, RX = C.roomX, CX = C.cafeX;

  // Featured cast + 16 animated riverside visitors/couples
  const mk = (look, res, tall) => makeActor(w, look, { res, tall });
  const A = {
    songha: mk("songha", 7.2, 1.72),
    lina: mk("lina", 7.2, 1.60),
    hour: mk("hour", 6.8, 1.80),
    uncle: mk("uncle", 6.4, 1.64),
    dara: mk("dara", 6.2, 1.68),
    nita: mk("nita", 6.2, 1.58),
    teacher: mk("teacher", 6.4, 1.64),
    student: mk("student", 6.4, 1.60),
  };
  const crowd = [];
  for (let i = 0; i < 16; i++) crowd.push(mk("c" + i, 3.6));

  // ---------- Spectacular Multi-Ring 3D Fireworks over the Royal Palace & Chaktomuk River! ----------
  const R = rng(31), fw = { o: [], v: [], b: [], c: [] };
  const FW_BEATS = [0, .55, 1.15, 1.85, 2.50, 3.25, 4.10, 5.20, 6.40, 7.80, 9.20, 10.6, 12.2, 13.8, 15.4, 17.0, 18.8, 20.4, 22.0, 23.6, 25.2, 26.8, 28.4, 30.0, 31.6, 33.2, 34.8, 36.4, 38.0, 39.6];
  const bursts = [
    // Subtle early distant New Year warm-up pops in opening shot!
    [1.6, -7.5, 14.5, -26], [4.2, 7.2, 15.5, -26], [6.2, -5.8, 13.8, -24], [8.5, 6.5, 15.0, -25],
    // Grand Midnight Fireworks Finale exploding right in the hero sky behind the golden Royal Palace spire!
    ...FW_BEATS.map((d, i) => [
      M.fire + d,
      [-7.2, 7.0, 0, -9.8, 9.5, -4.2, 4.6][i % 7],
      11.5 + (i * 2.1) % 7.2,
      -19 - (i % 3) * 4.5,
    ]),
  ];
  const PALETTE = ["#ffd66b", "#ff6b9e", "#74d4ff", "#ffaa42", "#c494ff", "#7ef2a6", "#fff2b8"];
  bursts.forEach(([bt, ox, oy, oz], i) => {
    const c1 = new THREE.Color(PALETTE[i % PALETTE.length]);
    const c2 = new THREE.Color(PALETTE[(i + 2) % PALETTE.length]);
    const core = new THREE.Color("#fff7dc");
    for (let k = 0; k < 260; k++) {
      const u = R(-1, 1), a = R(0, 2 * PI), e = Math.sqrt(1 - u * u);
      const ring = k % 4 === 0 ? .52 : k % 4 === 1 ? .82 : 1.08;
      const s = R(5.4, 7.8) * ring;
      fw.o.push(ox, oy, oz); fw.v.push(e * cos(a) * s, u * s, e * sin(a) * s); fw.b.push(bt);
      const q = k % 4 === 0 ? core : k % 2 ? c1 : c2;
      fw.c.push(q.r, q.g, q.b);
    }
  });
  const fwGeo = new THREE.BufferGeometry();
  fwGeo.setAttribute("position", new THREE.Float32BufferAttribute(fw.o, 3));
  fwGeo.setAttribute("v", new THREE.Float32BufferAttribute(fw.v, 3));
  fwGeo.setAttribute("b", new THREE.Float32BufferAttribute(fw.b, 1));
  fwGeo.setAttribute("col", new THREE.Float32BufferAttribute(fw.c, 3));
  const fire = new THREE.Points(fwGeo, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: 2,
    uniforms: { t: { value: 0 } },
    vertexShader: "attribute vec3 v,col;attribute float b;uniform float t;varying vec4 c;void main(){float u=t-b;float k=(1.-exp(-u*2.1))/2.1*2.2;vec3 p=position+v*k+vec3(0.,-.52*u*u,0.);c=vec4(col*3.0,u<0.||u>3.4?0.:pow(1.-u/3.4,1.15));vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=(u<0.||u>3.4)?0.:(.66-.13*u)*projectionMatrix[1][1]*960./-q.z;}",
    fragmentShader: "varying vec4 c;void main(){float r=length(gl_PointCoord-.5);if(r>.5)discard;gl_FragColor=vec4(c.rgb,c.a*smoothstep(.5,.18,r));}",
  }));
  fire.frustumCulled = false; fire.layers.set(1); w.scene.add(fire);

  // ---------- Key Spots ----------
  const SX = TX - .82, SZ = TZ - .06; // Songha's seated spot at riverside table

  // ---------- The song scene «បួងសួង»: only crying, no talking ----------
  const RIVX = -.35, RIVZ = 7.2, FALLX = .55; // where he prays, and where he falls
  // Uneven sobs: a few quick shakes, then a breath
  const sob = t => { const b = clamp(1.25 * sin(t * 1.55) + .45); return b * Math.pow(max(0, sin(t * 11.5)), 2); };
  function songScene(t, b) {
    const s = sob(t), shake = k => ({ sob: s, headY: 6 * k + 3.2 * s * k, headX: .9 * s * k * sin(t * 37), squash: .030 * s * k });
    const seat = { x: SX, z: SZ, y: .12, sit: 1 };
    // He listens and looks at the phone
    if (t < M.cry) {
      const w = t - M.sadTurn;
      return { ...b, ...seat, tired: 1, hands: { R: "phone" }, notes: up(t, M.sadTurn + .5) * (1 - up(t, M.photos)), tilt: .06 * sin(w * 1.3), lookY: up(t, M.sadTurn + 1.6) * .9, look: up(t, M.sadTurn + 1.6) * .4,
        pose: POSE.listen, face: "gloom", tear: w > 2.6 ? 1.5 : 0, headY: 4 * up(t, M.sadTurn + 1, 1), bow: 2 * up(t, M.sadTurn + 1, 1), turn: .15 };
    }
    // He tries to wipe the tears away, but they keep coming, and he gives up
    if (t < M.pray) {
      const k = up(t, M.cry, 1.2);
      return { ...b, ...seat, tired: 1, blush: 1, ...shake(k), tear: 3, bow: 3 * k, lean: .05 * sin(t * .9), turn: .08,
        pose: acting(t, [[0, "knees"], [M.cry + .7, "wipe1"], [M.cry + 2.1, "wipe2"], [M.cry + 3.5, "cover"], [M.cry + 5.0, "heart"]], .5),
        face: last(t, [[0, "gloom"], [M.cry + .7, "cry"], [M.cry + 2.1, "sob"]]) };
    }
    // He prays by the river
    if (t < M.memory) {
      const k = up(t, M.pray, 1.0);
      return { ...b, x: RIVX, z: RIVZ, blush: 1, ...shake(.45), tear: 3, bow: 3.5 * k, headY: 5 * k + 1.5 * s, pose: POSE.pray, face: "cry", turn: 0 };
    }
    // He sees her next to him, reaches out, and she disappears
    if (t < M.gone) {
      const see = up(t, M.memory + 1.3, .6), r = up(t, M.gone - 2.3, 1.7);
      return { ...b, x: RIVX + .16 * r, z: RIVZ, tear: 1.5, turn: .75 * see, look: see, lean: .10 * r,
        pose: t < M.gone - 2.3 ? acting(t, [[0, "pray"], [M.memory + 1.4, "heart"]], .8) : blend(POSE.heart, POSE.reach, r),
        face: last(t, [[0, "cry"], [M.memory + 1.2, "gloom"], [M.memory + 2.6, "soft"]]) };
    }
    if (t < M.walk) {
      const d = up(t, M.gone + .5, 1.5);
      return { ...b, x: RIVX + .16, z: RIVZ, blush: 1, tear: t > M.gone + .5 ? 3 : 1.5, ...shake(d), bow: 3 * d, turn: .75 * (1 - d), look: 1 - d, lean: .10 * (1 - d),
        pose: blend(POSE.reach, POSE.slump, d), face: last(t, [[0, "gloom"], [M.gone + 1.3, "cry"], [M.gone + 2.4, "sob"]]) };
    }
    // He walks slowly past the happy couples
    if (t < M.fall) {
      const p = track([[M.walk - 1, -3.0, RIVZ], [M.fall + .4, FALLX, RIVZ]], t, { stride: .34 });
      return { ...b, ...p, move: p.move * .55, dir: .5, blush: 1, tear: 3, sob: s, headY: 6 + 2 * s, bow: 4, lean: .08, tilt: .05, turn: .35, pose: t > M.walk + 2.2 ? blend(POSE.slump, POSE.wipe1, up(t, M.walk + 2.2, .5)) : POSE.slump, face: "cry" };
    }
    // His legs give up and he sobs on the ground
    const f = up(t, M.fall + .35, .75);
    return { ...b, x: FALLX, z: RIVZ, blush: 1, tear: 3, crouch: f, ...shake(1), headY: 4 + 6 * f + 4 * s, bow: 4, lean: .05 * sin(t * .8), turn: .1,
      pose: acting(t, [[0, "slump"], [M.fall + .5, "knees"], [M.fall + 2.4, "cover"], [M.fall + 4.2, "knees"], [M.far + 1.2, "cover"]], .7), face: "sob" };
  }

  // ---------- Ah Songha ----------
  function songha(t) {
    const b = { t, id: 1, talk: talk("songha", t), blink: (t * .29) % 1 < .03 };

    // Flashback 1 (12 Dec): Frantically coding Sroknh & Sroknh Edu at dual monitors!
    if (on(t, M.dec12, M.dec14)) {
      const type = sin(t * 22) * 2.4;
      const pose = structuredClone(POSE.type);
      pose.L[1] += type; pose.R[1] -= type;
      return {
        ...b, x: RX, z: -.48, y: .22, sit: 1, tired: 1, sweat: 1,
        pose: on(t, S(5), E(6)) ? blend(pose, POSE.phone, .4) : pose,
        face: last(t, [[0, "focus"], [S(4), "grin"], [S(5), "calm"], [S(6), "focus"]]),
        turn: on(t, S(5), E(6)) ? .35 : -.10,
      };
    }

    // Flashback 2 (14 Dec): Sprints late into the Phnom Penh café still holding open laptop!
    if (on(t, M.dec14, M.palace)) {
      if (t < M.dec14 + .80) return null; // Not even there yet while clock spins 6:00 -> 8:30!
      const p = track([[M.dec14 + .80, CX + 3.2, -.35], [S(7) - .15, CX + .95, -.35]], t, { stride: .46 });
      const leftAlone = t >= E(9) - .2;
      return {
        ...b, ...p, tired: 1, sweat: !leftAlone ? 1 : 0, tear: leftAlone ? 1.5 : 0,
        hands: { L: "laptopOpen" },
        pose: p.move ? POSE.run : acting(t, [[0, "holdL"], [S(7), "offer"], [S(8), "stop"], [S(9), "beg"], [M.seen, "slump"]]),
        face: p.move ? "worry" : last(t, [[0, "worry"], [S(8), "shock"], [S(9), "gloom"], [M.seen, "cry"]]),
        turn: -.55,
      };
    }

    // Cold open + Act 3 (31 Dec solo drinking at Royal Palace riverside!)
    if (t < M.coupleIn) {
      const deadpan = on(t, S(14) - .2, M.coupleIn);
      const toast = on(t, .1, E(1) + .3);
      return {
        ...b, x: SX, z: SZ, y: .12, sit: 1,
        hands: { R: "drinkCan" },
        pose: toast ? POSE.toast : acting(t, [
          [0, "sip"], [M.title, "slump"], [M.palace, "sip"],
          [S(11), "hold"], [S(12), "toast"], [M.stoolGrab, "rest"], [S(14) - .1, "slump"],
        ]),
        face: last(t, [
          [0, "dead"], [M.title, "gloom"], [M.palace, "gloom"],
          [S(11), "calm"], [S(12), "smug"], [M.stoolGrab + .3, "blank"], [S(14) - .1, "dead"],
        ]),
        sweat: deadpan ? 1 : 0,
        turn: on(t, M.uncleIn, M.coupleIn) ? .45 : .20,
      };
    }

    // Escalation 2: Holding Dara & Nita's phone taking their couple photo with hollow eyes!
    if (on(t, M.coupleIn, M.hourIn)) {
      return {
        ...b, x: TX - .45, z: TZ + .75,
        hands: { R: "phoneCam" },
        pose: on(t, S(16) - .3, M.hourIn) ? POSE.photo : POSE.hold,
        face: on(t, S(16) - .3, M.hourIn) ? "dead" : "blank",
        sweat: 1, turn: .18,
      };
    }

    // Escalation 3 (Pu Hour) + Act 4 (Sad turn -> Teacher & Student gratitude!)
    if (on(t, M.sadTurn, S(20) - .3)) return songScene(t, b);
    if (t < M.countdown) {
      const sadNow = on(t, M.sadTurn, M.thanks);
      const touched = t >= S(23) - .2;
      return {
        ...b, x: SX, z: SZ, y: .12, sit: 1,
        hands: touched ? {} : { R: "drinkCan" }, tired: sadNow ? 1 : 0, blush: sadNow ? 1 : 0,
        pose: acting(t, [
          [0, "rest"], [S(17), "head"], [S(18), "point"], [S(19), "slump"],
          [M.sadTurn, "slump"], [M.thanks, "hold"], [S(23) - .2, "wipe1"],
        ]),
        face: last(t, [
          [0, "bored"], [S(17), "shock"], [S(18), "angry"], [S(19), "bored"],
          [M.sadTurn, "gloom"], [S(21), "calm"], [S(22), "soft"], [S(23) - .2, "happy"],
        ]),
        tear: sadNow ? 1.5 : touched ? 1 : 0,
        headY: sadNow ? 5 * up(t, M.sadTurn, .5) : 0,
        turn: sadNow ? .15 : .48,
      };
    }

    // Act 5: Midnight Countdown & Fireworks at Riverside Parapet -> 00:00 Lina Surprise Twist!
    const p = track([
      [M.countdown, SX, SZ],
      [M.countdown + .85, -.35, 7.20],
      [M.linaReveal + .15, -.35, 7.20],
      [S(27) - .25, .30, 6.45],
    ], t, { stride: .46 });
    const pingShock = on(t, M.ping, M.linaReveal);
    const snapped = t >= M.snap;
    return {
      ...b, ...p,
      hands: pingShock ? { L: "drinkCan", R: "phone" } : t < M.linaReveal ? { R: "drinkCan" } : {},
      pose: p.move ? POSE.run : acting(t, [
        [0, "toast"], [M.fire, "toast"], [M.ping, "phone"], [M.linaReveal, "stop"],
        [S(26), "beg"], [S(27) - .1, "vow"], [M.snap, "head"], [M.end, "cheer"],
      ]),
      face: last(t, [
        [0, "soft"], [M.fire, "happy"], [M.ping, "shock"], [M.linaReveal, "shock"],
        [S(25) + .8, "soft"], [S(27) - .1, "grin"], [M.snap, "worry"], [M.end, "laugh"],
      ]),
      tear: on(t, M.linaReveal, M.snap) ? 1 : 0,
      sweat: on(t, M.snap, M.end) ? 1 : 0,
      blush: t >= M.linaReveal && t < M.snap ? 1 : 0,
      turn: t >= M.linaReveal ? .45 : .10,
      squash: .06 * (hit(t, M.ping) + hit(t, M.snap)),
      jump: on(t, M.end, M.length) ? .06 * abs(sin(t * 7)) : 0,
    };
  }

  // ---------- Lina (Songha's Girlfriend!) ----------
  function lina(t) {
    const b = { t, id: 2, talk: talk("lina", t), blink: (t * .27 + .2) % 1 < .03 };
    // Flashback 2 (14 Dec Café): Waits 2.5 hours -> hurt & tears -> stands & walks away!
    if (on(t, M.dec14, M.seen + .4)) {
      const waitEnd = M.dec14 + 1.05;
      const walkOut = t >= E(9) - .55;
      const p = walkOut
        ? track([[E(9) - .55, CX - .95, -.35], [M.seen + .35, CX - 4.2, -.35]], t, { stride: .40 })
        : { x: CX - .95, z: -.35, step: 0, move: 0, dir: 0 };
      const standing = t >= S(9) - .15;
      return {
        ...b, ...p, sit: standing ? 0 : 1,
        pose: walkOut ? POSE.run : acting(t, [
          [0, "think"], [waitEnd, "slump"], [S(7), "rest"],
          [S(8), "shrug"], [S(9) - .15, "point"],
        ]),
        face: last(t, [
          [0, "bored"], [waitEnd, "sad"], [S(7), "sad"],
          [S(8), "hurt"], [S(9) - .15, "angry"],
        ]),
        tear: t >= S(8) - .1 ? 1 : 0,
        turn: walkOut ? -.75 : .55,
      };
    }
    // Song scene: only a memory of her, see-through, standing next to him until he reaches out
    if (on(t, M.memory + .3, M.gone + 1.1)) {
      const g = ease((t - M.gone) / 1.05);
      return { ...b, x: RIVX + 1.02 + .10 * g, z: RIVZ - .02, y: .22 * g, talk: 0, alpha: .90 * up(t, M.memory + .3, 1.5) * (1 - g), pose: acting(t, [[0, "rest"], [M.memory + 2.6, "holdL"]], .7), hands: {}, face: "happy", blush: 1, turn: -.65 };
    }
    // Act 5: Surprise Midnight Appearance under Golden Riverside Lamp Post holding TWO warm milk teas!
    if (t >= M.linaReveal - .4) {
      const p = track([[M.linaReveal - .4, 1.55, 6.20], [S(26) - .15, 1.25, 6.42]], t, { stride: .36 });
      const snap = on(t, M.snap, M.end);
      return {
        ...b, ...p,
        hands: snap ? {} : { L: "twoTeas" },
        pose: acting(t, [
          [0, "holdL"], [S(25), "pout"], [S(26) - .1, "pointL"],
          [S(27), "holdL"], [M.snap, "hips"], [M.end, "wave"],
        ]),
        face: last(t, [
          [0, "pout"], [S(25) + 1.0, "soft"], [S(26), "pout"],
          [S(27), "happy"], [M.snap, "rage"], [M.end, "happy"],
        ]),
        steam: snap ? 1 : 0,
        red: snap ? .35 : 0,
        blush: !snap ? 1 : 0,
        turn: -.52,
        squash: .07 * hit(t, M.snap),
      };
    }
    return null;
  }

  // ---------- Uncle Riverside Vendor ----------
  function uncle(t) {
    const b = { t, id: 4, talk: talk("uncle", t), blink: (t * .25) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    if (on(t, M.uncleIn, M.coupleIn)) {
      const carryingStool = t >= M.stoolGrab + .15;
      const p = track([
        [M.uncleIn, 4.4, 2.2],
        [S(11) - .15, .28, 2.22],
        [M.stoolGrab + .75, .28, 2.22],
        [S(14) + .8, 3.6, 2.0],
      ], t, { stride: .40 });
      return {
        ...b, ...p,
        hands: carryingStool ? { R: "stoolRed" } : { L: "tray", R: "tissues" },
        pose: p.move ? POSE.hold : acting(t, [[0, "hold"], [S(11), "offerL"], [S(13), "offer"], [M.stoolGrab + .15, "hold"]]),
        face: last(t, [[0, "grin"], [S(11), "happy"], [S(13), "laugh"]]),
        turn: p.move && carryingStool ? .6 : -.55,
      };
    }
    // Finale cheer beside Pu Hour!
    if (t >= M.hourCry - .2) {
      return { ...b, x: 3.45, z: 5.55, hands: { R: "tray" }, pose: POSE.cheer, face: "laugh", turn: -.45, jump: .05 * abs(sin(t * 7)) };
    }
    // Tending his glowing drink & skewer cart in background
    return { ...b, x: C.cart[0] - .8, z: C.cart[1] + .9, hands: { R: "skewer" }, pose: POSE.wave, face: "happy", turn: -.45 };
  }

  // ---------- Dara & Nita (Cheerful Oblivious Couple Asking Songha for a Photo!) ----------
  function dara(t) {
    const b = { t, id: 5, talk: talk("dara", t), blink: (t * .31) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    if (on(t, M.coupleIn, M.hourIn)) {
      const p = track([[M.coupleIn, -2.5, -.5], [S(15) - .15, .58, -.75]], t, { stride: .44 });
      const posing = t >= E(15) - .1;
      return {
        ...b, ...p, heart: posing ? 1 : 0,
        hands: posing ? { L: "sparkler" } : { R: "phoneCam" },
        pose: p.move ? POSE.run : posing ? POSE.heartL : POSE.offer,
        face: "laugh", turn: posing ? .15 : -.45,
      };
    }
    // Cute couple watching fireworks near the left promenade bench!
    return { ...b, x: -4.2, z: 5.6, hands: { L: "sparkler" }, pose: t >= M.fire ? POSE.cheer : POSE.holdL, face: "happy", heart: t >= M.fire ? 1 : 0 };
  }

  function nita(t) {
    const b = { t, id: 6, blink: (t * .29 + .3) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    if (on(t, M.coupleIn, M.hourIn)) {
      const p = track([[M.coupleIn, -1.6, -.5], [S(15) - .15, 1.48, -.75]], t, { stride: .44 });
      const posing = t >= E(15) - .1;
      return {
        ...b, ...p, heart: posing ? 1 : 0,
        hands: { R: "sparkler" },
        pose: p.move ? POSE.run : posing ? POSE.heartR : POSE.wave,
        face: "happy", turn: -.20,
      };
    }
    return { ...b, x: -3.4, z: 5.6, hands: { R: "sparkler" }, pose: t >= M.fire ? POSE.cheer : POSE.wave, face: "happy", turn: -.2 };
  }

  // ---------- Chhenghour / "Pu Hour" (Chaotic Best Friend!) ----------
  function hour(t) {
    const b = { t, id: 3, talk: talk("hour", t), blink: (t * .33) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    // Escalation 3: Bursts in with grilled corn keeping Songha company!
    if (on(t, M.hourIn, M.sadTurn + .1)) {
      const p = track([[M.hourIn, 4.4, 2.3], [S(17) - .12, .22, 2.15]], t, { stride: .48 });
      return {
        ...b, ...p,
        hands: { R: "corn" },
        pose: p.move ? POSE.run : acting(t, [[0, "cheer"], [S(17), "pointL"], [S(18), "shrug"], [S(19), "pointUp"]]),
        face: last(t, [[0, "laugh"], [S(18), "grin"], [S(19), "laugh"]]),
        turn: -.50,
        jump: !p.move && on(t, S(17), E(17)) ? .07 * abs(sin(t * 10)) : 0,
      };
    }
    // Finale Photobomb: Bawling happy comic waterfall tears holding Uncle's tissue box!
    if (t >= M.hourCry - .25) {
      const p = track([[M.hourCry - .25, 4.2, 5.2], [S(29) - .08, 2.45, 5.80]], t, { stride: .46 });
      return {
        ...b, ...p, tear: 2,
        hands: { L: "tissues" },
        pose: p.move ? POSE.run : POSE.wipe,
        face: "hurt", turn: -.45,
        jump: .05 * abs(sin(t * 12)),
      };
    }
    // Background strolling/watching fireworks near the right park bench
    return { ...b, x: 4.8, z: -2.4, hands: { R: "corn" }, pose: t >= M.fire ? POSE.cheer : POSE.hold, face: "happy" };
  }

  // ---------- Teacher & High-School Student (Emotional Gratitude Turn!) ----------
  function teacher(t) {
    const b = { t, id: 7, talk: talk("teacher", t), blink: (t * .28) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    if (on(t, M.thanks - .1, M.countdown + .2)) {
      const p = track([[M.thanks - .1, 3.8, 1.4], [S(21) - .15, .10, 1.95]], t, { stride: .36 });
      return {
        ...b, ...p,
        hands: { L: "icedCup" },
        pose: p.move ? POSE.holdL : acting(t, [[0, "wave"], [S(21), "offer"], [S(22), "happy" in POSE ? "wave" : "holdL"]]),
        face: "happy", turn: -.52,
      };
    }
    return { ...b, x: 5.2, z: 6.2, hands: { R: "sparkler" }, pose: t >= M.fire ? POSE.cheer : POSE.hold, face: "happy" };
  }

  function student(t) {
    const b = { t, id: 8, talk: talk("student", t), blink: (t * .30 + .5) % 1 < .03 };
    if (on(t, M.dec12, M.palace)) return null;
    if (on(t, M.thanks - .1, M.countdown + .2)) {
      const p = track([[M.thanks - .1, 4.4, 1.6], [S(21) - .15, .92, 2.08]], t, { stride: .38 });
      return {
        ...b, ...p,
        hands: { L: "book", R: "phone" },
        pose: p.move ? POSE.holdL : acting(t, [[0, "holdL"], [S(22), "cheer"]]),
        face: "grin", turn: -.55,
        jump: on(t, S(22), E(22)) ? .06 * abs(sin(t * 9)) : 0,
      };
    }
    return { ...b, x: 6.1, z: 6.2, hands: { R: "sparkler" }, pose: t >= M.fire ? POSE.cheer : POSE.wave, face: "laugh" };
  }

  // ---------- 16 Lively Riverside Couples & New Year Visitors ----------
  const CROWD_SPOTS = [
    [-6.6, 2.3], [-5.8, 2.3], [-6.2, -2.5], [-5.3, -2.5],
    [2.5, -2.2], [3.3, -2.2], [-7.8, -5.2], [-6.9, -5.2],
    [6.5, -4.4], [7.4, -4.4], [-8.8, 6.2], [-7.9, 6.2],
    [7.6, 6.0], [8.5, 6.0], [-2.8, -8.5], [2.8, -8.5],
  ];
  function visitor(i, t) {
    if (on(t, M.dec12, M.palace)) return null;
    const [x, z] = CROWD_SPOTS[i], id = 20 + i, couple = i < 14;
    const celebrating = t >= M.fire;
    return {
      t, id, x, z,
      blink: (t * .35 + i * .31) % 1 < .03,
      turn: (i % 2 === 0 ? .28 : -.28) + .12 * sin(t + i),
      hands: i % 3 === 0 ? { R: "sparkler" } : i % 3 === 1 ? { L: "icedCup" } : { R: "phone" },
      pose: celebrating ? blend(POSE.cheer, POSE.wave, .5 + .5 * sin(t * 6 + i)) : (i % 2 === 0 ? POSE.hold : POSE.wave),
      face: celebrating ? "laugh" : "happy",
      heart: couple && (t < M.rewind || celebrating) && i % 2 === 0 ? 1 : 0,
      jump: celebrating ? .09 * abs(sin(t * 7 + i)) : 0,
    };
  }

  // ---------- Cinematographic Shot List Across All 3 High-Shader 3D Locations ----------
  const v = a => V(...a);
  const go = (p0, l0, p1, l1, f0 = 40, f1 = f0) => (t, u) => {
    const e = mix(u, ease(u), .84);
    cam.position.copy(v(p0)).lerp(v(p1), e);
    const l = v(l0).lerp(v(l1), e);
    cam.position.x += .009 * sin(t * .9);
    cam.position.y += .007 * sin(t * 1.15 + 1);
    cam.fov = mix(f0, f1, e);
    cam.updateProjectionMatrix();
    cam.lookAt(l);
  };
  const jolt = (t, a, k = .055) => {
    const q = t < a ? 0 : k * Math.exp(-(t - a) * 4.5);
    cam.position.x += q * sin(t * 61);
    cam.position.y += q * sin(t * 53);
  };

  const SH = [
    // 0. Cold open: Full clear framing of Songha + drink table + empty red stool + golden Royal Palace!
    [0, go([-1.15, 1.62, 7.65], [-1.25, 1.25, 2.0], [-1.35, 1.56, 6.95], [-1.25, 1.25, 2.0], 44), { blur: .80, focus: 5.2, sad: .22 }],
    // 1. Grand Title Reveal: Sweeping low-angle over Chaktomuk River & golden Royal Palace Spire!
    [M.title, go([2.2, 1.8, 17.5], [0, 4.4, -14], [-.8, 2.8, 11.2], [0, 4.2, -16], 46, 44), { mirror: "water", blur: .22, focus: 16 }],
    // 2. Rewind Flashback into 3D Wing B: Full view of Songha + Sroknh & Sroknh Edu dual screens + 12 Dec calendar!
    [M.dec12, go([RX + .35, 1.92, 3.65], [RX, 1.62, -1.45], [RX - .25, 1.84, 3.15], [RX, 1.58, -1.45], 48, 46), { blur: .32, focus: 4.1, warm: .16 }],
    // 3. Medium close-up as Lina calls on 12 Dec while Songha types blindly!
    [S(5) - .20, go([RX - .45, 1.68, 2.95], [RX + .05, 1.48, -.75], [RX - .25, 1.64, 2.65], [RX + .05, 1.46, -.75], 44), { blur: .62, focus: 3.1, warm: .20 }],
    // 4. Cut to 3D Wing C: 14 Dec Phnom Penh Café — wide framing showing Lina, clock spinning 6:00 -> 8:30 & Songha sprinting in!
    [M.dec14, go([CX, 1.72, 4.55], [CX - .15, 1.48, -.6], [CX + .1, 1.66, 4.15], [CX, 1.40, -.35], 46), { blur: .48, focus: 4.2, warm: .22 }],
    // 5. Emotional heartbreak two-shot in 14 Dec Café — BOTH Lina and Songha cleanly framed!
    [S(8) - .20, go([CX, 1.64, 5.05], [CX, 1.38, -.35], [CX - .15, 1.60, 4.70], [CX - .08, 1.38, -.35], 46), { blur: .72, focus: 4.6, sad: .32, warm: .14 }],
    // 6. Seen Dec 14 Heartbreak hold on Songha left alone in café
    [M.seen, go([CX + .65, 1.54, 3.35], [CX + .85, 1.35, -.35], [CX + .85, 1.58, 3.85], [CX + .85, 1.35, -.35], 42), { blur: .95, focus: 3.4, sad: .52 }],
    // 7. Return to 31 Dec Royal Palace Riverfront — sweeping past glowing Palace down to Songha drinking alone!
    [M.palace, go([-3.6, 2.6, 9.6], [-1.0, 2.1, -6.5], [-1.3, 1.58, 7.2], [-1.2, 1.25, 2.0], 45, 43), { blur: .45, focus: 5.5, sad: .24 }],
    // 8. Escalation 1: Uncle Vendor clean full two-shot (Songha left + table + Uncle right!)
    [M.uncleIn, go([-.75, 1.62, 8.25], [-.85, 1.26, 2.15], [-.85, 1.58, 7.65], [-.85, 1.26, 2.15], 45), { blur: .76, focus: 5.6, jolt: M.stoolGrab }],
    // 9. Deadpan punchline close-up on Songha ("Selling drinks or emotional damage?")
    [S(14) - .15, go([-1.65, 1.50, 5.25], [-1.90, 1.32, 2.15], [-1.80, 1.48, 4.75], [-1.90, 1.32, 2.15], 40), { blur: 1.0, focus: 2.9, jolt: S(14) }],
    // 10. Escalation 2: Couple Selfie Ambush — Songha cleanly left foreground, Dara & Nita unobstructed right + Palace!
    [M.coupleIn, go([-2.35, 1.56, 6.55], [-.05, 1.38, -.6], [-2.10, 1.54, 6.05], [.12, 1.38, -.6], 45), { blur: .38, focus: 6.2, jolt: M.flash }],
    // 11. Escalation 3: Pu Hour crashes in — clean full two-shot (Songha left + table + Pu Hour right!)
    [M.hourIn, go([-.75, 1.62, 8.15], [-.85, 1.30, 2.15], [-.85, 1.58, 7.55], [-.85, 1.30, 2.15], 45), { blur: .78, focus: 5.5, jolt: S(17) }],
    // 12. The song scene «បួងសួង». Slow camera moves only.
    [M.sadTurn, go([-1.15, 1.64, 8.1], [-1.45, 1.42, 2.0], [-1.55, 1.50, 5.9], [-1.78, 1.38, 2.0], 43, 40), { blur: .90, focus: 4.6, sad: .60, dark: 0.12 }],
    [M.photos, go([-1.60, 1.52, 6.0], [-1.80, 1.38, 2.0], [-1.66, 1.50, 5.6], [-1.82, 1.38, 2.0], 40), { blur: 1.1, focus: 2.0, sad: .70, dark: 0.2 }],
    [M.cry, go([-1.72, 1.52, 6.1], [-1.90, 1.36, 2.15], [-1.88, 1.46, 4.55], [-1.96, 1.36, 2.15], 40, 37), { blur: 1.1, focus: 2.9, sad: .72, dark: 0.2 }],
    [M.pray, go([-.10, 1.30, 11.9], [-.32, 1.75, 7.2], [-.30, 1.38, 10.9], [-.35, 1.55, 7.2], 44, 42), { blur: .70, focus: 4.4, sad: .62, dark: 0.16 }],
    [M.memory, go([.24, 1.52, 12.9], [.22, 1.42, 7.2], [.24, 1.48, 12.0], [.22, 1.36, 7.2], 42), { blur: .95, focus: 4.2, sad: .30, warm: .34, gold: .14, dark: 0.06 }],
    [M.gone + 1.2, go([.02, 1.46, 10.9], [-.10, 1.36, 7.2], [-.10, 1.44, 10.1], [-.18, 1.34, 7.2], 40), { blur: .95, focus: 3.6, sad: .85, dark: 0.26 }],
    [M.walk, go([-1.9, 1.35, 12.2], [-2.2, 1.35, 6.8], [.2, 1.35, 12.2], [-.1, 1.30, 6.8], 45), { blur: .45, focus: 5.4, sad: .72, dark: 0.22 }],
    [M.fall, go([.45, 1.20, 11.4], [.52, 1.10, 7.2], [.52, .98, 10.1], [.55, .74, 7.2], 42, 40), { blur: .95, focus: 3.8, sad: .85, dark: 0.26 }],
    [M.far, go([.50, 1.15, 11.6], [.50, 1.00, 7.2], [.10, 5.4, 19.6], [.10, 3.1, -4], 42, 48), { blur: .16, focus: 10, sad: .85, dark: 0.26 }],
    // 12c. He finally speaks
    [S(20) - .3, go([-1.70, 1.48, 5.5], [-1.85, 1.34, 2.10], [-1.80, 1.44, 5.0], [-1.88, 1.34, 2.10], 40, 38), { blur: 1.08, focus: 3.0, sad: .52 }],
    // 13. Warm Gratitude Surprise: Full clean group shot (Songha left + Teacher + Student right!)
    [M.thanks, go([-.35, 1.68, 9.75], [-.40, 1.32, 2.05], [-.40, 1.64, 9.15], [-.40, 1.32, 2.05], 48), { blur: .68, focus: 7.0, warm: .16 }],
    // 14. Touched warm close-up on Songha wiping a soft smile tear
    [S(23) - .20, go([-1.55, 1.48, 5.20], [-1.92, 1.32, 2.15], [-1.72, 1.46, 4.65], [-1.92, 1.32, 2.15], 39), { blur: 1.02, focus: 2.8, warm: .22 }],
    // 15. Midnight Countdown & HUGE Fireworks Explosion over the Golden Royal Palace!
    [M.countdown, go([.6, 1.55, 13.0], [-.2, 4.8, -12], [-.5, 1.85, 12.0], [-.2, 6.2, -16], 49, 51), { blur: .18, focus: 12.5, gold: .24, jolt: M.fire }],
    // 16. Midnight Phone PING! Songha looks at phone in shock & spins around!
    [M.ping, go([-.05, 1.52, 10.6], [-.35, 1.34, 7.20], [-.25, 1.50, 10.0], [-.35, 1.34, 7.20], 40), { blur: .92, focus: 3.1, gold: .18 }],
    // 17. Lina Reveal under Golden Riverside Lamp Post — BOTH Songha and Lina cleanly inside frame!
    [M.linaReveal, go([.50, 1.58, 12.2], [.55, 1.36, 6.45], [.65, 1.54, 11.4], [.65, 1.36, 6.45], 45, 43), { blur: .82, focus: 5.0, warm: .20, gold: .20 }],
    // 18. Comedy Button: Songha + Lina + Pu Hour crying happy tears ALL 100% cleanly framed!
    [S(27) - .20, go([1.05, 1.62, 12.8], [1.25, 1.38, 6.15], [1.35, 1.64, 13.2], [1.40, 1.40, 6.05], 46), { blur: .58, focus: 6.4, gold: .22, jolt: M.snap }],
    // 19. Grand Finale Gliding Back Across Rippling Chaktomuk River Framing Royal Palace + Dazzling Fireworks!
    [M.end, go([1.2, 1.85, 20.5], [0, 5.8, -12], [0, 3.6, 27.5], [0, 6.6, -15], 50, 48), { mirror: "water", blur: .16, focus: 18, gold: .26 }],
  ];

  const faceI = w.key.intensity, bkI = w.back.intensity, hemI = w.hemi.intensity;
  const over = makeOverlay();

  const ALL = [
    [A.songha, songha], [A.lina, lina], [A.hour, hour], [A.uncle, uncle],
    [A.dara, dara], [A.nita, nita], [A.teacher, teacher], [A.student, student],
    ...crowd.map((a, i) => [a, t => visitor(i, t)]),
  ];

  return real => {
    const t = real;
    let i = 0; while (i + 1 < SH.length && t >= SH[i + 1][0]) i++;
    const [a, move, o = {}] = SH[i], b = SH[i + 1]?.[0] ?? M.length;
    move(t, clamp((t - a) / max(.001, b - a)));
    if (o.jolt) jolt(t, o.jolt);
    cam.updateMatrixWorld();

    // Update movable 3D props: Extra red stool disappears when Uncle grabs it; tissue box pops onto table!
    set.extraStool.visible = t < M.stoolGrab + .15;
    if (t >= M.stoolGrab + .55 && t < M.hourCry) {
      set.tissueBox.visible = true;
      const sc = back((t - (M.stoolGrab + .55)) / .28);
      set.tissueBox.scale.setScalar(sc);
    } else {
      set.tissueBox.visible = false;
    }

    // Dynamic clock spin in 14 Dec Café flashback (6:00 PM -> 8:30 PM)
    const clockSpin = on(t, M.dec14, M.palace) ? ease((t - M.dec14) / 1.05) : 0;

    // Fireworks ambient sky flash illuminating the Royal Palace & Riverfront!
    const fwFlash = t > M.fire ? .95 * max(0, ...FW_BEATS.map(d => t < M.fire + d ? 0 : Math.exp(-(t - M.fire - d) * 3.2))) : 0;
    const insideRoom = on(t, M.dec12, M.palace);
    w.key.intensity = insideRoom ? 0 : faceI;
    w.back.intensity = insideRoom ? 0 : bkI;
    w.hemi.intensity = (insideRoom ? hemI * .78 : hemI) + fwFlash;

    // Subtle VHS rewind shimmer during the 0.45s jump from 31 Dec back to 12 Dec
    const rewind = on(t, M.rewind, M.dec12 + .35) ? sin(clamp((t - M.rewind) / max(.1, M.dec12 + .35 - M.rewind)) * PI) : 0;

    set.update(t, { palaceGlow: insideRoom ? 0 : 1 + fwFlash * .6, clockSpin });

    for (const [act, f] of ALL) {
      const s = f(t);
      if (!s) { act.hide(); continue; }
      s.tint = insideRoom ? .94 : mix(.96, 1.04, clamp(fwFlash));
      act.show(s);
    }

    fire.material.uniforms.t.value = t;
    w.render(t, {
      mirror: o.mirror || "floor",
      blur: o.blur || 0,
      focus: o.focus || 8,
      line: 1,
      gold: (o.gold || 0) + fwFlash * .22,
      sad: o.sad || 0,
      dark: o.dark || 0,
      warm: o.warm || 0,
      rewind,
    });
    over(real, t);
  };
});
