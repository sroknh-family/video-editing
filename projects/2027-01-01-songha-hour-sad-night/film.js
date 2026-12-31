// Part 2: Songha drinks alone, Pu Hour stays with him, and one song makes both of them cry.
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
    [-9, 0, -40, -60],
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

  const HX = TX + .88, HZ = TZ - .02, CX2 = SX + .64, CZ2 = TZ + .62;
  const wave = (t, a, k = .05) => k * sin((t - a) * 1.5);
  const walkOut = (t, dx) => track([[M.walk, dx, 4.6], [M.length + 2, dx + .1, -4.2]], t, { stride: .34 });

  function songha(t) {
    const b = { t, id: 1, talk: talk("songha", t), blink: (t * .23) % 1 < .04 };
    if (on(t, M.lina, M.linaEnd) || on(t, M.memory, M.memoryEnd)) return null;
    if (t >= M.walk) return { ...b, ...walkOut(t, -.34), back: 1, nohat: true, pose: POSE.armOver, lean: .07 + .03 * sin(t * 2.1), tilt: .16, dir: 0 };
    const open = t >= M.listen, cry = on(t, M.listen + 1.6, M.listenEnd);
    return {
      ...b, x: SX, z: SZ, y: .12, sit: 1, tired: 1, blush: 1, red: t < S(12) ? .13 : .07,
      nohat: open, neck: open ? 1 : 0,
      hands: t < M.take + .3 ? { R: "drinkCan" } : on(t, M.listen, S(10) - .3) ? { R: "phone" } : t >= M.comfort ? { R: "water" } : {},
      notes: on(t, M.listen, M.listenEnd + .5) ? up(t, M.listen + .5) * (1 - up(t, M.listenEnd)) : 0,
      tilt: wave(t, 0, t < M.take ? .085 : .045), lean: wave(t, .6, t < M.take ? .05 : .02), headY: open && t < S(10) ? 4 : 2,
      pose: acting(t, [
        [0, "slump"], [.45, "sip"], [1.5, "slump"], [M.title + .5, "sip"], [M.call, "toast"], [E(2) + .3, "sip"], [S(3) + .5, "slump"],
        [S(4), "stop"], [S(4) + 1.2, "slump"], [S(6), "listen2"], [E(6), "knees"], [M.listen, "phone"], [S(10) - .3, "slump"],
        [S(11) + .5, "knees"], [M.comfort, "hold"], [S(13) - .2, "hold"],
      ], .4),
      face: last(t, [
        [0, "gloom"], [M.call, "tears"], [E(2) + .3, "gloom"], [S(4), "tears"], [E(4), "cry"], [S(5), "gloom"], [S(6), "tears"], [E(6) + .1, "cry"],
        [S(7) + .8, "gloom"], [M.listen + 3.2, "cry"], [S(10) - .4, "gloom"], [S(12) + 2, "tears"], [S(13) - .3, "sadsmile"],
      ]),
      tear: t < S(4) ? (t > 1 ? 1 : 0) : cry || on(t, S(4), S(8)) || t > S(12) ? 1.5 : 1,
      turn: t < S(3) ? .1 : t < S(12) ? .42 : .30, lookY: on(t, 0, S(3)) ? .7 : 0, look: t > S(3) ? .7 : 0,
    };
  }

  function hour(t) {
    const b = { t, id: 3, talk: talk("hour", t), blink: (t * .27 + .4) % 1 < .04 };
    if (on(t, M.lina, M.linaEnd) || t < M.hourIn) return null;
    // His own memory: he arrives with a flower, too late
    if (on(t, M.memory, M.memoryEnd)) return { ...b, talk: 0, x: .35, z: 6.3, hands: { R: "flower" }, pose: acting(t, [[0, "hold"], [M.memory + 1.4, "slump"]], .8), face: t < M.memory + 1.2 ? "worry" : "gloom", headY: 4 * up(t, M.memory + 1.2, .8), turn: .35 };
    if (t >= M.walk) return { ...b, ...walkOut(t, .32), back: 1, pose: POSE.armBack, lean: -.04, dir: 0 };
    const tearful = t >= M.hourCry;
    const common = {
      ...b, turn: -.45, look: -.7,
      face: last(t, [
        [0, "serious"], [S(9) - .4, "gloom"], [M.listen, "serious"], [M.listen + 2.4, "gloom"], [M.hourCry, "tears"], [M.hourCry + 2.0, "cry"],
        [S(10), "gloom"], [S(11), "tears"], [E(11) + .2, "cry"], [M.rise, "gloom"], [S(13), "gloom"], [S(14) - .3, "sadsmile"],
      ]),
      tear: tearful ? 1.5 : t > S(9) ? 1 : 0,
    };
    if (t < M.sit) {
      const p = track([[M.hourIn, 3.9, 2.9], [S(3) - .25, .30, 2.72], [M.take - .1, .30, 2.72], [M.sit, HX, HZ]], t, { stride: .42 });
      return { ...common, ...p, hands: t > M.take + .3 ? { R: "drinkCan" } : {}, pose: p.move ? POSE.rest : acting(t, [[0, "rest"], [S(3), "stop"], [E(3), "rest"], [M.take - .1, "offerL"]], .35) };
    }
    if (t < M.rise) return {
      ...common, x: HX, z: HZ, y: .12, sit: 1, tilt: tearful ? wave(t, 1, .05) : 0, headY: on(t, M.listen + 2.4, S(10)) ? 5 : 1,
      pose: acting(t, [[0, "knees"], [S(5), "hold"], [E(5), "knees"], [S(7), "offerL"], [E(7), "knees"], [S(9) - .3, "slump"], [M.hourCry + 1.4, "wipe"], [M.hourCry + 3.6, "knees"], [S(11) + .3, "hold"], [E(11), "wipe"]], .45),
    };
    const p = track([[M.rise, HX, HZ + .1], [M.rise + .55, HX + .1, CZ2], [M.comfort, CX2, CZ2]], t, { stride: .40 });
    return { ...common, ...p, pose: p.move ? POSE.rest : acting(t, [[0, "rest"], [M.comfort, "comfort"]], .5) };
  }

  // The night Lina left, holding the tea she had waited with
  function lina(t) {
    if (!on(t, M.lina, M.linaEnd)) return null;
    const a = mix(M.lina, M.linaEnd, .30), p = t < a ? { x: .4, z: 6.3 } : track([[a, .4, 6.3], [M.linaEnd + .8, .9, 2.6]], t, { stride: .36 });
    return { t, id: 2, ...p, dir: 0, back: t >= a ? 1 : 0, hands: { L: "twoTeas" }, pose: POSE.holdL, face: "gloom", tear: 1, headY: 3, turn: -.2 };
  }
  const uncle = t => t >= M.walk ? null : { t, id: 4, talk: 0, blink: (t * .25) % 1 < .03, x: C.cart[0] - .8, z: C.cart[1] + .9, pose: POSE.hips, face: "worry", turn: -.45 };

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

  const BOTH = [-1.10, 1.30, 2.15];
  const songhaCU = (o = {}) => [go([-1.62, 1.50, 5.7], [-1.84, 1.34, 2.10], [-1.76, 1.46, 5.0], [-1.88, 1.34, 2.10], 40, 38), { blur: 1.05, focus: 3.0, sad: .58, ...o }];
  const hourCU = (o = {}) => [go([-.42, 1.56, 5.8], [-.24, 1.46, 2.15], [-.34, 1.54, 5.1], [-.25, 1.46, 2.15], 40, 38), { blur: 1.05, focus: 3.0, sad: .58, ...o }];
  const SH = [
    [0, go([-1.10, 1.30, 5.9], [-1.62, 1.12, 2.1], [-1.30, 1.44, 6.5], [-1.60, 1.24, 2.1], 41), { blur: .95, focus: 4.0, sad: .55 }],
    [M.title, go([1.8, 2.0, 16.5], [0, 4.0, -12], [.2, 2.5, 13.2], [-.2, 3.7, -12], 46, 44), { mirror: "water", blur: .25, focus: 13, sad: .45 }],
    [M.call, go([-1.15, 1.58, 7.4], [-1.35, 1.24, 2.0], [-1.25, 1.54, 6.8], [-1.40, 1.24, 2.0], 43), { blur: .85, focus: 4.8, sad: .5 }],
    [M.hourIn, go([-.80, 1.66, 9.4], [-.88, 1.28, 2.2], [-.86, 1.62, 8.9], [-.90, 1.28, 2.2], 45), { blur: .75, focus: 5.8, sad: .48 }],
    [S(4) - .15, ...songhaCU()],
    [M.lina, go([.1, 1.60, 11.2], [.45, 1.40, 5.0], [.25, 1.62, 10.6], [.65, 1.36, 4.0], 43), { blur: .55, focus: 5.0, warm: .42, sad: .15 }],
    [M.linaEnd, ...songhaCU({ sad: .66 })],
    [M.take, go([-1.02, 1.60, 8.5], BOTH, [-1.08, 1.56, 7.9], BOTH, 44), { blur: .78, focus: 5.4, sad: .5 }],
    [S(5) + 1.3, ...hourCU()],
    [S(6) - .2, ...songhaCU({ sad: .64 })],
    [S(7) - .2, go([-1.18, 1.58, 8.3], BOTH, [-1.04, 1.54, 7.7], BOTH, 44, 43), { blur: .82, focus: 5.0, sad: .52 }],
    [S(9) - .35, ...hourCU({ sad: .62 })],
    [M.memory, go([-.35, 1.62, 11.4], [.25, 1.40, 6.0], [-.05, 1.60, 10.6], [.30, 1.40, 6.0], 42), { blur: .70, focus: 4.8, warm: .42, sad: .15 }],
    [M.listen, go([-1.0, 1.72, 9.2], [-1.10, 1.42, 2.15], [-1.10, 1.60, 8.0], [-1.10, 1.40, 2.15], 44), { blur: .78, focus: 5.8, sad: .60 }],
    [M.hourCry, go([-.36, 1.56, 5.9], [-.24, 1.52, 2.15], [-.28, 1.54, 4.9], [-.25, 1.50, 2.15], 40, 38), { blur: 1.08, focus: 3.0, sad: .68 }],
    [M.both, go([-1.10, 1.56, 7.8], [-1.10, 1.42, 2.15], [-1.10, 1.66, 8.9], [-1.10, 1.46, 2.15], 43), { blur: .82, focus: 5.2, sad: .68 }],
    [S(10) - .3, ...songhaCU()],
    [S(11) - .3, ...hourCU({ sad: .64 })],
    [M.rise, go([-1.25, 1.62, 8.4], [-1.25, 1.30, 2.3], [-1.45, 1.54, 7.2], [-1.50, 1.32, 2.4], 43), { blur: .82, focus: 5.0, sad: .45, warm: .10 }],
    [S(13) - .3, go([-1.62, 1.52, 6.5], [-1.72, 1.36, 2.3], [-1.70, 1.50, 6.0], [-1.72, 1.38, 2.3], 41), { blur: .98, focus: 3.8, sad: .38, warm: .16 }],
    [S(14) - .3, go([-1.38, 1.62, 6.8], [-1.52, 1.48, 2.8], [-1.44, 1.60, 6.3], [-1.54, 1.48, 2.8], 41), { blur: .98, focus: 3.4, sad: .34, warm: .18 }],
    [M.walk, go([.1, 1.55, 9.6], [0, 1.9, -3], [.1, 3.0, 15.0], [0, 4.4, -12], 45, 46), { blur: .28, focus: 8, sad: .36, warm: .12 }],
  ];

  const faceI = w.key.intensity, bkI = w.back.intensity, hemI = w.hemi.intensity;
  const over = makeOverlay();

  for (const k of ["dara", "nita", "teacher", "student"]) A[k].hide();
  crowd.forEach(c => c.hide());
  const ALL = [[A.songha, songha], [A.lina, lina], [A.hour, hour], [A.uncle, uncle]];

  return real => {
    const t = real;
    let i = 0; while (i + 1 < SH.length && t >= SH[i + 1][0]) i++;
    const [a, move, o = {}] = SH[i], b = SH[i + 1]?.[0] ?? M.length;
    move(t, clamp((t - a) / max(.001, b - a)));
    if (o.jolt) jolt(t, o.jolt);
    cam.updateMatrixWorld();

    set.extraStool.visible = t < M.walk; set.tissueBox.visible = true;
    // Late at night: the festival lamps are lower than in Part 1
    w.key.intensity = faceI * .72; w.back.intensity = bkI * .7; w.hemi.intensity = hemI * .62;
    set.update(t + 40, { palaceGlow: .55 });
    for (const l of set.lights) l.intensity *= .62;
    for (const [act, f] of ALL) { const q = f(t); if (!q) act.hide(); else { q.tint = .92; act.show(q); } }

    fire.material.uniforms.t.value = t;
    w.render(t, {
      mirror: o.mirror || "floor",
      blur: o.blur || 0,
      focus: o.focus || 8,
      line: 1,
      gold: o.gold || 0,
      sad: o.sad || 0,
      warm: o.warm || 0,
      dark: .22,
    });
    over(real, t);
  };
});
