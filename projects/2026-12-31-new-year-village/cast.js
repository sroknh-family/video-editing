// The flat 2D stick people. Each one is a drawing on a card in the 3D world, drawn again for every frame.
// Drawing space: feet at 0,0, head middle about 0,-955. 600 units are 1 metre for a 2.6 m tall card.
import * as THREE from "three";
import { rng } from "./world.js";
const CW = 1140, CH = 1560, INK = "#17131c", EDGE = "#b98470", PI = Math.PI;
export const clamp = (u, a = 0, b = 1) => Math.min(b, Math.max(a, u)), ease = u => { u = clamp(u); return u * u * (3 - 2 * u); }, mix = (a, b, u) => a + (b - a) * u, sin = Math.sin, cos = Math.cos;
const paint = (c, f, w = 13) => { c.fillStyle = f; c.fill(); if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(); } };
const line = (c, col, w, ...p) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); };
const dot = (c, x, y, r, f) => { if (f) c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
const oval = (c, x, y, a, b, r = 0) => { c.beginPath(); c.ellipse(x, y, a, b, r, 0, 7); };
const shape = (c, s) => { const p = new Path2D(s); return { fill: (f, w = 13) => { c.fillStyle = f; c.fill(p); if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(p); } }, clip: () => c.clip(p) }; };
const inside = (c, s, f) => { c.save(); c.clip(new Path2D(s)); f(); c.restore(); };
function checks(c, x, y, w, h, s, a, b) { c.fillStyle = a; c.fillRect(x, y, w, h); c.fillStyle = b; c.globalAlpha = .55; for (let i = x; i < x + w; i += 2 * s) c.fillRect(i, y, s, h); for (let j = y; j < y + h; j += 2 * s) c.fillRect(x, j, w, s); c.globalAlpha = 1; }

// ---------- clothes ----------
const TEE = "M-92,-735 Q-172,-700 -158,-372 Q0,-344 158,-372 Q172,-700 92,-735Z", BLOUSE = "M-92,-735 Q-190,-690 -170,-412 Q0,-378 170,-412 Q190,-690 92,-735Z";
const PANTS = "M-126,-410 L126,-410 L122,-215 L22,-215 L0,-325 L-22,-215 L-122,-215Z", SHORTS = "M-132,-410 L132,-410 L142,-265 L20,-265 L0,-330 L-20,-265 L-142,-265Z", SAMPOT = "M-138,-440 L138,-440 L172,-165 Q0,-138 -172,-165Z";
const pants = col => c => shape(c, PANTS).fill(col), shorts = col => c => shape(c, SHORTS).fill(col);
const sampot = (col, hem = "#ffcf4a", pat) => c => { shape(c, SAMPOT).fill(col); inside(c, SAMPOT, () => { c.fillStyle = hem; c.beginPath(); c.moveTo(-190, -232); c.quadraticCurveTo(0, -204, 190, -232); c.lineTo(190, -196); c.quadraticCurveTo(0, -168, -190, -196); c.fill(); if (pat) for (let i = -3; i <= 3; i++) for (let j = 0; j < 4; j++) { c.save(); c.translate(i * 48 + (j % 2) * 24, -405 + j * 50); c.rotate(PI / 4); c.fillStyle = pat; c.fillRect(-8, -8, 16, 16); c.restore(); } }); };
const top = (path, col, deco) => (c, back) => { shape(c, path).fill(col); inside(c, path, () => { c.fillStyle = "rgba(40,10,60,.13)"; c.beginPath(); c.ellipse(-190, -540, 120, 260, 0, 0, 7); c.fill(); if (deco) deco(c, back); }); c.strokeStyle = INK; c.lineWidth = 13; c.stroke(new Path2D(path)); };
const krama = (a, b) => (c, back) => { const s = "M-112,-742 Q0,-664 112,-742 L122,-690 Q0,-606 -122,-690Z"; inside(c, s, () => checks(c, -130, -760, 260, 170, 13, a, b)); c.strokeStyle = INK; c.lineWidth = 10; c.stroke(new Path2D(s)); if (!back) { const t = "M44,-672 L104,-690 L122,-520 L62,-508Z"; inside(c, t, () => checks(c, 40, -700, 100, 200, 13, a, b)); c.stroke(new Path2D(t)); } };
const flowers = (a, b) => c => [[-92, -640], [30, -655], [112, -575], [-40, -560], [-115, -490], [35, -470], [118, -452]].forEach(([x, y]) => { for (let k = 0; k < 5; k++) dot(c, x + 17 * cos(k * 1.257), y + 17 * sin(k * 1.257), 12, a); dot(c, x, y, 9, b); });
const collar = (c, col = "#fff") => { shape(c, "M-74,-740 L0,-664 L74,-740Z").fill(col, 9); };

