/* Sroknh puppet kit: jointed cartoon characters for HyperFrames.
   Everything is a pure function of time, so any frame can be drawn in any order.
   Full instructions: .agents/skills/daily-video/SKILL.md */
(function () {
  const INK = "#2a1a1f", W = 1080, H = 1920;

  // ---------- time helpers ----------
  const ease = {
    linear: p => p,
    inOut: p => p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2,
    out: p => 1 - Math.pow(1 - p, 3),
    in: p => p * p * p,
    back: p => 1 + 2.7 * Math.pow(p - 1, 3) + 1.7 * Math.pow(p - 1, 2)
  };
  const hash = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

  // One animated number: start value plus keys {t: start, d: seconds, v: target, e: ease}
  class Channel {
    constructor(v) { this.start = v; this.keys = []; }
    to(t, d, v, e = "inOut") {
      if (!ease[e]) throw new Error("Unknown ease: " + e);
      this.keys.push({ t, d, v, e }); this.keys.sort((a, b) => a.t - b.t);
    }
    at(t, limit = this.keys.length) {
      let i = limit - 1;
      while (i >= 0 && this.keys[i].t > t) i--;
      if (i < 0) return this.start;
      const k = this.keys[i];
      if (k.d <= 0 || t >= k.t + k.d || typeof k.v !== "number") return k.v;
      const from = this.at(k.t, i);
      return from + (k.v - from) * ease[k.e]((t - k.t) / k.d);
    }
  }

  // ---------- characters ----------
  const LOOKS = {
    // Sroknh Comedy Universe core cast (see docs/UNIVERSE.md)
    dara:    { skin: "#d99a6c", hair: "short",  hairColor: "#1d1a24", top: "#ffffff", topShade: "#dfe6f2", bottom: "#27406f", shoe: "#e8542f", belly: 0,  detail: "student" },
    meng:    { skin: "#d18f62", hair: "spiky",  hairColor: "#1a1721", top: "#16a34a", topShade: "#15803d", bottom: "#1f2937", shoe: "#f59e0b", belly: 0,  detail: "jacket" },
    nita:    { skin: "#e2a779", hair: "long",   hairColor: "#281b24", top: "#6366f1", topShade: "#4f46e5", bottom: "#1e293b", shoe: "#ffffff", belly: 0,  skirt: true, detail: "collar", glasses: true },
    mae:     { skin: "#cf8e62", hair: "bun",    hairColor: "#2b2030", top: "#d9468f", topShade: "#b83276", bottom: "#5b2e8a", shoe: "#2f9fa8", belly: 14, skirt: true, detail: "flowers", lines: true },
    uncle:   { skin: "#b97a50", hair: "bald",   hairColor: "#4a4048", top: "#3f9c8f", topShade: "#2f7f75", bottom: "#5b4636", shoe: "#2c6fb5", belly: 34, detail: "krama", lines: true },
    bro:     { skin: "#dca070", hair: "swoosh", hairColor: "#241a3a", top: "#1f2430", topShade: "#11151d", bottom: "#111827", shoe: "#ffffff", belly: 0,  detail: "chain" },
    // Additional studio characters
    songha:  { skin: "#dca070", hair: "swoosh", hairColor: "#241a3a", top: "#f4772a", topShade: "#c9591a", bottom: "#1f2430", shoe: "#ffffff", belly: 0,  detail: "chain" },
    auntie:  { skin: "#cf8e62", hair: "bun",    hairColor: "#2b2030", top: "#e0559a", topShade: "#c03f82", bottom: "#6a3d9a", shoe: "#2f9fa8", belly: 16, skirt: true, detail: "flowers", lines: true },
    sophea:  { skin: "#e2a779", hair: "long",   hairColor: "#33212b", top: "#f4b52a", topShade: "#d8961a", bottom: "#2f6f8f", shoe: "#ffffff", belly: 0,  skirt: true, detail: "none" },
    grandma: { skin: "#c98d64", hair: "bun",    hairColor: "#d9d6de", top: "#f4efe4", topShade: "#d9d0bd", bottom: "#2f7d57", shoe: "#8a4b2a", belly: 10, skirt: true, detail: "krama", lines: true }
  };

  // brow: angle (minus = angry), browY: height, eye: opening, smile: -1 to 1, open: resting mouth opening
  const FACES = {
    normal:  { brow: 0,   browY: 0,   eye: 1,    smile: .35, open: 0,   pupil: 1 },
    happy:   { brow: 4,   browY: -8,  eye: 1,    smile: 1,   open: .45, pupil: 1.1 },
    laugh:   { brow: 6,   browY: -14, eye: 0,    smile: 1,   open: .95, pupil: 1 },
    sad:     { brow: 20,  browY: -4,  eye: .8,   smile: -.8, open: 0,   pupil: 1 },
    cry:     { brow: 24,  browY: -6,  eye: 0,    smile: -.7, open: .6,  pupil: 1, tears: true },
    angry:   { brow: -22, browY: 10,  eye: .75,  smile: -.7, open: .1,  pupil: .9 },
    shock:   { brow: 6,   browY: -34, eye: 1.35, smile: -.2, open: .9,  pupil: .5 },
    worried: { brow: 18,  browY: -12, eye: 1.1,  smile: -.45, open: .1, pupil: .8, sweat: true },
    smug:    { brow: -8,  browY: -4,  eye: .5,   smile: .8,  open: 0,   pupil: 1 },
    sleepy:  { brow: 8,   browY: 2,   eye: .28,  smile: -.1, open: .05, pupil: 1 }
  };

  // Degrees. s = shoulder, e = elbow. 0 hangs down; plus swings outward and up. L is left on screen.
  const POSES = {
    rest:   { Ls: 10,  Le: 8,   Rs: 10,  Re: 8 },
    hips:   { Ls: 48,  Le: -98, Rs: 48,  Re: -98 },
    point:  { Ls: 10,  Le: 8,   Rs: 92,  Re: 4 },
    wave:   { Ls: 10,  Le: 8,   Rs: 128, Re: 36, wave: true },
    cheer:  { Ls: 150, Le: 14,  Rs: 150, Re: 14 },
    shrug:  { Ls: 32,  Le: 84,  Rs: 32,  Re: 84 },
    scold:  { Ls: 48,  Le: -98, Rs: 70,  Re: 88, wag: true },
    ears:   { Ls: 112, Le: 100, Rs: 112, Re: 100 },
    think:  { Ls: 22,  Le: -70, Rs: 34,  Re: 140 },
    phone:  { Ls: 10,  Le: 8,   Rs: 62,  Re: 116 },
    beg:    { Ls: 28,  Le: -128, Rs: 28, Re: -128 }
  };

  const line = (d, w, c) =>
    `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 14}" stroke-linecap="round" stroke-linejoin="round"/>` +
    `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const shape = (d, c, w = 7) => `<path d="${d}" fill="${c}" stroke="${INK}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;

  function hair(k) {
    const c = k.hairColor, shine = `<path d="M-62,-86 Q-30,-112 12,-112" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="12" stroke-linecap="round"/>`;
    const cap = "M-126,-6 C-140,-150 140,-150 126,-6 C104,-36 100,-58 78,-70 C30,-48 -40,-44 -84,-66 C-104,-50 -106,-30 -126,-6Z";
    if (k.hair === "short") return { back: "", front: shape("M-126,-4 C-150,-118 -84,-150 -70,-142 L-52,-170 L-24,-148 L6,-178 L28,-146 L66,-164 L72,-134 C140,-112 134,-50 126,-4 C108,-30 104,-52 88,-68 L52,-46 L34,-72 L-8,-44 L-30,-70 L-76,-42 C-100,-40 -108,-26 -126,-4Z", c) + shine };
    if (k.hair === "spiky") return { back: "", front: shape("M-128,-8 C-146,-96 -110,-148 -78,-148 L-68,-192 L-22,-160 L8,-202 L42,-162 L86,-186 L92,-136 C144,-116 142,-54 126,-4 C108,-34 94,-58 68,-74 L30,-52 L0,-82 L-38,-54 L-76,-78 C-102,-56 -114,-34 -128,-8Z", c) + shine };
    if (k.hair === "swoosh") return { back: "", front: shape("M-126,0 C-146,-70 -132,-120 -98,-140 C-84,-206 40,-226 128,-176 C112,-172 106,-164 108,-156 C142,-120 138,-50 126,0 C114,-24 108,-48 98,-72 C40,-62 -30,-74 -72,-98 C-84,-66 -104,-40 -126,0Z", c) + `<path d="M-70,-128 Q0,-186 92,-166 M-40,-108 Q20,-146 88,-136" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="11" stroke-linecap="round"/>` };
    if (k.hair === "bun") return { back: `<circle cx="0" cy="-142" r="46" fill="${c}" stroke="${INK}" stroke-width="7"/>`, front: shape(cap, c) + shine };
    if (k.hair === "long") return { back: shape("M-128,-30 C-150,-160 150,-160 128,-30 C146,60 140,130 122,170 L-122,170 C-140,130 -146,60 -128,-30Z", c), front: shape("M-128,10 C-146,-150 146,-150 128,10 C112,-20 110,-50 92,-62 C70,-40 -60,-36 -92,-62 C-110,-50 -112,-20 -128,10Z", c) + shine };
    return { back: shape("M-122,-40 C-156,-30 -154,30 -122,36Z M122,-40 C156,-30 154,30 122,36Z", c), front: `<path d="M-50,-92 Q-20,-106 18,-104" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="13" stroke-linecap="round"/>` };
  }

  function detail(k, b) {
    if (k.detail === "student") return `<path d="M0,-392 V-216" stroke="${k.topShade}" stroke-width="6"/><path d="M-34,-400 L0,-362 L34,-400" fill="none" stroke="${INK}" stroke-width="6"/><rect x="22" y="-338" width="40" height="38" rx="5" fill="${k.topShade}" stroke="${INK}" stroke-width="4"/><path d="M32,-346 v18" stroke="#f4772a" stroke-width="7" stroke-linecap="round"/>`;
    if (k.detail === "jacket") return shape("M-32,-404 L0,-346 L32,-404 Q0,-394 -32,-404Z", "#ffffff", 5) + `<path d="M0,-346 V-194" stroke="${INK}" stroke-width="6"/><path d="M-64,-340 H-32 M32,-340 H64" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>`;
    if (k.detail === "collar") return shape("M-48,-402 L0,-352 L48,-402 Q0,-392 -48,-402Z", "#ffffff", 6) + `<path d="M0,-352 V-210" stroke="${k.topShade}" stroke-width="5"/><circle cx="0" cy="-326" r="6" fill="#fff"/><circle cx="0" cy="-290" r="6" fill="#fff"/>`;
    if (k.detail === "chain") return shape("M-40,-404 L0,-330 L40,-404 Q0,-392 -40,-404Z", k.skin, 6) + `<path d="M-42,-398 Q0,-262 42,-398" fill="none" stroke="${INK}" stroke-width="16"/><path d="M-42,-398 Q0,-262 42,-398" fill="none" stroke="#ffd23f" stroke-width="8"/><circle cy="-322" r="15" fill="#ffd23f" stroke="${INK}" stroke-width="5"/><path d="M0,-296 V-216" stroke="${k.topShade}" stroke-width="6"/>`;
    if (k.detail === "flowers") return [[-46, -340], [36, -352], [-8, -292], [54, -278], [-56, -254], [18, -236]].map(([x, y]) => `<g transform="translate(${x},${y})"><circle r="13" fill="#ffe08a"/><circle r="5" fill="#f4772a"/></g>`).join("");
    if (k.detail === "krama") return shape(`M-62,-406 Q0,-366 62,-406 L70,-374 Q0,-326 -70,-374Z`, "#d63c3c", 6) + shape("M30,-362 L66,-374 L78,-268 L44,-262Z", "#d63c3c", 6) + `<path d="M-52,-384 Q0,-344 52,-384 M42,-338 l30,-8 M46,-304 l30,-6" fill="none" stroke="#fff" stroke-width="7" stroke-dasharray="11 10"/>`;
    return "";
  }

  function characterSVG(k) {
    const h = hair(k), b = k.belly, limb = (n, x, y, up, low, c, hand) =>
      `<g transform="translate(${x},${y})"><g data-j="${n}1">${line(`M0,0 V${up}`, 40, c)}<path d="M11,4 V${up - 4}" stroke="#000" stroke-opacity=".1" stroke-width="16" stroke-linecap="round"/><g transform="translate(0,${up})"><g data-j="${n}2">${line(`M0,0 V${low}`, 36, hand ? k.skin : c)}<path d="M10,4 V${low - 6}" stroke="#000" stroke-opacity=".1" stroke-width="14" stroke-linecap="round"/>${hand ?
        `<circle cy="${low + 14}" r="27" fill="${k.skin}" stroke="${INK}" stroke-width="7"/><path d="M-8,${low + 26} v9 M7,${low + 26} v9" stroke="${INK}" stroke-width="4" stroke-linecap="round"/><g data-j="${n}finger" display="none">${line(`M0,${low + 34} V${low + 62}`, 13, k.skin)}</g><g data-j="${n}hold" transform="translate(0,${low + 16})"></g>` :
        shape(`M-26,${low} h50 q30,4 30,32 h-80Z`, k.shoe)}</g></g></g></g>`;
    const torso = `M-74,-398 Q0,-420 74,-398 Q${92 + b},-300 ${84 + b},-196 Q0,-172 ${-84 - b},-196 Q${-92 - b},-300 -74,-398Z`;
    return `<ellipse data-j="shadow" cx="0" cy="8" rx="130" ry="20" fill="#000" opacity=".2"/>
<g data-j="body">
  ${limb("legL", -40, -200, 88, 84, k.skirt ? k.skin : k.bottom)}${limb("legR", 40, -200, 88, 84, k.skirt ? k.skin : k.bottom)}
  <g data-j="torso">
    <g transform="translate(0,-505)"><g data-j="hairBack">${h.back}</g></g>
    ${k.skirt ? shape(`M${-82 - b},-216 L${-104 - b},-66 Q0,-46 ${104 + b},-66 L${82 + b},-216Z`, k.bottom) + `<path d="M${-98 - b},-98 Q0,-78 ${98 + b},-98" fill="none" stroke="#ffd45e" stroke-width="9"/>` : shape(`M${-82 - b},-222 L${-72 - b},-158 L0,-150 L${72 + b},-158 L${82 + b},-222Z`, k.bottom)}
    ${shape(torso, k.top)}<path d="M72,-396 Q${89 + b},-300 ${81 + b},-198 Q60,-186 ${42 + b},-184 Q${64 + b},-290 38,-405Z M-66,-401 Q0,-352 66,-401 Q0,-418 -66,-401Z" fill="#000" opacity=".12"/>${detail(k, b)}
    <g transform="translate(0,-398)"><g data-j="head">
      <g transform="translate(0,-107)">
        <circle cx="-124" cy="14" r="25" fill="${k.skin}" stroke="${INK}" stroke-width="7"/><circle cx="124" cy="14" r="25" fill="${k.skin}" stroke="${INK}" stroke-width="7"/>
        <path d="M-122,-10 C-122,-150 122,-150 122,-10 C122,92 66,122 0,122 C-66,122 -122,92 -122,-10Z" fill="${k.skin}" stroke="${INK}" stroke-width="7"/>
        <path d="M119,-20 C121,90 64,119 0,119 C60,104 94,56 92,-40Z" fill="#000" opacity=".09"/>
        <ellipse cx="-78" cy="50" rx="21" ry="13" fill="#ff6b5e" opacity=".32"/><ellipse cx="78" cy="50" rx="21" ry="13" fill="#ff6b5e" opacity=".32"/>
        ${k.lines ? `<path d="M-100,30 l-10,10 M-98,16 l-14,2 M100,30 l10,10 M98,16 l14,2 M-58,56 q-8,14 0,26 M58,56 q8,14 0,26" stroke="${INK}" stroke-opacity=".5" stroke-width="4" fill="none" stroke-linecap="round"/>` : ""}
        <g data-j="face"></g>${k.glasses ? `<g fill="#fff" fill-opacity=".18" stroke="${INK}" stroke-width="6"><circle cx="-48" cy="-4" r="40"/><circle cx="48" cy="-4" r="40"/><path d="M-8,-4 H8 M-88,-8 L-120,-16 M88,-8 L120,-16" fill="none"/></g>` : ""}${h.front}<g data-j="brows"></g><g data-j="fx"></g>
      </g></g></g>
    ${limb("armL", -80, -368, 88, 74, k.top, true)}${limb("armR", 80, -368, 88, 74, k.top, true)}
  </g>
</g>`;
  }

  const fx1 = n => Math.round(n * 100) / 100;

  function drawFace(j, f, open, look, blink, t) {
    const eye = f.eye * blink, lx = look * 11;
    let s = "";
    for (const x of [-48, 48]) {
      const cx = x + look * 5;
      if (eye < .13) s += `<path d="M${cx - 27},-2 Q${cx},${f.smile > 0 ? -24 : 16} ${cx + 27},-2" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
      else s += `<ellipse cx="${cx}" cy="-4" rx="${fx1(29 + Math.max(0, eye - 1) * 12)}" ry="${fx1(35 * eye)}" fill="#fff" stroke="${INK}" stroke-width="6"/><ellipse cx="${fx1(cx + lx)}" cy="-2" rx="${fx1(13 * f.pupil)}" ry="${fx1(Math.min(15 * f.pupil, 31 * eye))}" fill="${INK}"/>${eye > .5 ? `<circle cx="${fx1(cx + lx + 5 * f.pupil)}" cy="${fx1(-2 - 6 * f.pupil)}" r="${fx1(4.5 * f.pupil)}" fill="#fff"/>` : ""}`;
    }
    const w = 38 - 8 * Math.max(0, open - .5) + 8 * Math.max(0, f.smile), mx = look * 7, c = f.smile * 17;
    s += `<path d="M${mx - 5},26 q${6 + look * 4},8 0,12" fill="none" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`;
    if (open < .07) s += `<path d="M${fx1(mx - w)},${fx1(66 - c * .5)} Q${mx},${fx1(66 + c * 1.5)} ${fx1(mx + w)},${fx1(66 - c * .5)}" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`;
    else {
      const y = 62 - c * .5, low = y + 20 + open * 62, up = y + c * .4 - (f.smile < 0 ? 10 + open * 14 : 0);
      s += `<path d="M${fx1(mx - w)},${fx1(y)} Q${mx},${fx1(up)} ${fx1(mx + w)},${fx1(y)} Q${fx1(mx + w * .8)},${fx1(low)} ${mx},${fx1(low)} Q${fx1(mx - w * .8)},${fx1(low)} ${fx1(mx - w)},${fx1(y)}Z" fill="#7b1f2b" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`;
      if (open > .3) s += `<ellipse cx="${mx}" cy="${fx1(low - 9)}" rx="${fx1(w * .45)}" ry="${fx1(6 + open * 4)}" fill="#f0717c"/><path d="M${fx1(mx - w * .62)},${fx1((y + up) / 2 + 7)} H${fx1(mx + w * .62)}" stroke="#fff" stroke-width="9" stroke-linecap="round"/>`;
    }
    j.face.innerHTML = s;
    const by = -58 + f.browY;
    j.brows.innerHTML = [-1, 1].map(d => `<path d="M${-27},0 Q0,-9 27,0" transform="translate(${fx1(d * 50 + look * 5)},${fx1(by)}) rotate(${fx1(d * f.brow)})" fill="none" stroke="${INK}" stroke-width="11" stroke-linecap="round"/>`).join("");
    let e = "";
    if (f.tears) for (const x of [-52, 52]) for (let i = 0; i < 3; i++) { const p = (t * 1.6 + i / 3) % 1; e += `<ellipse cx="${x + Math.sign(x) * p * 14}" cy="${fx1(14 + p * 100)}" rx="9" ry="13" fill="#6fd0ff" stroke="#2b7fb8" stroke-width="3" opacity="${fx1(1 - p * .6)}"/>`; }
    if (f.sweat) { const p = (t * .8) % 1; e += `<path d="M104,${fx1(-70 + p * 60)} q-14,24 0,28 q14,-4 0,-28Z" fill="#8fdcff" stroke="#2b7fb8" stroke-width="4" opacity="${fx1(1 - p * .8)}"/>`; }
    j.fx.innerHTML = e;
  }

  let seed = 0;
  class Actor {
    constructor(film, look, o) {
      const k = typeof look === "string" ? LOOKS[look] : look;
      if (!k) throw new Error("Unknown look: " + look);
      this.film = film; this.seed = ++seed; this.el = g(characterSVG(k));
      this.j = {}; this.el.querySelectorAll("[data-j]").forEach(n => this.j[n.dataset.j] = n);
      this.c = {}; const base = { x: 540, y: 1450, scale: 1, flip: 1, look: 0, lean: 0, nod: 0, jump: 0, squash: 0, shake: 0, walk: 0, Ls: 10, Le: 8, Rs: 10, Re: 8, pose: "rest", face: "normal", ...o };
      for (const n in base) this.c[n] = new Channel(base[n]);
      if (o.pose) for (const n of ["Ls", "Le", "Rs", "Re"]) this.c[n].start = POSES[o.pose][n];
      this.talks = []; this.phase = [];
    }
    set(t, d, values, e) { for (const n in values) { if (!this.c[n]) throw new Error("Unknown channel: " + n); this.c[n].to(t, d, values[n], e); } return this; }
    pose(t, name, d = .28) {
      const p = POSES[name]; if (!p) throw new Error("Unknown pose: " + name);
      this.c.pose.to(t, 0, name); return this.set(t, d, { Ls: p.Ls, Le: p.Le, Rs: p.Rs, Re: p.Re }, "back");
    }
    face(t, name) { if (!FACES[name]) throw new Error("Unknown face: " + name); this.c.face.to(t, 0, name); return this; }
    look(t, v, d = .15) { return this.set(t, d, { look: v }, "out"); }
    turn(t, dir) { this.c.flip.to(t, 0, dir); return this; }
    walk(t, d, x) { this.phase.push([t, t + d]); return this.set(t, d, { x }, "linear").set(t, .15, { walk: 1 }).set(t + d - .15, .15, { walk: 0 }); }
    jump(t, h = 90, d = .42) { return this.set(t, .1, { squash: .16 }, "out").set(t + .1, d / 2, { jump: h, squash: -.08 }, "out").set(t + .1 + d / 2, d / 2, { jump: 0 }, "in").set(t + .1 + d, .07, { squash: .14 }, "out").set(t + .17 + d, .16, { squash: 0 }, "back"); }
    shake(t, d, amount = 1) { return this.set(t, .05, { shake: amount }).set(t + d, .12, { shake: 0 }); }
    take(t, face = "shock") { return this.face(t, face).jump(t, 70, .34); }           // cartoon surprise
    talk(from, to) { this.talks.push([from, to]); return this; }                        // moves the mouth with the voice
    hold(svg, hand = "R") { this.j["arm" + hand + "hold"].innerHTML = svg; return this; }
    draw(t) {
      const v = {}; for (const n in this.c) v[n] = this.c[n].at(t);
      const j = this.j, f = FACES[v.face], rot = (n, a) => j[n].setAttribute("transform", `rotate(${fx1(a)})`);
      const speaking = this.talks.some(([a, b]) => t >= a && t < b), loud = speaking ? this.film.loudness(t) : 0;
      const s = Math.sin(t * 13), idle = Math.sin(t * 2.4 + this.seed), w = v.walk, tremble = v.shake * Math.sin(t * 75) * 7;
      const y = v.y - v.jump - w * Math.abs(s) * 15;
      const sq = v.squash + idle * .007 - loud * .018;
      this.el.setAttribute("transform", `translate(${fx1(v.x + tremble)},${fx1(v.y)}) scale(${fx1(v.scale * v.flip * 100) / 100},${fx1(v.scale * 100) / 100})`);
      j.shadow.setAttribute("rx", fx1(130 * (1 - Math.min(.5, v.jump / 400))));
      j.body.setAttribute("transform", `translate(0,${fx1((y - v.y) / v.scale)}) scale(${fx1((1 + sq * .7) * 1000) / 1000},${fx1((1 - sq) * 1000) / 1000})`);
      j.torso.setAttribute("transform", `rotate(${fx1(v.lean + w * 4 + idle * .5)},0,-200)`);
      rot("head", v.nod + idle * 1.4 + loud * 5 * Math.sin(t * 9) - w * 3);
      j.hairBack.setAttribute("transform", `translate(0,0) rotate(${fx1(v.nod * .6 + idle * 2 + w * s * 3)})`);
      rot("legL1", w * s * 34); rot("legL2", w * Math.max(0, -s) * 42); rot("legR1", -w * s * 34); rot("legR2", w * Math.max(0, s) * 42);
      j.armRfinger.setAttribute("display", v.pose === "point" || v.pose === "scold" ? "inline" : "none");
      const p = POSES[v.pose], wv = p.wave ? Math.sin(t * 14) * 22 : 0, wag = p.wag ? Math.sin(t * 16) * 16 : 0, g2 = loud * 9 * Math.sin(t * 7);
      rot("armL1", v.Ls + w * s * 32 + g2); rot("armL2", v.Le + w * 18);
      rot("armR1", -v.Rs + w * s * 32 - g2); rot("armR2", -v.Re - wv - wag - w * 18);
      const n = Math.floor((t + this.seed * .9) / 2.6), into = (t + this.seed * .9) - n * 2.6 - hash(n + this.seed * 31) * 1.8;
      const blink = into > 0 && into < .13 ? 0 : 1;
      drawFace(j, f, speaking ? Math.max(loud, 0) : f.open, v.look, blink, t);
    }
  }

  // ---------- props: any SVG that moves ----------
  class Prop {
    constructor(svg, o) { this.el = g(svg); this.c = {}; const b = { x: 0, y: 0, scale: 1, sx: 1, rotate: 0, alpha: 1, ...o }; this.loop = o.loop; delete b.loop; for (const n in b) this.c[n] = new Channel(b[n]); }
    set(t, d, values, e) { for (const n in values) { if (!this.c[n]) throw new Error("Unknown channel: " + n); this.c[n].to(t, d, values[n], e); } return this; }
    pop(t, d = .3) { this.c.scale.start = 0; return this.set(t, d, { scale: 1 }, "back"); }
    draw(t) {
      const v = {}; for (const n in this.c) v[n] = this.c[n].at(t);
      if (this.loop) { const l = this.loop(t); for (const n in l) v[n] += l[n]; }
      this.el.setAttribute("transform", `translate(${fx1(v.x)},${fx1(v.y)}) rotate(${fx1(v.rotate)}) scale(${fx1(v.scale * v.sx * 100) / 100},${fx1(v.scale * 100) / 100})`);
      this.el.setAttribute("opacity", fx1(Math.max(0, Math.min(1, v.alpha))));
    }
  }

  const g = html => { const e = document.createElementNS("http://www.w3.org/2000/svg", "g"); e.innerHTML = html; return e; };

  // ---------- scenes with a camera ----------
  class Scene {
    constructor(film, from, to) {
      this.film = film; this.from = from; this.to = to; this.items = []; this.layers = {};
      this.el = g(""); film.svg.appendChild(this.el);
      this.cam = { x: new Channel(540), y: new Channel(960), zoom: new Channel(1), shake: new Channel(0) };
    }
    // depth 0 = stays still (sky), 1 = moves with the characters, above 1 = in front of them
    layer(depth) { if (!this.layers[depth]) { const e = g(""); e.dataset.depth = depth; this.layers[depth] = e; Object.values(this.layers).sort((a, b) => a.dataset.depth - b.dataset.depth).forEach(n => this.el.appendChild(n)); } return this.layers[depth]; }
    actor(look, o = {}) { const a = new Actor(this.film, look, o); this.layer(1).appendChild(a.el); this.items.push(a); return a; }
    prop(svg, o = {}, depth = 1) { const p = new Prop(svg, o); this.layer(depth).appendChild(p.el); this.items.push(p); return p; }
    camera(t, d, o, e = "inOut") { for (const n in o) { if (!this.cam[n]) throw new Error("Unknown camera value: " + n); this.cam[n].to(t, d, o[n], e); } return this; }
    // Hard cut to a new view, then a slow push in. Two or more shots in a scene keep it lively.
    shot(t, x, y, zoom, drift = .07, d = 4) { return this.camera(t, 0, { x, y, zoom }).camera(t + .001, d, { zoom: zoom + drift }, "linear"); }
    bump(t, amount = 1, d = .35) { return this.camera(t, .02, { shake: amount }).camera(t + .03, d, { shake: 0 }, "out"); }
    draw(t) {
      const on = t >= this.from && t < this.to; this.el.setAttribute("display", on ? "inline" : "none"); if (!on) return;
      const z = this.cam.zoom.at(t), sh = this.cam.shake.at(t), x = this.cam.x.at(t) + Math.sin(t * 91) * 20 * sh, y = this.cam.y.at(t) + Math.sin(t * 77 + 1) * 16 * sh;
      for (const d in this.layers) { const k = 1 + (z - 1) * d, cx = 540 + (x - 540) * d, cy = 960 + (y - 960) * d; this.layers[d].setAttribute("transform", `translate(540,960) scale(${fx1(k * 1000) / 1000}) translate(${fx1(-cx)},${fx1(-cy)})`); }
      this.items.forEach(i => i.draw(t));
    }
  }

  // ---------- backgrounds (wider than the screen, so the camera can move) ----------
  const palm = (x, y, s = 1) => `<g transform="translate(${x},${y}) scale(${s})">${shape("M-14,0 Q-24,-230 -4,-430 L18,-430 Q12,-220 20,0Z", "#a56b3c")}${[-160, -125, -90, -55, -20, 15, -195].map(a => `<g transform="translate(6,-430) rotate(${a})">${shape("M0,0 Q90,-60 190,14 Q90,6 0,18Z", "#2f9d54")}</g>`).join("")}</g>`;
  const cloud = `<path d="M-120,30 a46,46 0 0 1 20,-88 a70,70 0 0 1 130,-14 a52,52 0 0 1 84,102Z" fill="#fff"/>`;
  const house = (x, c, roof) => `<g transform="translate(${x},1240)">${shape("M-180,0 V-430 H180 V0Z", c)}${shape("M-216,-420 L-150,-540 H150 L216,-420Z", roof)}${shape("M-60,0 V-170 H50 V0Z", "#7a4a2c")}${shape("M-150,-360 h110 v110 h-110Z M44,-360 h110 v110 h-110Z", "#a9e1f5")}<path d="M-95,-360 v110 M99,-360 v110" stroke="${INK}" stroke-width="6"/>${shape("M-190,-210 H190 V-186 H-190Z", "#fff")}</g>`;
  const BG = {
    street(s, o = {}) {
      const night = o.night;
      s.prop(`<rect x="-600" y="-400" width="2280" height="1800" fill="${o.sky || (night ? "#1b2350" : "#7fd3f7")}"/><rect x="-600" y="700" width="2280" height="700" fill="#fff" opacity="${night ? .06 : .28}"/><circle cx="850" cy="330" r="150" fill="${night ? "#fff3c4" : "#fff"}" opacity=".18"/><circle cx="850" cy="330" r="95" fill="${night ? "#fff3c4" : "#ffe27a"}"/>${night ? Array.from({ length: 40 }, (_, i) => `<circle cx="${hash(i) * 1200 - 60}" cy="${hash(i + 50) * 800}" r="${2 + hash(i + 90) * 4}" fill="#fff"/>`).join("") : ""}`, {}, 0);
      if (!night) { s.prop(cloud, { x: 200, y: 420, loop: t => ({ x: t * 16 }) }, .2); s.prop(cloud, { x: 760, y: 610, scale: .7, loop: t => ({ x: t * 10 }) }, .2); }
      s.prop(`<path d="M-700,1250 Q-200,1000 300,1140 Q800,980 1800,1250Z" fill="${night ? "#24406b" : "#8fd18a"}"/>`, {}, .35);
      s.prop(`<path d="M-700,560 Q-60,680 540,590 T1800,570 M-700,610 Q-60,735 540,640 T1800,620" fill="none" stroke="${INK}" stroke-opacity=".55" stroke-width="5"/>${shape("M528,1240 V540 H550 V1240Z", "#8d8a92", 6)}${shape("M476,582 h126 v16 h-126Z", "#8d8a92", 5)}`, {}, .6);
      s.prop(palm(20, 1250, 1.1) + palm(1010, 1250, .95) + house(300, "#ffd9a0", "#2c6fb5") + house(770, "#f7a6a0", "#8a4b8f"), {}, .7);
      s.prop(`<rect x="-900" y="1236" width="2900" height="1400" fill="${night ? "#6a5a78" : "#f2c078"}"/><path d="M-900,1236 H2000" stroke="${INK}" stroke-width="7"/>${Array.from({ length: 34 }, (_, i) => `<ellipse cx="${hash(i + 7) * 2200 - 560}" cy="${1290 + hash(i + 70) * 640}" rx="${14 + hash(i + 9) * 34}" ry="${6 + hash(i + 9) * 9}" fill="${night ? "#584a66" : "#d99c55"}"/>`).join("")}`, {}, 1);
      s.prop([-260, 120, 480, 610, 960, 1290].map((x, i) => `<g transform="translate(${x},1262) scale(${.8 + hash(i) * .4})">${shape("M-60,0 Q-70,-50 -34,-52 Q-20,-88 8,-66 Q48,-82 50,-42 Q76,-26 62,0Z", night ? "#2b5a50" : "#3fae62", 6)}${[[-30, -30], [8, -46], [36, -22]].map(([a, b]) => `<circle cx="${a}" cy="${b}" r="8" fill="${i % 2 ? "#ff7eb6" : "#ffe14d"}"/>`).join("")}</g>`).join(""), {}, .92);
      if (night) s.prop(`<rect x="-900" y="-600" width="2900" height="3200" fill="#101a4a" opacity=".22"/>`, {}, 1.3);
    },
    room(s, o = {}) {
      const wall = o.wall || "#ffe1b3", night = o.night;
      s.prop(`<rect x="-900" y="-600" width="2900" height="1900" fill="${wall}"/>${Array.from({ length: 15 }, (_, i) => `<path d="M${-800 + i * 190},-600 V1240" stroke="#000" stroke-opacity=".05" stroke-width="46"/>`).join("")}`, {}, .8);
      s.prop(`<g transform="translate(270,620)">${shape("M-160,-190 h320 v380 h-320Z", night ? "#1b2350" : "#8fdcff", 10)}${night ? '<circle cx="70" cy="-90" r="40" fill="#fff3c4"/>' : `<g transform="translate(20,-40) scale(.7)">${cloud}</g>`}<path d="M0,-190 v380 M-160,0 h320" stroke="#fff" stroke-width="16"/>${shape("M-186,190 h372 v30 h-372Z", "#a56b3c")}</g><g transform="translate(790,560)">${shape("M-90,-110 h180 v220 h-180Z", "#062175")}<path d="M-50,30 L0,-50 L50,30Z" fill="#f4772a"/></g>`, {}, .8);
      s.prop(`<rect x="-900" y="1236" width="2900" height="1400" fill="#c98a55"/><path d="M-900,1236 H2000" stroke="${INK}" stroke-width="7"/><rect x="-900" y="1196" width="2900" height="38" fill="#a56b3c" stroke="${INK}" stroke-width="7"/>${Array.from({ length: 6 }, (_, i) => `<path d="M-900,${1300 + i * i * 22 + i * 50} H2000" stroke="#a96f3f" stroke-width="5"/>`).join("")}`, {}, 1);
      if (night) s.prop(`<rect x="-900" y="-600" width="2900" height="3200" fill="#0c1445" opacity=".38"/>`, {}, 1.3);
    }
  };

  const wheel = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#3a3644" stroke="${INK}" stroke-width="7"/><circle cx="${x}" cy="${y}" r="${r * .45}" fill="#c9ced8" stroke="${INK}" stroke-width="5"/>`;
  const PROPS = {
    // Faces left. Its wheels stand on y = 0.
    tuktuk: `${shape("M-150,-250 Q40,-300 260,-250 L250,-222 H-140Z", "#d63c3c")}<path d="M-120,-222 V-120 M50,-222 V-120 M236,-222 V-80" stroke="${INK}" stroke-width="10"/>${shape("M-40,-150 h290 v100 h-290Z", "#2f9c8f")}${shape("M60,-190 h170 v60 h-170Z", "#ffd45e")}${shape("M-250,-140 Q-200,-160 -150,-120 L-60,-112 L-40,-54 H-210Z", "#2c6fb5")}<path d="M-236,-140 L-262,-196 L-222,-206" fill="none" stroke="${INK}" stroke-width="11" stroke-linecap="round"/><circle cx="-256" cy="-150" r="16" fill="#fff3c4" stroke="${INK}" stroke-width="5"/>${wheel(-226, -40, 40)}${wheel(-60, -40, 40)}${wheel(180, -44, 44)}`,
    bed: `${shape("M-230,-150 h36 v150 h-36Z M200,-110 h32 v110 h-32Z", "#8a552c")}${shape("M-200,-90 h406 v62 h-406Z", "#fff")}${shape("M-60,-104 Q80,-124 206,-100 V-34 H-60Z", "#2c6fb5")}${shape("M-190,-128 q56,-20 108,0 v38 h-108Z", "#ffe9a8")}`,
    bowl: `${shape("M-62,-40 Q0,-128 62,-40Z", "#fff")}${shape("M-80,-42 H80 Q66,36 0,36 Q-66,36 -80,-42Z", "#2c6fb5")}<path d="M-60,-12 Q0,10 60,-12" fill="none" stroke="#fff" stroke-width="7"/>`,
    rooster: `${shape("M-30,-10 v46 M20,-10 v46", "none", 9)}${shape("M60,-60 Q130,-150 150,-60 Q140,-20 60,-20Z", "#1f7a5a")}${shape("M-70,-60 Q-60,10 20,6 Q90,0 74,-70 Q30,-40 -14,-80 L-20,-150 Q-60,-190 -90,-150 L-118,-130 L-88,-122Z", "#e8542f")}${shape("M-84,-160 q-8,-34 12,-24 q6,-28 24,-10 q20,-10 14,20Z", "#d6202f", 5)}<circle cx="-68" cy="-146" r="7" fill="${INK}"/>${shape("M-118,-134 l-34,8 l32,10Z", "#ffc93c", 5)}`,
    speaker: `${shape("M-80,-250 h160 v250 h-160Z", "#3a3644")}<circle cy="-180" r="34" fill="#777" stroke="${INK}" stroke-width="7"/><circle cy="-78" r="56" fill="#777" stroke="${INK}" stroke-width="7"/><circle cy="-78" r="20" fill="${INK}"/>`,
    suitcase: `${shape("M-34,-190 v-50 h68 v50", "none", 12)}${shape("M-85,-190 h170 v176 h-170Z", "#2f8fd0")}<path d="M-45,-190 v176 M45,-190 v176" stroke="${INK}" stroke-width="5"/><circle cx="-60" cy="-6" r="14" fill="${INK}"/><circle cx="60" cy="-6" r="14" fill="${INK}"/>`,
    phone: `<g transform="translate(0,-16)">${shape("M-26,-48 h52 v96 h-52Z", "#111827")}<rect x="-19" y="-38" width="38" height="72" fill="#8fdcff"/></g>`,
    burst: `<path d="${Array.from({ length: 24 }, (_, i) => { const a = i * Math.PI / 12, r = i % 2 ? 120 : 190; return (i ? "L" : "M") + fx1(Math.cos(a) * r * 1.5) + "," + fx1(Math.sin(a) * r); }).join("")}Z" fill="#ffe14d" stroke="${INK}" stroke-width="9" stroke-linejoin="round"/>`,
    note: `<path d="M-14,20 V-60 L40,-76 V4" fill="none" stroke="${INK}" stroke-width="10"/><ellipse cx="-28" cy="22" rx="20" ry="14" fill="${INK}"/><ellipse cx="26" cy="6" rx="20" ry="14" fill="${INK}"/>`,
    noodles: `${shape("M-54,-48 h108 l-16,74 h-76Z", "#ef4444", 7)}<rect x="-46" y="-22" width="92" height="22" fill="#ffe14d" stroke="${INK}" stroke-width="4"/><path d="M-42,-48 Q-18,-74 0,-52 Q22,-74 42,-48" fill="none" stroke="#facc15" stroke-width="10" stroke-linecap="round"/><line x1="12" y1="-52" x2="64" y2="-112" stroke="${INK}" stroke-width="8" stroke-linecap="round"/><line x1="28" y1="-48" x2="78" y2="-100" stroke="${INK}" stroke-width="8" stroke-linecap="round"/>`,
    coffee: `${shape("M-28,-66 h56 l-10,84 h-36Z", "#ffffff", 6)}${shape("M-23,-38 h46 l-4,34 h-38Z", "#c2410c", 4)}${shape("M-32,-74 h64 v13 h-64Z", "#e2e8f0", 5)}<line x1="8" y1="-74" x2="20" y2="-108" stroke="#16a34a" stroke-width="7" stroke-linecap="round"/>`,
    book: `${shape("M-70,-52 Q-35,-64 0,-46 Q35,-64 70,-52 V44 Q35,32 0,48 Q-35,32 -70,44Z", "#ffffff", 7)}<line x1="0" y1="-46" x2="0" y2="48" stroke="${INK}" stroke-width="6"/><path d="M-54,-26 H-14 M-54,-6 H-14 M-54,14 H-14 M14,-26 H54 M14,-6 H54 M14,14 H54" stroke="#64748b" stroke-width="5" stroke-linecap="round"/>`,
    riceBag: `${shape("M-74,-120 Q0,-142 74,-120 L88,8 Q0,26 -88,8Z", "#f5e6c8", 8)}<path d="M-42,-128 L0,-156 L42,-128" fill="#f5e6c8" stroke="${INK}" stroke-width="7"/><rect x="-46" y="-76" width="92" height="44" rx="8" fill="#dc2626" stroke="${INK}" stroke-width="5"/>`
  };

  // ---------- the film ----------
  class Film {
    constructor(o) {
      this.duration = o.duration; this.mouth = o.mouth || { fps: 30, values: [] };
      this.svg = document.querySelector(o.svg); this.svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      this.words = document.querySelector(o.captions); this.scenes = []; this.caps = [];
    }
    loudness(t) { const i = t * this.mouth.fps, a = Math.floor(i), v = this.mouth.values; return (v[a] || 0) + ((v[a + 1] || 0) - (v[a] || 0)) * (i - a); }
    scene(from, to) { const s = new Scene(this, from, to); this.scenes.push(s); return s; }
    caption(from, to, text, color = "#fff") { const p = document.createElement("p"); p.innerHTML = text; p.style.color = color; this.words.appendChild(p); this.caps.push({ from, to, p }); return this; }
    draw(t) {
      this.scenes.forEach(s => s.draw(t));
      this.caps.forEach(c => { const on = t >= c.from && t < c.to; c.p.style.display = on ? "block" : "none"; if (on) c.p.style.transform = `scale(${fx1((.8 + .2 * ease.back(Math.min(1, (t - c.from) / .18))) * 1000) / 1000})`; });
    }
    // HyperFrames moves this one clock; every picture is worked out from it
    start(id = "main") {
      const film = this, clock = { v: 0, get t() { return this.v; }, set t(v) { this.v = v; film.draw(v); } };
      const tl = gsap.timeline({ paused: true });
      tl.fromTo(clock, { t: 0 }, { t: this.duration, duration: this.duration, ease: "none" }, 0);
      window.__timelines = window.__timelines || {}; window.__timelines[id] = tl; this.draw(0); return tl;
    }
  }
  window.Puppet = { Film, BG, PROPS, LOOKS, FACES, POSES, shape, INK };
})();
