// 'Call me Thang Phu Hour!' — Direct New Year 2027 sequel to 'The mic is still on!'.
// Unified deterministic timeline driving every character, prop, LED screen, spotlight, firework, and bokeh camera shot.
import * as THREE from "three";
import { makeWorld, play, V, Kit, words, rng } from "./engine.js";
import { makeSet, C } from "./set.js";
import { makeActor, track, POSE, blend, clamp, ease, mix, back } from "./people.js";
import { makeOverlay } from "./overlay.js";

const { sin, cos, PI, abs, min, max, floor, hypot } = Math;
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
const LOUD = 60 / 126;

play(M.length, async () => {
  await Promise.all([
    document.fonts.load("60px KKoulen", "ផ្សារ"),
    document.fonts.load("700 60px KBat", "ផ្សារ"),
    document.fonts.load("700 60px Latin", "a"),
  ]);

  const w = makeWorld(document.getElementById("scene")), set = makeSet(w), cam = w.camera;
  const [DX, DZ] = C.desk, [RX, RZ] = C.ring, TOP = C.top;

  // Songha's laptop on the sound desk
  const lap = new Kit();
  lap.box("#c9ccd8", [0, .012, 0], [.44, .024, .30], "gloss");
  lap.box("#d9dce6", [0, .15, .16], [.46, .30, .018], "gloss", [.22, 0, 0]);
  lap.box("#0c2a86", [0, .15, .172], [.17, .12, .008], "gloss", [.22, 0, 0]);
  lap.box("#f2702a", [0, .175, .178], [.17, .03, .006], "gloss", [.22, 0, 0]);
  const lg = lap.build(set.all); lg.position.set(DX + .16, .89, DZ - .12);

  // Cast actors
  const mk = (look, res, tall) => makeActor(w, look, { res, tall });
  const A = {
    songha: mk("songha", 7.5, 1.72),
    hour: mk("hour", 7.5, 1.80),
    mae: mk("mae", 6.2, 1.60),
    grandma: mk("grandma", 5.8, 1.34),
    teacher: mk("teacher", 6.2, 1.64),
    mc: mk("mc", 6.0, 1.66),
    kid1: mk("kid1", 5.5, 1.14),
    kid2: mk("kid2", 5.5, 1.12),
    drum1: mk("drum", 3.2),
    drum2: mk("c6", 3.2),
    aps1: mk("aps", 3.4),
    aps2: mk("aps", 3.4),
  };
  const crowd = [];
  for (const l of ["c0", "c1", "c2", "c3", "c4", "c5", "c7", "c8", "c9", "c10", "c11", "c13", "c14", "c15"]) {
    crowd.push(mk(l, 3.6));
  }
  const G1 = 3, G2 = 9; // the same two sturdy villagers who hoist Chhenghour offstage!

  // ---------- Fireworks & Festive Confetti ----------
  const R = rng(19), fw = { o: [], v: [], b: [], c: [] };
  const FT = [0, .55, 1.1, 1.75, 2.4, 3.1, 4.2, 5.3, 6.4, 7.6];
  // Opening distant celebration pops + huge finale fireworks over the festival & bridge!
  const bursts = [
    [1.2, -5.5, 16, -24], [3.5, 5.0, 18, -25],
    ...FT.map((d, i) => [M.fire + d, (i % 2 ? 1 : -1) * (1.8 + (i % 3) * 2.5), 14.5 + (i * 3) % 7, -18 - (i % 3) * 5]),
  ];
  bursts.forEach(([bt, ox, oy, oz], i) => {
    const c = new THREE.Color(["#ffd36b", "#ff6b9c", "#7fd0ff", "#ffb04a", "#b58cff", "#8effb0"][i % 6]);
    const c2 = new THREE.Color("#fff4cc");
    for (let k = 0; k < 220; k++) {
      const u = R(-1, 1), a = R(0, 2 * PI), e = Math.sqrt(1 - u * u), s = R(5.0, 7.4) * (k % 3 ? 1 : .55);
      fw.o.push(ox, oy, oz); fw.v.push(e * cos(a) * s, u * s, e * sin(a) * s); fw.b.push(bt);
      const q = k % 3 ? c : c2; fw.c.push(q.r, q.g, q.b);
    }
  });
  const pts = (n, vs, extra) => {
    const g = new THREE.BufferGeometry();
    for (const [k, [a, s]] of Object.entries(n)) g.setAttribute(k, new THREE.Float32BufferAttribute(a, s));
    const p = new THREE.Points(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { t: { value: 0 } }, vertexShader: vs,
      fragmentShader: "varying vec4 c;void main(){float r=length(gl_PointCoord-.5);if(r>.5)discard;gl_FragColor=vec4(c.rgb,c.a*smoothstep(.5,.2,r));}",
      ...extra,
    }));
    p.frustumCulled = false; p.layers.set(1); w.scene.add(p); return p;
  };
  const fire = pts(
    { position: [fw.o, 3], v: [fw.v, 3], b: [fw.b, 1], col: [fw.c, 3] },
    "attribute vec3 v,col;attribute float b;uniform float t;varying vec4 c;void main(){float u=t-b;float k=(1.-exp(-u*2.4))/2.4*2.;vec3 p=position+v*k+vec3(0.,-.55*u*u,0.);c=vec4(col*2.7,u<0.||u>2.4?0.:pow(1.-u/2.4,1.3));vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=(u<0.||u>2.4)?0.:(.54-.12*u)*projectionMatrix[1][1]*960./-q.z;}",
    { blending: 2 },
  );

  // Confetti bursts at MC welcome & giant LED reveal
  const cf = { o: [], r: [], c: [] };
  for (let i = 0; i < 650; i++) {
    cf.o.push(R(-6.5, 6.5), R(5.5, 9.5), R(-11, 2));
    cf.r.push(R(0, 6), R(.5, 1.1));
    const c = new THREE.Color(["#ffd34d", "#ff5f8f", "#4fb0ff", "#5fe08a", "#ffffff"][i % 5]);
    cf.c.push(c.r, c.g, c.b);
  }
  const conf = pts(
    { position: [cf.o, 3], r: [cf.r, 2], col: [cf.c, 3] },
    `attribute vec2 r;attribute vec3 col;uniform float t;varying vec4 c;void main(){float u=t-${M.ledBoom.toFixed(3)};vec3 p=position;p.y-=u*r.y*1.25;p.x+=.35*sin(u*2.+r.x);p.z+=.3*cos(u*1.7+r.x);c=vec4(col*(.6+.5*abs(sin(u*6.+r.x))),u<0.||p.y<0.?0.:1.);vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=(u<0.||p.y<0.)?0.:.055*projectionMatrix[1][1]*960./-q.z;}`,
  );

  // ---------- Key coordinates ----------
  const HX = DX + 1.55, HZ = DZ - .62; // Chhenghour's spot right beside Songha's desk
  const SX = DX + .06, SZ = DZ - .65;  // Songha behind his sound desk
  const SQX = -.25, SQZ = -2.40;       // Center plaza for Escalations 1-3

  // Carry trajectory for finale callback (carried right across the plaza!)
  const carry = t => {
    const p = track([[M.grab + .42, HX, HZ], [M.fire + 1.4, HX + 9.2, HZ - .3]], t);
    return [p.x, p.z, p];
  };

  // ---------- Ly Chhenghour ("Thang Phu Hour" / "Pu Hour") ----------
  function hour(t) {
    const b = { t, id: 3, talk: talk("hour", t), blink: (t * .31 + .4) % 1 < .03 };
    const shadesOn = on(t, M.shades, M.sad + .2);
    const shadesDrop = on(t, S(9) + .2, M.kids) || on(t, M.ledBoom + .3, M.sad + .2) ? 1 : 0;

    // Act 1: Laughing in plaza watching Mae chase Songha!
    if (t < M.desk - .05) {
      return { ...b, x: HX + .3, z: HZ - 1.1, pose: blend(POSE.cheer, POSE.point, .5 + .5 * sin(t * 7)), face: "laugh", hands: { R: "coco" }, turn: .4, jump: .05 * abs(sin(t * 8)) };
    }
    // Act 2a: At desk venting -> puts on cool sunglasses & red-gold martial arts fan!
    if (t < M.stageWalk) {
      const cool = t >= M.shades;
      return {
        ...b, x: HX, z: HZ, shades: cool ? 1 : 0, aura: cool ? up(t, M.shades, .35) : 0,
        hands: cool ? { R: "goldfan" } : {},
        pose: acting(t, [[0, "hips"], [S(4), "shrug"], [at(4, .5), "pointL"], [S(5), "hips"], [M.shades, "hero"]]),
        face: last(t, [[0, "angry"], [S(4), "worry"], [S(5), "bored"], [M.shades, "smug"], [S(6), "grin"]]),
        turn: cool ? .12 : -.48,
        squash: .06 * hit(t, M.shades),
      };
    }
    // Act 2b: Struts onto stage -> Heroic Thang Phu Hour announcement -> MC calls him Pu Hour!
    if (t < M.kids - .25) {
      const p = track([[M.stageWalk, HX, HZ], [M.stageWalk + .75, 1.4, -7.8], [S(7) - .2, .12, -10.30]], t, { stride: .48 });
      const y = p.z < -9.5 ? TOP : p.z < -8.6 ? TOP * ease((-8.6 - p.z) / .9) : 0;
      const heroGlow = on(t, M.spot, M.scratch);
      return {
        ...b, ...p, y, shades: 1, shadesDrop, aura: heroGlow ? up(t, M.spot, .35) : 0,
        hands: p.move ? { R: "goldfan" } : { L: "mic", R: "goldfan" },
        pose: p.move ? POSE.run : acting(t, [[0, "hero"], [S(7), "shout"], [M.spot, "hero"], [M.reveal, "cheer"], [M.scratch, "rest"], [S(9) + .2, "shock" in POSE ? "stop" : "stop"], [S(10) - .1, "shout"]]),
        face: p.move ? "smug" : last(t, [[0, "smug"], [S(7), "grin"], [M.reveal, "smug"], [M.scratch, "blank"], [S(9) + .2, "shock"], [S(10) - .1, "rage"]]),
        red: on(t, S(10), M.kids) ? .45 : 0,
        sweat: on(t, S(9) + .3, M.kids) ? 1 : 0,
        jump: on(t, S(10), E(10)) ? .07 * abs(sin(t * 14)) : 0,
        squash: .06 * (hit(t, M.reveal) + hit(t, S(9) + .2) + hit(t, S(10))),
      };
    }
    // Act 3: Escalations 1, 2, 3 in center plaza (Kids -> Grandma -> Teacher!)
    if (t < M.runDesk) {
      return {
        ...b, x: SQX, z: SQZ, shades: 1, shadesDrop: .65,
        hands: { L: "goldfan" },
        pose: acting(t, [
          [0, "rest"], [S(11), "stop"], [S(12), "pointL"], [at(12, .5), "shrug"],
          [S(13), "rest"], [S(14), "head"], [at(14, .5), "stop"],
          [S(15), "worry" in POSE ? "rest" : "stop"], [S(16), "up"], [at(16, .45), "point"],
        ]),
        face: last(t, [
          [0, "bored"], [S(11), "shock"], [S(12), "rage"],
          [S(13), "blank"], [S(14), "shock"],
          [S(15), "worry"], [S(16), "rage"],
        ]),
        turn: on(t, M.kids, M.grandma) ? -.38 : on(t, M.grandma, M.teacher) ? .42 : .36,
        red: on(t, S(16), M.runDesk) ? .75 : on(t, S(12), M.grandma) ? .40 : 0,
        steam: on(t, S(16), M.runDesk) ? 1 : 0,
        sweat: 1,
        jump: (on(t, S(12), E(12)) || on(t, S(14), E(14)) || on(t, S(16), E(16))) ? .07 * abs(sin(t * 14)) : 0,
        squash: .06 * (hit(t, S(12)) + hit(t, S(14)) + hit(t, S(16))),
      };
    }
    // Act 4: Runs to desk begging Songha -> Songha's typo -> Live stream -> Mae bows politely -> Defeated!
    if (t < M.grab + .25) {
      const p = track([[M.runDesk, SQX, SQZ], [S(17) - .15, HX, HZ]], t, { stride: .50 });
      const sad = t >= M.sad;
      return {
        ...b, ...p, shades: shadesOn ? 1 : 0, shadesDrop: 1,
        hands: sad || on(t, M.liveOn - .1, M.liveOff + .1) ? {} : { R: "goldfan" },
        pose: p.move ? POSE.run : acting(t, [
          [0, "beg"], [S(17), "beg"], [S(18), "think"],
          [M.ledBoom, "head"], [S(20), "stop"], [S(21), "pointL"],
          [M.liveOn, "head"], [M.maePolite, "stop"], [M.maeRage, "rest"], [M.sad, "slump"],
        ]),
        face: p.move ? "worry" : last(t, [
          [0, "worry"], [S(17), "worry"], [S(18), "calm"],
          [M.ledBoom, "shock"], [S(20), "blank"], [S(21), "shock"],
          [M.liveOn, "hurt"], [M.maePolite, "blank"], [M.sad, "sad"],
        ]),
        turn: on(t, S(17), S(19)) || on(t, S(20), M.liveOn) ? -.52 : on(t, M.maePolite, M.maeRage) ? -.42 : 0,
        sweat: !sad ? 1 : 0,
        headY: sad ? 5 * up(t, M.sad, .5) : 0,
        lean: sad ? .08 * up(t, M.sad, .5) : 0,
        squash: .06 * (hit(t, M.ledBoom) + hit(t, M.betray)),
      };
    }
    // Act 5: Callback! Hoisted horizontally and marched offstage by G1 & G2 shouting "Thang Phu Hour!"
    const [cx, cz] = carry(t), u = back((t - M.grab - .25) / .28);
    if (cx > 12) return null;
    return {
      ...b, x: cx + .85 * u, z: cz + .04, jump: 1.44 * u + .06 * abs(sin(t * 14)), rot: 1.52 * u,
      shadow: 0, pose: blend(POSE.up, POSE.stop, .5 + .5 * sin(t * 13)),
      face: "rage", hands: {}, legsUp: 1 + sin(t * 15), move: .8, step: t * 15, red: .55, sweat: 1,
    };
  }

  // ---------- Ah Songha ----------
  function songha(t) {
    const b = { t, id: 1, talk: talk("songha", t), blink: (t * .29) % 1 < .03 };
    // Cold open: still running around the flower ring from Mae!
    if (t < M.title + .2) {
      const a = 2.2 - t * 1.85;
      return {
        ...b, x: RX + 2.1 * cos(a), z: RZ + 1.55 * sin(a), y: 0,
        dir: clamp(1.4 * sin(a), -1, 1), move: 1, step: t * 14,
        pose: POSE.up, face: "shock", sweat: 1, lean: .16 * clamp(1.4 * sin(a), -1, 1),
        turn: .65 * clamp(1.4 * sin(a), -1, 1), jump: .07 * abs(sin(t * 14)),
      };
    }
    // Act 4 finale chase #2: bolts away from Mae again!
    if (t > M.chase2) {
      const u = t - M.chase2, a = 2.4 - max(0, u - .55) * 1.85;
      const p = u < .55 ? track([[M.chase2, SX, SZ], [M.chase2 + .55, RX + 2.1 * cos(2.4), RZ + 1.55 * sin(2.4)]], t)
        : { x: RX + 2.1 * cos(a), z: RZ + 1.55 * sin(a), dir: clamp(1.4 * sin(a), -1, 1), move: 1, step: u * 14 };
      return { ...b, ...p, y: 0, pose: POSE.up, face: "shock", sweat: 1, bump: 1, lean: .16 * p.dir, turn: .7 * p.dir, jump: .07 * abs(sin(u * 14)) };
    }
    // Behind his sound desk with cartoon head-bump from Mae's ladle!
    const type = sin(t * 18) * 1.8;
    const keys = [
      [0, "rest"], [S(4), "head"], [S(5), "shrug"], [M.shades, "think"],
      [S(17), "rest"], [M.typing, "type"], [M.slip, "up"], [M.ledBoom, "face"],
      [S(20), "shrug"], [at(20, .55), "point"], [M.maePolite, "rest"], [M.maeRage, "up"],
    ];
    const pose = structuredClone(acting(t, keys));
    if (last(t, keys) === "type") { pose.L[1] += type; pose.R[1] -= type; }
    return {
      ...b, x: SX, z: SZ, y: .28, bump: 1, pose,
      face: last(t, [
        [0, "worry"], [S(5), "calm"], [M.shades, "blank"], [S(17), "calm"],
        [S(18), "smug"], [M.slip, "shock"], [S(20), "grin"], [M.maePolite, "worry"], [M.maeRage, "shock"],
      ]),
      turn: on(t, S(5), M.stageWalk) || on(t, S(17), M.maePolite) ? .45 : .12,
      sweat: on(t, M.desk, M.stageWalk) || on(t, M.slip, M.chase2) ? 1 : 0,
      jump: on(t, M.slip, M.slip + .4) ? .14 * sin(clamp((t - M.slip) / .4) * PI) : 0,
      squash: .06 * (hit(t, M.slip) + hit(t, M.maeRage)),
    };
  }

  // ---------- Mae (Mom) ----------
  function mae(t) {
    const b = { t, id: 7, talk: talk("mae", t), blink: (t * .27) % 1 < .03 };
    // Cold open chase!
    if (t < M.title + .2) {
      const a = 2.75 - t * 1.85, dir = clamp(1.4 * sin(a), -1, 1);
      return {
        ...b, x: RX + 2.1 * cos(a), z: RZ + 1.55 * sin(a), step: t * 13, move: 1, dir,
        hands: { R: "ladle", L: "shard" },
        pose: { L: [14 * (dir || 1), -10, 8], R: [12 + 8 * sin(t * 13), -36 + 9 * sin(t * 13), 7] },
        face: "rage", red: .8, steam: 1, lean: .14 * dir, turn: .6 * dir,
      };
    }
    // Appears behind Songha's desk to startle him -> then walks politely to Pu Hour -> then chases Songha again!
    if (t < M.slip - .45) return null;
    if (t < M.maePolite - .4) {
      const u = back((t - (M.slip - .35)) / .35);
      return {
        ...b, x: DX - .85, z: DZ - 1.25, y: .25 * u,
        hands: { R: "ladle" }, pose: POSE.up, face: "rage", red: .75, steam: 1, turn: .45,
      };
    }
    if (t < M.chase2) {
      const rage = t >= M.maeRage;
      // Stand cleanly between Songha (DX+0.06) and Chhenghour (HX=DX+1.55) so all 3 faces stay clear!
      const p = track([[M.maePolite - .4, DX - .85, DZ - 1.25], [M.maePolite + .1, DX + .84, DZ + .25]], t);
      return {
        ...b, ...p,
        hands: rage ? { R: "ladle" } : {},
        pose: rage ? POSE.up : POSE.sompeah,
        face: rage ? "rage" : "happy",
        red: rage ? .82 : 0,
        steam: rage ? 1 : 0,
        turn: rage ? -.62 : .58,
        tilt: rage ? .03 * sin(t * 42) : .08,
        squash: .07 * hit(t, M.maeRage),
      };
    }
    // Chase #2 around the festival ring!
    const u = t - M.chase2, a = 2.95 - max(0, u - .75) * 1.85;
    const p = u < .75 ? track([[M.chase2, HX - 1.05, HZ + .22], [M.chase2 + .75, RX + 2.1 * cos(2.95), RZ + 1.55 * sin(2.95)]], t)
      : { x: RX + 2.1 * cos(a), z: RZ + 1.55 * sin(a), dir: clamp(1.4 * sin(a), -1, 1) };
    return {
      ...b, ...p, step: u * 13, move: 1, hands: { R: "ladle" },
      pose: { L: [14 * (p.dir || 1), -10, 8], R: [12 + 8 * sin(u * 13), -36 + 9 * sin(u * 13), 7] },
      face: "rage", red: .82, steam: 1, lean: .14 * p.dir, turn: .6 * p.dir,
    };
  }

  // ---------- Festival MC ----------
  function mc(t) {
    const b = { t, id: 5, y: TOP, talk: talk("mc", t), hands: { R: "mic" }, blink: (t * .31) % 1 < .03 };
    const aside = on(t, M.stageWalk + .4, M.kids - .1);
    const x = aside ? mix(0, -1.08, up(t, M.stageWalk + .4, .5)) : 0;
    return {
      ...b, x, z: -10.38,
      pose: acting(t, [
        [0, "shout"], [M.spot, "rest"], [M.scratch, "think"], [S(9) - .1, "shout"],
        [M.cheer1, "cheer"], [M.ledBoom, "shout"], [M.grab, "cheer"],
      ]),
      face: last(t, [
        [0, "laugh"], [M.spot, "calm"], [M.scratch, "blank"], [S(9) - .1, "laugh"],
        [M.ledBoom, "laugh"], [M.sad, "calm"], [M.grab, "laugh"],
      ]),
      turn: aside ? .45 : 0,
      jump: on(t, M.cheer1, M.kids) || on(t, M.ledBoom, S(20)) || t > M.grab ? .10 * abs(sin(t * 7)) : .02 * abs(sin(t * 6)),
    };
  }

  // ---------- Kids (Escalation 1: sompeah asking Pu Hour for ang-pao!) ----------
  function kidActor(idx, t) {
    const b = { t, id: 30 + idx, talk: idx === 0 ? talk("kid", t) : 0, blink: (t * .35 + idx * .4) % 1 < .03 };
    if (on(t, M.kids - .1, M.grandma + .1)) {
      const targetX = SQX - (idx === 0 ? 1.02 : 1.72), targetZ = SQZ + (idx === 0 ? .22 : .38);
      const p = track([[M.kids - .1, -3.1, SQZ + .5], [S(11) - .25, targetX, targetZ]], t, { stride: .28 });
      return {
        ...b, ...p,
        pose: p.move ? POSE.run : (idx === 0 ? POSE.sompeah : POSE.offer),
        hands: p.move ? {} : (idx === 1 ? { R: "angpao" } : {}),
        face: p.move ? "grin" : "happy",
        turn: .55,
        jump: !p.move && on(t, S(11), E(11)) ? .07 * abs(sin(t * 9 + idx)) : 0,
      };
    }
    // Otherwise dancing cleanly near the left/back plaza away from Escalation spots!
    return {
      ...b, x: -3.4 + idx * .9, z: -5.2 - idx * .5,
      pose: blend(POSE.dance1, POSE.dance2, .5 + .5 * sin(t / LOUD * PI + idx)),
      face: "laugh", jump: .05 * abs(sin(t / LOUD * PI + idx)),
    };
  }

  // ---------- Grandma (Escalation 2: drags a blue plastic stool for "Pu Hour"!) ----------
  function grandma(t) {
    const b = { t, id: 9, talk: talk("grandma", t), blink: (t * .22) % 1 < .04 };
    if (on(t, M.grandma - .1, M.teacher - .08)) {
      const p = track([[M.grandma - .1, 3.2, SQZ + .3], [S(13) - .25, SQX + 1.12, SQZ + .18]], t, { stride: .22 });
      return {
        ...b, ...p,
        pose: p.move ? POSE.hold : POSE.offerL,
        hands: { L: "stool", R: "fan" },
        face: "happy", turn: -.55,
        lean: .08,
      };
    }
    // Parked cleanly at back-left plaza so she never photobombs Teacher!
    return {
      ...b, x: -2.9, z: -5.6,
      hands: { R: "fan" },
      pose: blend(POSE.dance1, POSE.dance2, .5 + .5 * sin(t / LOUD * PI)),
      face: on(t, M.scratch, M.mcCue) ? "blank" : "happy",
    };
  }

  // ---------- Teacher (Escalation 3: arrives in person with steaming hot tea!) ----------
  function teacher(t) {
    const b = { t, id: 11, talk: talk("teacher", t), blink: (t * .28) % 1 < .03 };
    if (on(t, M.teacher - .1, M.runDesk + .15)) {
      const p = track([[M.teacher - .1, 3.4, SQZ - .2], [S(15) - .25, SQX + 1.18, SQZ + .15]], t, { stride: .34 });
      return {
        ...b, ...p,
        pose: p.move ? POSE.hold : POSE.offerL,
        hands: { L: "teacup" },
        face: "happy", turn: -.55,
      };
    }
    // Stands near the noodle/tea stall cheering with everyone else
    return {
      ...b, x: 4.3, z: -4.2, hands: { R: "teacup" },
      pose: on(t, M.ledBoom, M.length) ? POSE.wave : POSE.hold,
      face: on(t, M.scratch, M.mcCue) ? "blank" : "happy", turn: -.4,
    };
  }

  // ---------- Band (Chhayam drummers + Apsara dancers) ----------
  const band = (k, t) => {
    const b = t / LOUD, quiet = on(t, M.scratch, M.cheer1) || on(t, M.sad, M.grab);
    return k < 2
      ? { t, x: -3.6 + k * 7.2, z: -8.9 - .1 * k, id: 20 + k, drum: true, pose: quiet ? POSE.rest : { L: [2, 26 + 7 * sin(b * PI * 2), 14], R: [-2, 26 - 7 * sin(b * PI * 2), 14] }, face: quiet ? "blank" : "happy", jump: quiet ? 0 : .03 * abs(sin(b * PI)), tilt: quiet ? 0 : .08 * sin(b * PI) }
      : { t, x: (k - 2.5) * 4.4, z: -11.6, y: TOP, id: 24 + k, pose: quiet ? POSE.rest : blend({ L: [-26, -16, -12], R: [18, 14, -10] }, { L: [-18, 14, -10], R: [26, -16, -12] }, .5 + .5 * sin(b * PI / 2)), face: quiet ? "blank" : "happy", tilt: quiet ? 0 : .10 * sin(b * PI / 2), hands: { L: "flower" }, stance: .6 };
  };

  // ---------- Festival Village Crowd (including G1 & G2 who hoist Chhenghour at the end!) ----------
  const N = crowd.length;
  function person(i, t) {
    const beat = t / LOUD + i * .06, id = i * 1.7;
    const s = { t, id, turn: .35 * sin(t * .7 + id), blink: (t * .37 + i * .31) % 1 < .035, look: sin(t * .5 + id) };
    const cheerFace = ["happy", "laugh", "grin", "happy"][i % 4];

    // G1 & G2 rush in at M.grab to carry Chhenghour offstage — exact callback!
    if ((i === G1 || i === G2) && t > M.grab - .55) {
      const f = i === G1 ? 0 : 1, [cx, cz] = carry(t);
      const p = track([[M.grab - .55, i === G1 ? -2.2 : 3.2, -1.2], [M.grab + .15, HX - .62 + f * 1.24, HZ]], t, { stride: .44 });
      const x = t > M.grab + .15 ? cx - .62 + f * 1.24 : p.x;
      const z = t > M.grab + .15 ? cz : p.z;
      if (x > 13) return null;
      return { ...s, x, z, step: t * 14, move: 1, dir: t < M.grab + .15 ? (p.dir || 1) : 1, pose: acting(t, [[0, "run"], [M.grab, "carry"]]), face: "happy" };
    }

    // Villager #0 holds up a live-stream phone during the viral scene!
    if (i === 0 && on(t, M.ledBoom, M.grab)) {
      return { ...s, x: HX + 1.35, z: HZ + .95, pose: POSE.phone, hands: { R: "livephone" }, face: "laugh", turn: -.45 };
    }

    // Default festival semicircle facing stage & center plaza
    const row = i % 2, ang = PI * (1.06 + .88 * (i + .5) / N);
    const rad = row ? 3.2 : 4.25;
    let x = -.2 + rad * 1.15 * cos(ang), z = -5.6 + rad * .72 * sin(ang);
    // Keep clear of center plaza during escalations
    if (hypot(x - SQX, z - SQZ) < 2.2) z -= 2.2;
    const confused = on(t, M.scratch, M.mcCue);
    const bigCheer = on(t, M.cheer1, M.kids) || on(t, M.ledBoom, M.maePolite) || t > M.grab;
    const sadQuiet = on(t, M.sad, M.grab);
    return {
      ...s, x, z,
      pose: confused ? POSE.think : sadQuiet ? POSE.rest : bigCheer ? blend(POSE.cheer, i % 2 ? POSE.up : POSE.wave, .5 + .5 * sin(beat * PI + i)) : blend(POSE.dance1, POSE.dance2, .5 + .5 * sin(beat * PI + i)),
      face: confused ? "blank" : sadQuiet ? "calm" : cheerFace,
      jump: confused || sadQuiet ? 0 : (bigCheer ? .14 : .04) * abs(sin(beat * PI + id * .6)),
    };
  }

  // ---------- Cinematographic Shot List (with tuned Bokeh DoF & smooth camera drift!) ----------
  const v = a => V(...a);
  const go = (p0, l0, p1, l1, f0 = 40, f1 = f0) => (t, u) => {
    const e = mix(u, ease(u), .82);
    cam.position.copy(v(p0)).lerp(v(p1), e);
    const l = v(l0).lerp(v(l1), e);
    cam.position.x += .010 * sin(t * .9);
    cam.position.y += .008 * sin(t * 1.15 + 1);
    cam.fov = mix(f0, f1, e);
    cam.updateProjectionMatrix();
    cam.lookAt(l);
  };
  const jolt = (t, a, k = .06) => {
    const q = t < a ? 0 : k * Math.exp(-(t - a) * 4.5);
    cam.position.x += q * sin(t * 61);
    cam.position.y += q * sin(t * 53);
  };

  const SH = [
    // 0. Cold open: High-angle clear view of Mae chasing Songha around the flower ring!
    [0, go([-.4, 3.25, 3.6], [2.2, 1.05, -3.5], [.6, 3.15, 2.8], [2.2, 1.05, -3.5], 47), { blur: .35, focus: 7.5 }],
    // 1. Iconic Khmer arched bridge & lotus lamps over rippling canal water!
    [M.title, go([2.8, .48, 26.2], [0, 2.2, 12.0], [-.3, 3.0, 22.0], [0, 2.5, 6.0], 44), { mirror: "water", blur: .22, focus: 11.5 }],
    // 2. Desk two-shot: Chhenghour complains about getting carried out
    [M.desk, go([-.35, 1.66, 7.6], [-.65, 1.38, 2.4], [-.50, 1.62, 6.9], [-.68, 1.38, 2.4], 40), { blur: .85, focus: 5.0 }],
    // 3. Tight close-up on Songha behind desk (head-bump!)
    [S(5) - .15, go([-1.15, 1.56, 5.5], [-1.36, 1.48, 2.38], [-1.30, 1.54, 4.9], [-1.38, 1.48, 2.38], 38), { blur: 1.0, focus: 3.0 }],
    // 4. Hero shades & gold fan reveal on Chhenghour!
    [M.shades, go([.32, 1.56, 5.4], [.12, 1.46, 2.42], [.16, 1.58, 4.5], [.12, 1.46, 2.42], 38, 36), { blur: 1.05, focus: 2.7, gold: .28 }],
    // 5. Tracking shot as Chhenghour struts proudly to the stage
    [M.stageWalk, go([-2.2, 1.30, 1.8], [.2, 1.5, -8.5], [-1.2, 1.68, -4.6], [.1, 1.9, -10.3], 44), { blur: .35, focus: 6.5 }],
    // 6. Onstage grab mic
    [S(7) - .20, go([.45, 2.02, -5.6], [.05, 2.22, -10.35], [.15, 2.08, -6.4], [.05, 2.22, -10.35], 40), { blur: .55, focus: 4.4 }],
    // 7. Volumetric gold spotlight reveal: "Call me Thang Phu Hour!" (headroom for ★ ថាងផូហ៊ួរ ★ badge!)
    [M.spot, go([.12, 2.15, -5.8], [.08, 2.38, -10.35], [.06, 2.22, -6.5], [.10, 2.38, -10.35], 40, 38), { blur: .85, focus: 3.9, gold: .32 }],
    // 8. Record scratch: dead-silent confused village reaction
    [M.scratch, go([.1, 2.15, 1.4], [0, 1.15, -5.5], [0, 2.05, .8], [0, 1.15, -5.5], 46), { blur: .30, focus: 6.5 }],
    // 9. Stage cut: MC beaming "Oh! Pu Hour!" while Hour drops shades in shock (both centered!)
    [M.mcCue, go([-.55, 2.08, -4.8], [-.45, 2.18, -10.35], [-.45, 2.08, -5.4], [-.45, 2.18, -10.35], 45), { blur: .70, focus: 5.2 }],
    // 10. Tight panic close-up on Hour correcting MC!
    [S(10) - .15, go([.38, 2.12, -6.9], [.12, 2.20, -10.35], [.18, 2.16, -7.55], [.12, 2.20, -10.35], 38), { blur: 1.0, focus: 3.1, jolt: S(10) }],
    // 11. Escalation 1: Kids run up doing sompeah asking Pu Hour for ang-pao!
    [M.kids, go([-.65, 1.40, 2.5], [-.82, 1.02, -2.4], [-.75, 1.36, 1.9], [-.82, 1.02, -2.4], 43), { blur: .82, focus: 4.4, jolt: S(12) }],
    // 12. Escalation 2: Grandma brings a blue plastic stool for "Pu Hour"!
    [M.grandma, go([.85, 1.42, 2.0], [.25, 1.08, -2.4], [.55, 1.36, 1.3], [.25, 1.08, -2.4], 42), { blur: .82, focus: 4.0, jolt: S(14) }],
    // 13. Escalation 3: Teacher brings steaming hot tea! (Clean two-shot!)
    [M.teacher, go([-.35, 1.48, 2.3], [.32, 1.12, -2.4], [-.25, 1.44, 1.65], [.32, 1.12, -2.4], 42), { blur: .88, focus: 4.2, jolt: S(16) }],
    // 14. Desk two-shot: Begging Songha -> Mae startles him -> typo slip!
    [M.runDesk, go([-.30, 1.66, 7.6], [-.68, 1.38, 2.4], [-.55, 1.62, 6.8], [-.72, 1.38, 2.4], 40), { blur: .78, focus: 4.9, jolt: M.slip }],
    // 15. Giant stage LED flashes "ពូហ៊ួរ ២០២៧!" completely unobstructed with full gold frame!
    [M.ledBoom - .05, go([.1, 2.30, -.1], [0, 2.80, -10.5], [0, 2.35, -1.3], [0, 2.80, -10.5], 49, 47), { blur: .20, focus: 9.8, jolt: M.ledBoom }],
    // 16. Songha awkwardly calls him "Pu" too!
    [S(20) - .20, go([-.30, 1.62, 6.6], [-.65, 1.42, 2.4], [-.48, 1.58, 5.75], [-.65, 1.42, 2.4], 39), { blur: .95, focus: 3.7, jolt: M.betray }],
    // 17. Live-stream Phone POV framing Hour & cheering villagers!
    [M.liveOn, go([.35, 1.54, 6.1], [.10, 1.36, 2.4], [.05, 1.48, 5.3], [.10, 1.36, 2.4], 42), { blur: .70, focus: 3.4 }],
    // 18. Mae suddenly bows politely to "Pu Hour", then snaps back to RAGE at Songha!
    [M.liveOff, go([-.38, 1.66, 7.9], [-.58, 1.38, 2.4], [-.60, 1.62, 7.1], [-.62, 1.38, 2.4], 42), { blur: .72, focus: 5.1, jolt: M.maeRage }],
    // 19. Mae chases Songha round 2 across the festival!
    [M.chase2, go([-.2, 3.1, 4.2], [1.8, 1.05, -3.0], [.6, 2.9, 3.4], [1.8, 1.05, -3.0], 47), { blur: .35, focus: 7.0 }],
    // 20. Defeated close-up: Hour removes shades -> "Delete me again!"
    [M.sad, go([.22, 1.54, 5.4], [.10, 1.44, 2.42], [.10, 1.52, 4.45], [.10, 1.44, 2.42], 38), { blur: 1.05, focus: 2.6 }],
    // 21. Callback finale: G1 & G2 hoist Hour horizontally and carry him away (wide tracking!)
    [M.grab, go([.1, 1.78, 8.6], [.9, 1.55, 2.2], [4.4, 1.78, 8.4], [5.2, 1.55, 2.2], 46), { blur: .40, focus: 6.4, jolt: M.grab + .25 }],
    // 22. Grand Fireworks Finale over Khmer arched bridge & glowing lotus canal!
    [M.fire, go([1.8, .65, 22.5], [0, 3.8, 6.0], [0, 3.6, 27.6], [0, 4.6, 3.0], 45), { mirror: "water", blur: .18, focus: 16 }],
  ];

  const faceI = w.key.intensity, bkI = w.back.intensity, hemI = w.hemi.intensity;
  let screenWas = "";
  const over = makeOverlay();
  const px = p => { const q = V(...p).project(cam); return [(q.x + 1) * 540, (1 - q.y) * 960, q.z < 1]; };

  const ALL = [
    [A.songha, songha], [A.hour, hour], [A.mae, mae], [A.grandma, grandma],
    [A.teacher, teacher], [A.mc, mc],
    [A.kid1, t => kidActor(0, t)], [A.kid2, t => kidActor(1, t)],
    [A.drum1, t => band(0, t)], [A.drum2, t => band(1, t)],
    [A.aps1, t => band(2, t)], [A.aps2, t => band(3, t)],
    ...crowd.map((a, i) => [a, t => person(i, t)]),
  ];

  return real => {
    const t = real;
    let i = 0; while (i + 1 < SH.length && t >= SH[i + 1][0]) i++;
    const [a, move, o = {}] = SH[i], b = SH[i + 1]?.[0] ?? M.length;
    move(t, clamp((t - a) / max(.001, b - a)));
    if (o.jolt) jolt(t, o.jolt);
    cam.updateMatrixWorld();

    // Spotlight drama during hero reveal & ambient fireworks flash at finale
    const spotVal = on(t, M.spot, M.scratch) ? up(t, M.spot, .35) : 0;
    const dim = spotVal * .48;
    const fwFlash = t > M.fire ? .85 * max(0, ...FT.map(d => t < M.fire + d ? 0 : Math.exp(-(t - M.fire - d) * 3))) : 0;
    w.key.intensity = faceI * mix(1, .35, dim);
    w.back.intensity = bkI * mix(1, .30, dim);
    w.hemi.intensity = hemI * mix(1, .65, dim) + fwFlash;

    const red = [7, 8, 9, 10, 19, 25].some(n => on(t, S(n) - .1, E(n) + .1));
    set.update(t, { red, spot: spotVal, off: () => dim * .55 });

    // Dynamic Stage LED Marquee!
    const ledKey = t < M.reveal ? "2027" : t < M.scratch ? "thang" : t < M.ledBoom ? "2027b" : t < M.fire ? "puhour" : "happy";
    if (ledKey !== screenWas) {
      screenWas = ledKey;
      set.screen.redraw((g, W, H) => {
        if (ledKey === "puhour") {
          g.fillStyle = "#5c0916"; g.fillRect(0, 0, W, H);
          g.strokeStyle = "#ffd84a"; g.lineWidth = 14; g.strokeRect(10, 10, W - 20, H - 20);
          words(g, "ពូហ៊ួរ ២០២៧!", W / 2, H / 2, H * .56, W * .88, "#ffe46b");
        } else if (ledKey === "thang") {
          g.fillStyle = "#220c38"; g.fillRect(0, 0, W, H);
          g.strokeStyle = "#ffd84a"; g.lineWidth = 12; g.strokeRect(10, 10, W - 20, H - 20);
          words(g, "ថាងផូហ៊ួរ", W / 2, H / 2, H * .56, W * .86, "#ffd84a");
        } else if (ledKey === "happy") {
          g.fillStyle = "#180a2e"; g.fillRect(0, 0, W, H);
          words(g, "សួស្តីឆ្នាំថ្មី ២០២៧", W / 2, H / 2, H * .50, W * .90, "#ffe46b");
        } else {
          g.fillStyle = "#140a24"; g.fillRect(0, 0, W, H);
          words(g, "២០២៧", W / 2, H / 2, H * .62, W * .82, "#ffd84a");
        }
      });
    }

    for (const [act, f] of ALL) {
      const s = f(t);
      if (!s || abs(s.x) > 18) { act.hide(); continue; }
      s.tint = act === A.hour && spotVal > 0 ? .96 : mix(1, .64, dim);
      act.show(s);
    }

    fire.material.uniforms.t.value = conf.material.uniforms.t.value = t;
    w.render(t, {
      mirror: o.mirror || "floor",
      blur: o.blur || 0,
      focus: o.focus || 8,
      line: 1,
      gold: o.gold || 0,
    });
    over(real, t, { px, cam, horns: set.horns.map(h => px([h.x, h.y, h.z])) });
  };
});