// ---------- hair: front(c) is drawn over the face, back(c) covers the head from behind ----------
const CAP = "M-246,30 C-292,-240 -140,-300 0,-298 C140,-300 292,-240 246,30";
const backHair = (col, low = 120) => c => { shape(c, `M-246,20 C-292,-240 -140,-300 0,-298 C140,-300 292,-240 246,20 Q240,${low} 170,${low + 40} Q0,${low + 80} -170,${low + 40} Q-240,${low} -246,20Z`).fill(col); c.strokeStyle = "rgba(255,255,255,.13)"; c.lineWidth = 7; for (let i = -3; i <= 3; i++) { c.beginPath(); c.moveTo(i * 22, -280); c.quadraticCurveTo(i * 66, -120, i * 62, low + 20); c.stroke(); } };
const shine = (c, d) => { c.strokeStyle = "rgba(255,255,255,.28)"; c.lineWidth = 12; c.stroke(new Path2D(d)); };
const HAIR = {
  swoosh: col => ({ front: c => { shape(c, "M-242,10 C-300,-250 -150,-345 40,-318 C220,-330 296,-180 240,14 L214,-70 C190,-128 150,-138 96,-134 C10,-126 -40,-168 -58,-196 C-74,-130 -150,-110 -206,-84Z").fill(col); shape(c, "M-20,-306 Q30,-410 140,-372 Q92,-346 96,-300Z").fill(col); shine(c, "M-150,-232 Q-60,-286 40,-274"); }, back: backHair(col, 60) }),
  spiky: col => ({ front: c => { shape(c, "M-244,20 L-292,-96 L-240,-128 L-272,-232 L-176,-222 L-168,-332 L-72,-274 L-8,-372 L48,-280 L150,-344 L158,-232 L264,-244 L236,-134 L290,-92 L244,20 L212,-72 L150,-120 L92,-84 L30,-132 L-40,-88 L-104,-134 L-160,-88 L-212,-74Z").fill(col); shine(c, "M-130,-222 Q-20,-262 90,-226"); }, back: c => { shape(c, "M-246,40 L-292,-96 L-240,-128 L-272,-232 L-176,-222 L-168,-332 L-72,-274 L-8,-372 L48,-280 L150,-344 L158,-232 L264,-244 L236,-134 L290,-92 L246,40 Q200,150 0,160 Q-200,150 -246,40Z").fill(col); } }),
  bun: (col, pin = "#ffcf4a") => ({ front: c => { oval(c, 0, -318, 98, 84); paint(c, col); line(c, pin, 18, -128, -350, 130, -300); dot(c, 136, -298, 24, "#ff5a7d"); shape(c, "M-242,40 C-300,-240 -140,-292 0,-290 C140,-292 300,-240 242,40 C222,-80 130,-160 0,-178 C-130,-160 -222,-80 -242,40Z").fill(col); shine(c, "M-176,-170 Q-110,-240 -20,-250"); }, back: c => { backHair(col, 60)(c); oval(c, 0, -290, 104, 90); paint(c, col); line(c, pin, 18, -138, -320, 140, -268); } }),
  long: col => ({ behind: c => shape(c, "M-250,-60 Q-330,240 -250,420 Q-120,470 0,430 Q120,470 250,420 Q330,240 250,-60Z").fill(col), front: c => { shape(c, "M-246,70 C-300,-240 -140,-304 0,-302 C140,-304 300,-240 246,70 C236,-40 200,-120 120,-158 C60,-120 -110,-110 -196,-92 C-226,-40 -236,10 -246,70Z").fill(col); shine(c, "M-170,-200 Q-80,-268 40,-262"); }, back: c => { shape(c, "M-250,-20 C-296,-240 -140,-304 0,-302 C140,-304 296,-240 250,-20 Q330,240 250,420 Q0,480 -250,420 Q-330,240 -250,-20Z").fill(col); c.strokeStyle = "rgba(255,255,255,.12)"; c.lineWidth = 7; for (let i = -3; i <= 3; i++) { c.beginPath(); c.moveTo(i * 22, -280); c.quadraticCurveTo(i * 80, 0, i * 62, 410); c.stroke(); } } }),
  slick: col => ({ front: c => { shape(c, "M-244,20 C-296,-220 -190,-352 30,-356 C230,-360 300,-190 242,20 L216,-90 C160,-176 -60,-196 -196,-104Z").fill(col); [0, 1, 2].forEach(i => shine(c, `M${-150 + i * 50},${-190 - i * 16} Q${-20 + i * 40},${-322 - i * 4} ${150 + i * 14},${-250 + i * 14}`)); }, back: backHair(col, 50) }),
  bob: col => ({ behind: c => shape(c, "M-262,-60 Q-300,130 -236,190 L236,190 Q300,130 262,-60Z").fill(col), front: c => { shape(c, "M-250,120 C-300,-240 -140,-300 0,-298 C140,-300 300,-240 250,120 L214,60 L206,-94 Q0,-150 -206,-94 L-214,60Z").fill(col); shine(c, "M-160,-190 Q-60,-250 60,-244"); }, back: backHair(col, 150) }),
  tails: col => ({ behind: c => [-1, 1].forEach(s => { oval(c, s * 306, 60, 62, 128, s * -.3); paint(c, col); dot(c, s * 262, -52, 30, "#ff5a7d"); }), front: c => { shape(c, "M-244,30 C-296,-240 -140,-298 0,-296 C140,-298 296,-240 244,30 C226,-70 150,-140 0,-196 C-150,-140 -226,-70 -244,30Z").fill(col); }, back: backHair(col, 60) }),
  short: col => ({ front: c => { shape(c, "M-242,0 C-290,-240 -140,-304 0,-302 C140,-304 290,-240 242,0 L210,-104 C120,-170 40,-150 -30,-152 C-110,-150 -170,-140 -210,-104Z").fill(col); shine(c, "M-150,-210 Q-60,-262 40,-258"); }, back: backHair(col, 50) }),
  curly: col => ({ front: c => { c.beginPath(); for (let i = 0; i <= 10; i++) { const a = PI + i * PI / 10; c.moveTo(250 * cos(a) + 84, 250 * sin(a) + 0); c.arc(250 * cos(a), 250 * sin(a) * 1.02, 84, 0, 7); } c.strokeStyle = INK; c.lineWidth = 24; c.stroke(); c.fillStyle = col; c.fill(); shape(c, "M-236,-60 C-250,-280 250,-280 236,-60 Q120,-170 0,-150 Q-120,-170 -236,-60Z").fill(col, 0); }, back: c => { HAIR.curly(col).front(c); oval(c, 0, -20, 246, 220); paint(c, col, 0); } }),
};
const mokot = (c, back) => {                              // gold dance crown
  const g = c.createLinearGradient(-200, 0, 200, 0); g.addColorStop(0, "#e79a1f"); g.addColorStop(.45, "#ffe27a"); g.addColorStop(1, "#e79a1f");
  shape(c, "M-26,-470 L0,-562 L26,-470 L58,-390 L104,-300 L-104,-300 L-58,-390Z").fill(g, 11); [-452, -404, -350].forEach((y, i) => line(c, "#c4303d", 11, -(28 + i * 19), y, 28 + i * 19, y)); shape(c, "M-256,-90 Q-268,-330 0,-338 Q268,-330 256,-90 Q200,-186 0,-196 Q-200,-186 -256,-90Z").fill(g, 11);
  for (let i = -4; i <= 4; i++) { const x = i * 50, y = -262 + i * i * 6; dot(c, x, y, 13, i % 2 ? "#e2437c" : "#2f9e8a"); } if (!back) [-1, 1].forEach(s => { shape(c, `M${s * 236},-110 Q${s * 340},-60 ${s * 300},70 Q${s * 262},60 ${s * 240},10Z`).fill(g, 9); dot(c, s * 252, 118, 22, "#ff8fb8"); });
};

const S = "#fff5e8";
export const LOOKS = {
  songha: { skin: S, hair: HAIR.swoosh("#241d33"), low: pants("#2b3558"), top: top(TEE, "#f57a2a", (c, b) => { c.fillStyle = "rgba(255,255,255,.95)"; if (!b) { oval(c, -52, -545, 40, 40); c.fill(); c.fillStyle = "#f57a2a"; c.font = "700 58px KBat, Latin"; c.textAlign = "center"; c.fillText("ស", -52, -524); } }), over: krama("#fff", "#2f55b8"), shoe: "#fff", brow: 17 },
  hour: { skin: "#fff0dc", hw: 1.16, hh: .9, hair: HAIR.spiky("#2c2230"), low: shorts("#1f9a93"), top: top("M-96,-735 Q-196,-690 -182,-372 Q0,-338 182,-372 Q196,-690 96,-735Z", "#ffd23c", (c, b) => { c.fillStyle = "#e5413a"; c.fillRect(-200, -470, 400, 54); c.fillStyle = "#c22f34"; c.font = "700 150px KKoulen, Latin"; c.textAlign = "center"; c.fillText("27", 0, b ? -520 : -505); }), shoe: "#e5413a", brow: 24, cheeks: 1.3 },
  mae: { skin: "#fff0dc", hair: HAIR.bun("#382a3f"), low: sampot("#7a45c4"), top: top(BLOUSE, "#f0569f", flowers("#fff", "#ffcf4a")), shoe: "#27b0b8", lashes: true, ear: "#ffcf4a", old: .4 },
  grandma: { skin: "#ffeedd", hw: .95, hh: .95, hair: HAIR.bun("#d8d5e0", "#b9763c"), low: sampot("#31507e", "#e9e2cf"), top: top(BLOUSE, "#fbf4e2", c => { c.save(); c.rotate(-.06); checks(c, -40, -760, 92, 420, 15, "#fff", "#d9333c"); c.restore(); }), shoe: "#8a4b2a", old: 1, ear: "#ffcf4a" },
  teacher: { skin: S, hw: .96, hair: HAIR.long("#3a2430"), low: sampot("#24459c", "#ffcf4a", "#5d86e0"), top: top(BLOUSE, "#fffdf6", c => { line(c, "#d5cfe2", 7, 0, -670, 0, -390); [-600, -520, -440].forEach(y => dot(c, 0, y, 9, "#c9a545")); c.fillStyle = "#e9463f"; c.beginPath(); c.moveTo(0, -668); c.lineTo(-44, -700); c.lineTo(-40, -640); c.fill(); c.beginPath(); c.moveTo(0, -668); c.lineTo(44, -700); c.lineTo(40, -640); c.fill(); }), shoe: "#24459c", lashes: true, glasses: true },
  mc: { skin: S, hw: 1.02, hair: HAIR.slick("#1c1826"), low: pants("#191d3d"), top: top(TEE, "#3b43c9", (c, b) => { for (let i = 0; i < 26; i++) dot(c, -150 + (i * 67) % 300, -710 + (i * 97) % 330, 6, "rgba(255,240,170,.9)"); if (!b) { shape(c, "M-60,-740 L0,-520 L60,-740Z").fill("#fff", 8); shape(c, "M0,-690 L-46,-716 L-46,-664Z").fill("#e5413a", 6); shape(c, "M0,-690 L46,-716 L46,-664Z").fill("#e5413a", 6); } }), shoe: "#111", tash: true, brow: 20 },
  kid1: { skin: S, hw: 1.06, hair: HAIR.tails("#2a2030"), low: sampot("#24459c", "#24459c"), top: top(BLOUSE, "#ffffff", c => collar(c)), shoe: "#e5413a", lashes: true, cheeks: 1.4 },
  kid2: { skin: "#fff0dc", hw: 1.08, hair: HAIR.short("#2a2030"), low: shorts("#24459c"), top: top(TEE, "#ffffff", c => { collar(c); c.fillStyle = "#eef3ff"; c.fillRect(44, -600, 72, 82); }), shoe: "#1f9a93", cheeks: 1.4 },
  kid3: { skin: S, hw: 1.05, hair: HAIR.bob("#40262c"), low: sampot("#e2437c", "#ffcf4a"), top: top(TEE, "#8fd8ff", flowers("#fff", "#ffcf4a")), shoe: "#ffcf4a", lashes: true, cheeks: 1.4 },
  drum1: { skin: "#fff0dc", hair: HAIR.short("#2a2030"), low: pants("#b3282d"), top: top(TEE, "#fff7e2", c => checks(c, -180, -470, 360, 74, 15, "#fff", "#d9333c")), shoe: "#6b3d28", band: "#d9333c", brow: 22 },
  drum2: { skin: S, hw: 1.1, hair: HAIR.curly("#2c2230"), low: pants("#1c7f6d"), top: top(TEE, "#fff7e2", c => checks(c, -180, -470, 360, 74, 15, "#fff", "#2f55b8")), shoe: "#6b3d28", band: "#ffcf4a", tash: true },
  mask: { skin: "#ffb7a0", hw: 1.12, hh: 1.02, hair: { front: c => { shape(c, "M-250,-70 Q-230,-330 0,-336 Q230,-330 250,-70 Q0,-190 -250,-70Z").fill("#d9333c"); dot(c, 0, -346, 34, "#ffcf4a"); }, back: c => { oval(c, 0, -30, 250, 240); paint(c, "#d9333c"); } }, low: pants("#f0a92e"), top: top(TEE, "#3aa86d", c => { for (let i = 0; i < 14; i++) dot(c, -140 + (i * 83) % 290, -700 + (i * 71) % 330, 17, "#ffe27a"); }), shoe: "#b3282d", mask: true, cheeks: 2.4, brow: 30 },
};
[["aps1", "#1f9a6d"], ["aps2", "#e9dfc4"], ["aps3", "#c4303d"]].forEach(([n, col]) => LOOKS[n] = { skin: S, hw: .92, hair: { front: mokot, back: c => { oval(c, 0, -20, 236, 236); paint(c, "#2a2030"); mokot(c, true); } }, low: sampot(col, "#ffcf4a", "#ffd86b"), top: top("M-88,-735 Q-150,-700 -128,-430 Q0,-398 128,-430 Q150,-700 88,-735Z", "#f3b93c", c => { for (let i = 0; i < 6; i++) line(c, i % 2 ? "#c4303d" : "#fff0b0", 12, -150, -700 + i * 48, 0, -650 + i * 48, 150, -700 + i * 48); dot(c, 0, -640, 24, "#2f9e8a"); }), shoe: S, lashes: true, bangles: true, cheeks: 1.2 });
{ // people in the crowd
  const r = rng(29), cols = ["#e85a4f", "#3a78d8", "#2f9e6a", "#f2a93b", "#9b5bd0", "#f07aa8", "#38b0c4", "#fff3da", "#5c6b8a", "#8cc152"], hairs = ["#2a2030", "#3a2430", "#4a2c22", "#231c2b", "#5a3a2c"], pick = a => a[Math.floor(r(0, a.length - .001))];
  for (let i = 0; i < 16; i++) { const girl = i % 2 === 0, col = pick(cols), c2 = pick(cols), kind = pick(girl ? ["long", "bun", "bob", "tails"] : ["swoosh", "spiky", "short", "curly", "slick"]), deco = [flowers("#fff", c2), c => { for (let j = 0; j < 4; j++) { c.fillStyle = c2; c.fillRect(-200, -700 + j * 90, 400, 38); } }, c => { for (let j = 0; j < 16; j++) dot(c, -150 + (j * 83) % 310, -710 + (j * 61) % 340, 15, "#fff"); }, null][i % 4]; LOOKS["crowd" + i] = { skin: pick([S, "#ffeedd", "#fff0dc"]), hw: r(.88, 1.16), hh: r(.92, 1.06), hair: HAIR[kind](i === 5 || i === 10 ? "#d8d5e0" : pick(hairs)), low: girl ? sampot(c2, "#ffcf4a") : i % 3 ? pants(pick(["#2b3558", "#5a4636", "#3c3c4c"])) : shorts(c2), top: top(girl ? BLOUSE : TEE, col, deco), shoe: pick(cols), lashes: girl, glasses: i % 7 === 3, tash: !girl && i % 5 === 1, over: i % 6 === 4 ? krama("#fff", "#d9333c") : null, cheeks: 1 }; }
}

// brow angle, brow height, eyes, mouth
const FACES = {
  calm: [0, 0, "open", "smile"], happy: [-.05, -12, "open", "grin"], laugh: [-.1, -22, "arc", "laugh"], joy: [-.1, -26, "arc", "grin"], shock: [-.12, -44, "wide", "o"], cry: [-.42, -8, "cry", "wail"], sad: [-.4, 0, "half", "frown"], angry: [.42, 16, "half", "teeth"], smug: [.1, -4, "half", "smirk"], tired: [-.2, 2, "half", "flat"], worried: [-.34, -14, "open", "wave"], dizzy: [-.2, -10, "spiral", "wave"], star: [-.1, -26, "star", "laugh"], panic: [-.34, -40, "wide", "wail"], flat: [0, 6, "dotty", "flat"], stern: [.3, 10, "open", "flat"], wink: [-.05, -14, "wink", "grin"],
};
const limb = (c, a, b, e, w = 27) => { [[EDGE, w + 8], [INK, w]].forEach(([col, q]) => { c.strokeStyle = col; c.lineWidth = q; c.beginPath(); c.moveTo(...a); c.quadraticCurveTo(...e, ...b); c.stroke(); }); };
const hand = (c, x, y, open, turn, bang) => [[EDGE, 4.5], [INK, 0]].forEach(([col, e]) => { dot(c, x, y, 28 + e, col); if (open) for (let k = -2; k <= 2; k++) { const a = turn - PI / 2 + k * .42; line(c, col, 17 + 2 * e, x, y, x + 58 * cos(a), y + 58 * sin(a)); } if (bang && !e) { c.strokeStyle = "#ffcf4a"; c.lineWidth = 12; c.beginPath(); c.arc(x, y, 40, turn + .6, turn + PI - .6); c.stroke(); } });

function head(c, who, s, t) {
  const hw = who.hw || 1, hh = who.hh || 1, look = s.look || 0, fx = look * 54, fy = (s.lookY || 0) * 34, F = FACES[s.face] || FACES.calm, open = s.open || 0, skin = s.red ? `rgb(255,${Math.round(245 - 150 * s.red)},${Math.round(232 - 150 * s.red)})` : who.skin;
  c.save(); c.translate(s.headX || 0, -955 + (s.headY || 0)); c.rotate((s.tilt || 0) + (open > .1 ? .02 * sin(t * 9) : 0)); c.scale(hw, hh);
  if (s.view === "back") { [-1, 1].forEach(k => { oval(c, k * 238, 22, 38, 52); paint(c, skin); }); oval(c, 0, 0, 246, 246); paint(c, skin); (who.hair.back || (() => {}))(c); if (who.band) line(c, who.band, 40, -246, -90, -120, -120, 120, -120, 246, -90); if (s.over) s.over(c, "back"); c.restore(); return; }
  [-1, 1].forEach(k => { oval(c, k * 238 - look * 14, 22, 38, 52); paint(c, skin); if (who.ear) dot(c, k * 244 - look * 14, 86, 17, who.ear); });
  shape(c, "M0,-245 C215,-245 262,-70 244,60 C225,210 110,246 0,246 C-110,246 -225,210 -244,60 C-262,-70 -215,-245 0,-245Z").fill(skin); inside(c, "M0,-245 C215,-245 262,-70 244,60 C225,210 110,246 0,246 C-110,246 -225,210 -244,60 C-262,-70 -215,-245 0,-245Z", () => { oval(c, -46, -30, 262, 250); c.lineWidth = 60; c.strokeStyle = "rgba(190,100,110,.13)"; c.beginPath(); c.arc(-40, -36, 285, -.2, 2.2); c.stroke(); });
  c.fillStyle = `rgba(255,112,104,${.34 * (who.cheeks || 1)})`; [-1, 1].forEach(k => { oval(c, fx + k * 158, 98 + fy, 40, 26); c.fill(); });
  c.save(); c.translate(fx, fy); const seed = who.seed ?? (who.seed = Math.abs(who.shoe.length * 37 + (who.hw || 1) * 911) % 5), blink = ((t + seed) % 3.7) < .11, E = F[2];
  [-1, 1].forEach(k => {
    const x = k * 90; let kind = E; if (E === "wink") kind = k > 0 ? "arc" : "open"; if (who.mask) kind = "arc";
    if (kind === "arc") { c.strokeStyle = INK; c.lineWidth = 17; c.beginPath(); c.arc(x, 30, 40, PI * 1.08, PI * 1.92); c.stroke(); }
    else if (kind === "cry") { c.strokeStyle = INK; c.lineWidth = 17; c.beginPath(); c.arc(x, -8, 40, PI * .1, PI * .9); c.stroke(); const q = (t * 1.6 + (k > 0 ? .4 : 0)) % 1; c.fillStyle = "#6cc7ff"; c.beginPath(); c.moveTo(x - 20, 36); c.quadraticCurveTo(x - 34, 150, x - 22 + 4 * sin(t * 20), 232); c.lineTo(x + 24 + 4 * sin(t * 17), 232); c.quadraticCurveTo(x + 32, 150, x + 20, 36); c.fill(); c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 7; c.beginPath(); c.moveTo(x, 50 + q * 60); c.lineTo(x, 110 + q * 90); c.stroke(); }
    else if (kind === "spiral") { c.strokeStyle = INK; c.lineWidth = 9; c.beginPath(); for (let i = 0; i < 40; i++) { const a = i * .42 + t * 9 * k, r = i * 1.15; c.lineTo(x + r * cos(a), 8 + r * sin(a)); } c.stroke(); }
    else if (kind === "star") { c.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, r = (i % 2 ? 24 : 54) * (1 + .08 * sin(t * 12)); c.lineTo(x + r * cos(a), 8 + r * sin(a)); } c.closePath(); paint(c, "#ffc933", 9); }
    else if (kind === "dotty") dot(c, x, 10, 15, INK);
    else if (blink) line(c, INK, 15, x - 36, 14, x + 36, 14);
    else { const ry = kind === "wide" ? 62 : kind === "half" ? 40 : 45, rx = kind === "wide" ? 50 : 40; oval(c, x, 10, rx, ry); paint(c, "#fff", 11); const px = x + look * 13, py = 12 + (s.lookY || 0) * 16; c.save(); oval(c, x, 10, rx - 4, ry - 4); c.clip(); dot(c, px, py, kind === "wide" ? 13 : 19, INK); dot(c, px + 7, py - 7, 6, "#fff"); if (kind === "half") { c.fillStyle = skin; c.fillRect(x - 60, -44, 120, 48); } c.restore(); if (kind === "half") line(c, INK, 13, x - 42, 4, x + 42, 4); }
    if (who.lashes && !/arc|cry|spiral|star/.test(kind)) [-.5, .1].forEach(a => line(c, INK, 9, x + k * (32 + a * 10), -20 - a * 14, x + k * (60 + a * 6), -38 - a * 26));
    if (kind !== "star") { const by = -78 + F[1]; c.save(); c.translate(x, by); c.rotate(-F[0] * k); c.strokeStyle = who.old ? mixGrey(who.old) : INK; c.lineWidth = who.brow || 13; c.beginPath(); c.moveTo(-40, 8); c.quadraticCurveTo(0, -14, 40, 8); c.stroke(); c.restore(); }
  });
  if (who.old > .3) { c.strokeStyle = "rgba(90,50,60,.4)"; c.lineWidth = 6; [-1, 1].forEach(k => { c.beginPath(); c.arc(k * 90, 40, 52, .5, 2.6); c.stroke(); }); }
  if (who.glasses) { c.strokeStyle = "#4a2432"; c.lineWidth = 13; [-1, 1].forEach(k => { oval(c, k * 92, 12, 70, 66); c.fillStyle = "rgba(190,225,255,.16)"; c.fill(); c.stroke(); }); line(c, "#4a2432", 12, -22, 8, 22, 8); }
  c.lineWidth = 9; c.strokeStyle = INK; c.beginPath(); c.moveTo(look * 16 - 9, 64); c.quadraticCurveTo(look * 34 + 6, 80, look * 16 - 4, 92); c.stroke(); if (who.mask) { oval(c, 0, 70, 46, 38); paint(c, "#ff5a4a", 10); }
  // mouth
  const M = F[3], my = 146, talk = open > .06, W = "#7a1f33";
  const cave = (w, h, up = 1) => { c.beginPath(); if (up > 0) { c.moveTo(-w, my - 16); c.quadraticCurveTo(0, my + 2, w, my - 16); c.quadraticCurveTo(w * .8, my + h, 0, my + h); c.quadraticCurveTo(-w * .8, my + h, -w, my - 16); } else { c.moveTo(-w, my + h - 18); c.quadraticCurveTo(-w * .8, my - 22, 0, my - 22); c.quadraticCurveTo(w * .8, my - 22, w, my + h - 18); c.quadraticCurveTo(0, my + h - 34, -w, my + h - 18); } c.closePath(); paint(c, W, 11); c.save(); c.clip(); c.fillStyle = "#fff"; if (h > 26) c.fillRect(-w, my - 26, w * 2, up > 0 ? 26 : 20); c.fillStyle = "#ff7d86"; oval(c, 0, my + h, w * .55, h * .42); c.fill(); c.restore(); };
  if (who.mask) cave(112, 74 + 20 * open); else if (M === "laugh") cave(86, 60 + 34 * open); else if (M === "grin") cave(72 + 10 * open, 30 + 48 * open); else if (M === "wail") cave(66 + 8 * open, 44 + 44 * open, -1); else if (M === "o" || (M === "wave" && talk)) { oval(c, 0, my + 14, 24 + 12 * open, 26 + 32 * open); paint(c, W, 11); }
  else if (M === "teeth") { const h = 26 + 46 * open; c.beginPath(); c.roundRect(-62, my - 14, 124, h, 18); paint(c, open > .25 ? W : "#fff", 11); if (open <= .25) { [-30, 0, 30].forEach(x => line(c, INK, 6, x, my - 12, x, my + h - 16)); } else { c.fillStyle = "#fff"; c.fillRect(-52, my - 8, 104, 14); } }
  else if (talk) { oval(c, M === "smirk" ? 18 : 0, my + 4, 44, 9 + 36 * open); paint(c, W, 11); c.save(); c.clip(); c.fillStyle = "#ff7d86"; oval(c, 0, my + 14 + 30 * open, 30, 16); c.fill(); c.restore(); }
  else { c.strokeStyle = INK; c.lineWidth = 13; c.beginPath(); if (M === "smile") { c.moveTo(-50, my - 6); c.quadraticCurveTo(0, my + 34, 50, my - 6); } else if (M === "smirk") { c.moveTo(-34, my + 10); c.quadraticCurveTo(30, my + 22, 58, my - 16); } else if (M === "frown") { c.moveTo(-46, my + 20); c.quadraticCurveTo(0, my - 18, 46, my + 20); } else if (M === "wave") { c.moveTo(-54, my + 6); c.quadraticCurveTo(-28, my - 14, 0, my + 6); c.quadraticCurveTo(28, my + 24, 54, my + 2); } else { c.moveTo(-36, my + 4); c.lineTo(36, my + 4); } c.stroke(); }
  if (who.tash) shape(c, `M0,104 Q-40,84 -96,122 Q-46,136 0,122 Q46,136 96,122 Q40,84 0,104Z`).fill("#2a2030", 5);
  c.restore(); who.hair.front(c); if (who.band) line(c, who.band, 40, -240, -96, -120, -132, 120, -132, 240, -96);
  if (s.sweat) { const q = (t * 1.1) % 1; shape(c, `M${236},${-150 + q * 60} q34,54 0,72 q-34,-18 0,-72Z`).fill("#8fd6ff", 7); }
  if (s.over) s.over(c, "front"); c.restore();
}
const mixGrey = k => k > .8 ? "#a9a2b4" : INK;

export const NO = { L: [-208, -384], R: [208, -384] };
function person(c, who, s, t) {
  const back = s.view === "back", breathe = .010 * sin(t * 3.1 + (who.hw || 1) * 9), sy = 1 - (s.squash || 0) + breathe, sit = s.sit || 0, hop = s.hop || 0;
  c.lineCap = c.lineJoin = "round"; c.translate(0, -hop); c.scale(2 - sy, sy);
  if (!s.noLegs) [-1, 1].forEach(k => {
    let foot = [k * 70, -14], knee = [k * 66, -130], ang = 0;
    if (s.walk != null) { const p = s.walk * 2 * PI + (k > 0 ? PI : 0), lift = Math.max(0, sin(p)) * (s.stride || 1); foot = [k * 58 + cos(p) * 62 * (s.stride || 1) * (s.side || .55), -14 - lift * 86]; knee = [k * 74 + 30 * lift * (s.side || .55), -150 - 46 * lift]; }
    if (hop > 8) { foot[0] += k * hop * .3; foot[1] += 6; } if (sit) { knee = [k * 128, -262]; foot = [k * 118, -14]; } if (s.feet) foot = s.feet(k, foot);
    limb(c, [k * 60, -272], foot, knee); if (s.oneShoe === k) { oval(c, foot[0] + k * 16, foot[1] + 2, 44, 24); paint(c, who.skin, 10); } else { oval(c, foot[0] + k * 22, foot[1], 58, 27, ang); paint(c, who.shoe, 11); }
  });
  c.rotate(s.lean || 0); if (s.behind) s.behind(c); if (!back && who.hair?.behind) { c.save(); c.translate(s.headX || 0, -955 + (s.headY || 0)); c.rotate(s.tilt || 0); c.scale(who.hw || 1, who.hh || 1); who.hair.behind(c); c.restore(); }
  const H = { L: s.L || NO.L, R: s.R || NO.R }, draw = (k, h) => { const sh = [k * 118, -668], [x, y, bend = 1, open = 0, turn = 0] = h, mx = (sh[0] + x) / 2, my = (sh[1] + y) / 2, dx = x - sh[0], dy = y - sh[1], d = Math.hypot(dx, dy) || 1, b = Math.max(24, 330 - d) * .55 * bend; let nx = -dy / d, ny = dx / d; if (nx * k < 0 && Math.abs(nx) > .2) { nx = -nx; ny = -ny; } if (Math.abs(nx) <= .2 && ny < 0) { nx = -nx; ny = -ny; } limb(c, sh, [x, y], s.armsOverHead && y < -950 ? [k * 500, -900] : [mx + nx * b, my + ny * b]); hand(c, x, y, open, turn, who.bangles); };
  const f = s.front || ""; if (!f.includes("L")) draw(-1, H.L); if (!f.includes("R")) draw(1, H.R);
  who.low(c); who.top(c, back); who.over?.(c, back); if (s.mid) s.mid(c);
  if (s.armsOverHead) { head(c, who, s, t); if (f.includes("L")) draw(-1, H.L); if (f.includes("R")) draw(1, H.R); } else { if (f.includes("L")) draw(-1, H.L); if (f.includes("R")) draw(1, H.R); head(c, who, s, t); }
  if (s.hold) s.hold(c, H);
}

// ---------- things to hold, wear or show ----------
export const PROPS = {
  laptop: (c, x, y, k = 1, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); shape(c, "M-130,-10 L-150,-190 Q-150,-204 -136,-204 L136,-204 Q150,-204 150,-190 L130,-10Z").fill("#39415f", 11); shape(c, "M-160,-12 L160,-12 Q170,14 150,16 L-150,16 Q-170,14 -160,-12Z").fill("#aeb7cc", 10); dot(c, 0, -108, 38, "#f57a2a"); c.fillStyle = "#fff"; c.font = "700 54px KBat, Latin"; c.textAlign = "center"; c.fillText("ស", 0, -89); c.restore(); },
  phone: (c, x, y, k = 1, r = 0, lit = "#dff1ff") => { c.save(); c.translate(x, y); c.rotate(r); c.scale(k, k); c.beginPath(); c.roundRect(-44, -84, 88, 160, 16); paint(c, "#22263a", 9); c.beginPath(); c.roundRect(-33, -70, 66, 130, 8); c.fillStyle = lit; c.fill(); c.restore(); },
  mic: (c, x, y, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); shape(c, "M-16,-10 L16,-10 L11,110 L-11,110Z").fill("#2a2738", 9); oval(c, 0, -34, 36, 40); paint(c, "#c9ced8", 10); line(c, "#7d8496", 5, -26, -46, 26, -22); line(c, "#7d8496", 5, -26, -20, 26, -46); c.restore(); },
  stick: (c, x, y, r = 0, len = 560) => { c.save(); c.translate(x, y); c.rotate(r); line(c, INK, 40, 0, 60, 0, -len); line(c, "#c98f4e", 24, 0, 60, 0, -len); c.restore(); },
  corn: (c, x, y, r = 0) => { c.save(); c.translate(x, y); c.rotate(r); line(c, "#d9b77a", 14, 0, 30, 0, 90); oval(c, 0, -40, 34, 86); paint(c, "#ffc933", 10); c.fillStyle = "#e29a1c"; for (let i = 0; i < 12; i++) dot(c, -16 + (i % 3) * 16, -96 + Math.floor(i / 3) * 34, 5); c.restore(); },
  drum: (c, t) => { c.save(); c.translate(0, -470); c.rotate(-.22); shape(c, "M-250,-86 Q0,-130 210,-50 L210,50 Q0,130 -250,86Z").fill("#b5532f", 12); [-160, -60, 60].forEach(x => line(c, "#ffcf4a", 14, x, -100, x, 100)); oval(c, -250, 0, 32, 88); paint(c, "#fff0d2", 12); dot(c, -252, 0, 24, "#5a3324"); c.restore(); line(c, "#d9333c", 22, -110, -560, -60, -740); },
  bag: c => { shape(c, "M-150,-700 Q-240,-690 -226,-420 Q-210,-380 -130,-392Z").fill("#3a78d8", 11); shape(c, "M150,-700 Q240,-690 226,-420 Q210,-380 130,-392Z").fill("#3a78d8", 11); },
  straps: c => { [-1, 1].forEach(k => line(c, INK, 40, k * 84, -728, k * 116, -430)); [-1, 1].forEach(k => line(c, "#3a78d8", 24, k * 84, -728, k * 116, -430)); },
  phones: c => { c.strokeStyle = INK; c.lineWidth = 44; c.beginPath(); c.arc(0, -20, 262, PI * 1.04, PI * 1.96); c.stroke(); c.strokeStyle = "#f2f3f8"; c.lineWidth = 24; c.stroke(); [-1, 1].forEach(k => { oval(c, k * 258, 26, 46, 74); paint(c, "#3b43c9", 12); }); },
  helmet: (c, v) => { shape(c, "M-268,-40 C-290,-330 290,-330 268,-40 Q0,-110 -268,-40Z").fill("#e5413a", 13); shine(c, "M-170,-170 Q-90,-244 30,-248"); if (v !== "back") line(c, INK, 12, -240, -30, -150, 226, 150, 226, 240, -30); c.fillStyle = "#fff"; c.fillRect(-26, -262, 52, 180); },
  bump: (c, t) => { shape(c, "M-62,-262 Q-60,-392 0,-396 Q60,-392 62,-262Z").fill("#ff8f8a", 11); line(c, "#fff", 30, -36, -330, 36, -290); line(c, "#fff", 30, 36, -330, -36, -290); if (typeof t === "number") for (let i = 0; i < 5; i++) { const a = t * 4 + i * 1.257, x = 250 * cos(a), y = -330 + 56 * sin(a); c.beginPath(); for (let j = 0; j < 10; j++) { const b = j * PI / 5, r = j % 2 ? 15 : 36; c.lineTo(x + r * sin(b), y - r * cos(b)); } c.closePath(); paint(c, "#ffd23c", 7); } },
  blindfold: (c, v) => { if (v === "back") return; c.save(); c.beginPath(); c.rect(-250, -44, 500, 104); c.clip(); checks(c, -260, -46, 520, 110, 20, "#fff", "#d9333c"); c.restore(); line(c, INK, 11, -246, -46, 246, -46); line(c, INK, 11, -246, 60, 246, 60); },
  brush: c => { line(c, INK, 26, 20, 150, 190, 190); line(c, "#38b0c4", 14, 20, 150, 190, 190); for (let i = 0; i < 6; i++) dot(c, -40 + i * 18, 160 + 9 * (i % 2), 17, "#fff"); },
};

// ---------- the buffalo pupil ----------
export function buffalo(c, s, t) {
  c.lineCap = c.lineJoin = "round"; const chew = sin(t * 5) * (s.chew ?? 1);
  oval(c, 0, -330, 330, 300); paint(c, "#6d6480"); oval(c, 0, -250, 220, 190); paint(c, "#8a809c", 0); { const p = "M-190,-590 Q0,-500 190,-590 L200,-530 Q0,-436 -200,-530Z"; inside(c, p, () => checks(c, -220, -620, 440, 200, 17, "#fff", "#2f55b8")); c.strokeStyle = INK; c.lineWidth = 11; c.stroke(new Path2D(p)); }
  [-1, 1].forEach(k => { shape(c, `M${k * 210},-420 Q${k * 330},-330 ${k * 250},-196 L${k * 160},-196 Q${k * 190},-300 ${k * 150},-380Z`).fill("#6d6480"); shape(c, `M${k * 150},-206 h${k * 118} q${k * 10},44 ${k * -20},46 h${k * -84}Z`).fill("#332c3c", 11); });
  c.save(); c.translate(0, -840); c.rotate((s.tilt || 0) + .015 * sin(t * 1.6));
  [-1, 1].forEach(k => shape(c, `M${k * 120},-190 Q${k * 330},-250 ${k * 440},-90 Q${k * 480},40 ${k * 400},120 Q${k * 420},-60 ${k * 300},-110 Q${k * 200},-140 ${k * 130},-100Z`).fill("#e8dcc0"));
  [-1, 1].forEach(k => { c.save(); c.translate(k * 210, -40); c.rotate(k * (.3 + .3 * Math.max(0, sin(t * 2.3 + k)) ** 8)); oval(c, k * 80, 0, 96, 44); paint(c, "#6d6480"); oval(c, k * 86, 4, 56, 22); paint(c, "#d79aa6", 0); c.restore(); });
  shape(c, "M0,-230 C170,-230 232,-120 214,20 C204,150 170,260 0,260 C-170,260 -204,150 -214,20 C-232,-120 -170,-230 0,-230Z").fill("#7a7090"); shape(c, "M-60,-226 Q-40,-120 0,-150 Q40,-120 60,-226 Q30,-290 0,-250 Q-30,-290 -60,-226Z").fill("#3a3044", 9);
  c.save(); c.translate(0, 150); c.scale(1 + .015 * chew, 1 - .015 * chew); oval(c, 0, 0, 186, 122); paint(c, "#c9a3ad"); [-1, 1].forEach(k => { oval(c, k * 70, -28, 27, 34, k * .3); c.fillStyle = "#5a3a46"; c.fill(); }); c.strokeStyle = INK; c.lineWidth = 12; c.beginPath(); if (s.open > .1) { oval(c, 0, 58, 64, 14 + 46 * s.open); paint(c, "#7a1f33", 11); } else { c.moveTo(-74 + 8 * chew, 48); c.quadraticCurveTo(10 * chew, 84, 78 + 8 * chew, 44); c.stroke(); } c.restore();
  if (s.grass !== false) { c.strokeStyle = "#4f9a3d"; c.lineWidth = 13; [0, 1, 2].forEach(i => { c.beginPath(); c.moveTo(60, 200 + i * 6); c.quadraticCurveTo(170, 180 + i * 26 + 12 * chew, 226, 214 + i * 30 + 20 * chew); c.stroke(); }); }
  const blink = (t % 3.1) < .14; [-1, 1].forEach(k => { const x = k * 100; if (blink) return line(c, INK, 15, x - 40, -20, x + 40, -20); oval(c, x, -22, 46, 50); paint(c, "#fff", 11); dot(c, x + (s.look || 0) * 20, -16 + (s.lookY || 0) * 14, 22, INK); dot(c, x + (s.look || 0) * 20 + 7, -24, 7, "#fff"); c.save(); oval(c, x, -22, 42, 46); c.clip(); c.fillStyle = "#6a6080"; c.fillRect(x - 60, -90, 120, 56); c.restore(); line(c, INK, 13, x - 46, -34, x + 46, -34); });
  if (s.glasses) { c.strokeStyle = "#2a2030"; c.lineWidth = 16; [-1, 1].forEach(k => { oval(c, k * 100, -20, 76, 72); c.stroke(); }); line(c, "#2a2030", 14, -24, -24, 24, -24); } c.restore();
}

// ---------- a card in the world ----------
const blobMap = (() => { const s = document.createElement("canvas"); s.width = s.height = 128; const g = s.getContext("2d"), r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, "rgba(15,5,30,.62)"); r.addColorStop(1, "rgba(15,5,30,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(s); })();
export function makeActor(world, look, { height = 2.6, res = 1, draw = null, dim = 1 } = {}) {
  const who = typeof look === "string" ? { ...LOOKS[look] } : look, canvas = document.createElement("canvas"); canvas.width = Math.round(CW * res); canvas.height = Math.round(CH * res); const c = canvas.getContext("2d");
  const map = new THREE.CanvasTexture(canvas); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; const geo = new THREE.PlaneGeometry(height * CW / CH, height); geo.translate(0, height / 2 - .045, 0);
  const mat = new THREE.MeshBasicMaterial({ map, fog: false, transparent: true, alphaTest: .25, side: 2 }), card = new THREE.Mesh(geo, mat); card.castShadow = true; card.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .5, side: 2 }); card.renderOrder = 5;
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1.35, .8).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: blobMap, transparent: true, depthWrite: false, fog: false })); blob.renderOrder = 4; world.scene.add(card, blob); let key = "";
  const a = { who, card, blob, canvas, hide() { card.visible = blob.visible = false; },
    // state: x, y, z and everything person() reads. step: redraw only this many times a second (crowd)
    show(s, t, step = 0) {
      card.visible = true; blob.visible = !s.noBlob; const T = step ? Math.floor(t * step) / step : t, k = height / 2.6, cam = world.camera.position;
      card.position.set(s.x, s.y || 0, s.z); card.rotation.set(0, s.ry ?? Math.atan2(cam.x - s.x, cam.z - s.z), s.roll || 0); card.scale.set((s.flip ? -1 : 1) * (s.size || 1), s.size || 1, 1); blob.position.set(s.x, (s.y || 0) + .035, s.z + .02); const q = k * (s.size || 1) * (1 - (s.hop || 0) / 300); blob.scale.set(q, 1, q);
      const L = world.L.tint, d = dim * (s.dim ?? 1), f = world.flash * .1; mat.color.setRGB(Math.min(1.05, L[0] * d + f), Math.min(1.05, L[1] * d + f), Math.min(1.05, L[2] * d + f)); 
      const id = step ? T + (s.view || "") + (s.face || "") + (s.id || "") : ""; if (step && id === key) return a; key = id;
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, canvas.width, canvas.height); c.setTransform(res, 0, 0, res, CW / 2 * res, (CH - 34) * res); (draw || ((c, s, t) => person(c, who, s, t)))(c, s, T); map.needsUpdate = true; return a;
    } }; a.hide(); return a;
}
