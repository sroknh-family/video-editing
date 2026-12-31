// Flat 2D stick people standing in the 3D world — redrawn crisply per frame.
// Drawing space: feet at (0,0), up is negative, ~1 unit = 1 cm.
import * as THREE from "three";
const { sin, cos, PI, abs, min, max, hypot, atan2, floor } = Math, INK = "#15101c", W = 310, H = 260, FOOT = 14;
export const clamp = (u, a = 0, b = 1) => min(b, max(a, u)), ease = u => { u = clamp(u); return u * u * (3 - 2 * u); }, mix = (a, b, u) => a + (b - a) * u;
export const back = u => { u = clamp(u); const s = 1.5, v = u - 1; return 1 + (s + 1) * v * v * v + s * v * v; };
const path = (c, d) => new Path2D(d);
const fs = (c, p, f, w = 2.6) => { if (f) { c.fillStyle = f; c.fill(p); } if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(p); } };
const el = (c, x, y, a, b, f, w = 2.6, r = 0) => { c.beginPath(); c.ellipse(x, y, abs(a), abs(b), r, 0, 2 * PI); if (f) { c.fillStyle = f; c.fill(); } if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(); } };
const ln = (c, w, col, ...p) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); };
const qd = (c, w, col, a, b, d, e, x, y) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(a, b); c.quadraticCurveTo(d, e, x, y); c.stroke(); };
const rr = (c, x, y, w, h, r, f, l = 2.6) => { c.beginPath(); c.roundRect(x, y, w, h, r); if (f) { c.fillStyle = f; c.fill(); } if (l) { c.strokeStyle = INK; c.lineWidth = l; c.stroke(); } };

// ---------- cloth patterns ----------
const PAT = {
  none() {},
  flowers(c, b) { for (let y = -110; y < 0; y += 12) for (let x = -44; x < 48; x += 14) { const q = x + (floor(y / 12) % 2 ? 7 : 0); for (let i = 0; i < 5; i++) el(c, q + 2.3 * cos(i * 1.257), y + 2.3 * sin(i * 1.257), 1.7, 1.7, b, 0); el(c, q, y, 1.3, 1.3, "#e8742a", 0); } },
  stripes(c, b) { c.fillStyle = b; for (let y = -112; y < 0; y += 11) c.fillRect(-60, y, 120, 5.2); },
  bars(c, b) { c.fillStyle = b; for (let x = -55; x < 55; x += 9) c.fillRect(x, -120, 4, 130); },
  checks(c, b) { c.fillStyle = b; c.globalAlpha = .75; for (let y = -112; y < 0; y += 7) c.fillRect(-60, y, 120, 2.6); for (let x = -56; x < 60; x += 7) c.fillRect(x, -120, 2.6, 130); c.globalAlpha = 1; },
  dots(c, b) { for (let y = -112; y < 0; y += 9) for (let x = -50; x < 54; x += 10) el(c, x + (floor(y / 9) % 2 ? 5 : 0), y, 2.4, 2.4, b, 0); },
  hearts(c, b) { c.fillStyle = b; for (let y = -108; y < 0; y += 13) for (let x = -44; x < 48; x += 13) { const q = x + (floor(y / 13) % 2 ? 6 : 0); c.beginPath(); c.moveTo(q, y + 3); c.bezierCurveTo(q - 6, y - 2, q - 2, y - 5, q, y - 2); c.bezierCurveTo(q + 2, y - 5, q + 6, y - 2, q, y + 3); c.fill(); } },
  bananas(c, b) { for (let y = -106; y < 0; y += 14) for (let x = -44; x < 48; x += 15) { const q = x + (floor(y / 14) % 2 ? 7 : 0); c.strokeStyle = b; c.lineWidth = 3; c.beginPath(); c.arc(q, y - 3, 4.6, .3, 2.5); c.stroke(); } },
  phamuong(c, b) { c.strokeStyle = b; c.lineWidth = 1.3; for (let y = -70; y < 0; y += 9) for (let x = -48; x < 50; x += 9) { c.beginPath(); c.moveTo(x, y - 3.5); c.lineTo(x + 3, y); c.lineTo(x, y + 3.5); c.lineTo(x - 3, y); c.closePath(); c.stroke(); } c.fillStyle = b; c.fillRect(-60, -36, 120, 3); },
};
const inside = (c, p, f) => { c.save(); c.clip(p); f(); c.restore(); };
const shade = (c, p, x0, y0, x1, y1, k = .32) => inside(c, p, () => {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, "rgba(255,238,185,.24)"); g.addColorStop(.45, "rgba(60,10,70,0)"); g.addColorStop(1, `rgba(48,8,78,${k})`);
  c.fillStyle = g; c.fillRect(-120, -220, 240, 230);
});

// ---------- hair & hats ----------
const HAIR = {
  quiff: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 5},-22 ${-h.a + 2},${-h.b - 4} -9,${-h.b - 9} C2,${-h.b - 24} 24,${-h.b - 23} 27,${-h.b - 11} C${h.a + 4},${-h.b - 2} ${h.a + 4},-14 ${h.a + 1.5},4 L${h.a - 4},3 C${h.a - 4},-6 ${h.a - 8},-12 ${h.a - 12},-13 C6,${-h.b + 6} -4,${-h.b + 13} ${-h.a + 11},-12 C${-h.a + 6},-9 ${-h.a + 5},-3 ${-h.a + 4},3Z`), k, 2.6); qd(c, 1.7, "#8f86a8", -4, -h.b - 6, 8, -h.b - 17, 21, -h.b - 13); qd(c, 1.4, "#6f6788", -13, -h.b + 1, -20, -h.b + 4, -24, -14); } },
  bowl: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},6 C${-h.a - 7},${-h.b - 14} ${h.a + 7},${-h.b - 14} ${h.a + 2},6 L${h.a - 5},4 L${h.a - 7},-9 Q0,${-h.b + 5} ${-h.a + 7},-9 L${-h.a + 5},4Z`), k); qd(c, 1.6, "#7a7192", -h.a + 8, -14, -8, -h.b - 5, 10, -h.b - 4); } },
  bald: { front(c, h, x, k) { for (const s of [-1, 1]) fs(c, path(c, `M${s * (h.a + 1)},6 Q${s * (h.a + 6)},-6 ${s * (h.a - 3)},-15 Q${s * (h.a - 6)},-4 ${s * (h.a - 5)},5Z`), k); for (let i = -1; i < 2; i++) qd(c, 1.6, INK, i * 5, -h.b + 1, i * 6 + 4, -h.b - 8, i * 8 + 9, -h.b - 3); } },
  long: { behind(c, h, k) { fs(c, path(c, `M${-h.a - 4},-4 C${-h.a - 10},${-h.b - 16} ${h.a + 10},${-h.b - 16} ${h.a + 4},-4 L${h.a + 6},44 Q0,54 ${-h.a - 6},44Z`), k); for (let i = -2; i < 3; i++) ln(c, 1.2, "#5a4a66", i * 9, 20, i * 10, 44); }, front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},14 C${-h.a - 8},${-h.b - 13} ${h.a + 8},${-h.b - 13} ${h.a + 2},14 L${h.a - 4},4 Q${h.a - 6},-11 4,${-h.b + 3} Q${-h.a + 8},-11 ${-h.a + 4},4Z`), k); qd(c, 1.6, "#8a7a96", -h.a + 6, -12, -10, -h.b - 6, 8, -h.b - 5); } },
  bun: { behind(c, h, k) { el(c, 0, -h.b - 10, 13, 11, k); }, front(c, h, x, k) { fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 6},${-h.b - 11} ${h.a + 6},${-h.b - 11} ${h.a + 1.5},4 Q${h.a - 5},-12 0,${-h.b + 4} Q${-h.a + 5},-12 ${-h.a - 1.5},4Z`), k); } },
  perm: { front(c, h, x, k) { for (let i = 0; i < 11; i++) { const a = PI + .12 + i * (PI - .24) / 10; el(c, (h.a + 3) * cos(a), -1 + (h.b + 4) * sin(a), 8.5, 8, k, 2.4); } for (const s of [-1, 1]) for (const y of [6, 16]) el(c, s * (h.a + 3), y, 7, 7, k, 2.4); c.fillStyle = k; c.beginPath(); c.ellipse(0, -5, h.a, h.b + 1, 0, PI + .3, -.3); c.quadraticCurveTo(0, -h.b + 3, -h.a * .9, -10); c.fill(); for (let i = 1; i < 10; i += 2) { const a = PI + .12 + i * (PI - .24) / 10; c.strokeStyle = "rgba(255,255,255,.28)"; c.lineWidth = 1.4; c.beginPath(); c.arc((h.a + 3) * cos(a), -1 + (h.b + 4) * sin(a), 4.5, 3.4, 5.4); c.stroke(); } } },
  tails: { behind(c, h, k) { for (const s of [-1, 1]) { fs(c, path(c, `M${s * h.a},-8 C${s * (h.a + 22)},-20 ${s * (h.a + 24)},10 ${s * (h.a + 13)},20 C${s * (h.a + 12)},6 ${s * (h.a + 6)},2 ${s * h.a},0Z`), k); el(c, s * (h.a + 3), -6, 4, 4, "#ff5a8a", 2); } }, front(c, h, x, k) { HAIR.bowl.front(c, h, x, k); } },
  crown: { front(c, h, x, k) { HAIR.bun.front(c, h, x, k); fs(c, path(c, `M${-h.a + 1},-13 L${-h.a - 1},-24 L-14,${-h.b - 4} L-9,${-h.b - 15} L-4,${-h.b - 9} L0,${-h.b - 32} L4,${-h.b - 9} L9,${-h.b - 15} L14,${-h.b - 4} L${h.a + 1},-24 L${h.a - 1},-13 Q0,${-h.b + 5} ${-h.a + 1},-13Z`), "#f4bd3c", 2.4); for (let i = -2; i < 3; i++) el(c, i * 9, -h.b + 4 - (2 - abs(i)) * 1.5 + abs(i) * 2, 2, 2, "#e2374a", 1); } },
};
const HATS = {
  bucket(c, h) { fs(c, path(c, `M${-h.a + 1},-13 L${-h.a + 7},${-h.b - 14} Q0,${-h.b - 20} ${h.a - 7},${-h.b - 14} L${h.a - 1},-13Z`), "#ffd23f"); fs(c, path(c, `M${-h.a - 9},-7 Q0,${-h.b - 1} ${h.a + 9},-7 L${h.a - 2},-17 Q0,${-h.b - 7} ${-h.a + 2},-17Z`), "#f2b01f"); ln(c, 1.2, "#b57a10", -h.a + 5, -20, -h.a + 9, -h.b - 10); },
  krama(c, h) { const p = path(c, `M${-h.a - 3},-6 C${-h.a - 6},${-h.b - 15} ${h.a + 6},${-h.b - 15} ${h.a + 3},-6 Q0,${-h.b - 1} ${-h.a - 3},-6Z`); fs(c, p, "#f4ede4", 0); inside(c, p, () => PAT.checks(c, "#d8343c")); fs(c, p, null); const q = path(c, `M${h.a - 2},-12 q14,-6 17,4 q-3,3 -8,2 q6,8 1,13 q-8,-4 -10,-15Z`); fs(c, q, "#e8a5a0"); },
  straw(c, h) { el(c, 0, -h.b + 3, h.a + 15, 8, "#e6bd6a"); fs(c, path(c, `M${-h.a + 6},${-h.b + 2} Q${-h.a + 8},${-h.b - 21} 0,${-h.b - 22} Q${h.a - 8},${-h.b - 21} ${h.a - 6},${-h.b + 2} Q0,${-h.b + 8} ${-h.a + 6},${-h.b + 2}Z`), "#f0cf85"); qd(c, 4, "#c03a34", -h.a + 6, -h.b - 2, 0, -h.b + 4, h.a - 6, -h.b - 2); },
  cap(c, h) { fs(c, path(c, `M${-h.a},-11 C${-h.a - 2},${-h.b - 13} ${h.a + 2},${-h.b - 13} ${h.a},-11 Q0,${-h.b + 2} ${-h.a},-11Z`), "#2d62c9"); fs(c, path(c, `M-6,-17 Q${h.a + 4},-26 ${h.a + 15},-11 Q${h.a - 5},-15 -6,-12Z`), "#1c4597"); },
  party(c, h) { const p = path(c, `M-13,${-h.b + 1} L2,${-h.b - 34} L15,${-h.b + 1} Q0,${-h.b + 6} -13,${-h.b + 1}Z`); fs(c, p, "#ff5f8f", 0); inside(c, p, () => { c.fillStyle = "#ffe15a"; for (let y = -70; y < 0; y += 10) { c.save(); c.translate(0, y); c.rotate(-.3); c.fillRect(-40, 0, 80, 4); c.restore(); } }); fs(c, p, null); el(c, 2, -h.b - 35, 5, 5, "#fff2a8"); },
  phones(c, h) { c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.ellipse(0, 0, h.a + 4, h.b + 11, 0, PI + .12, -.12); c.stroke(); c.strokeStyle = "#2f7fe0"; c.lineWidth = 3.6; c.beginPath(); c.ellipse(0, 0, h.a + 4, h.b + 11, 0, PI + .12, -.12); c.stroke(); for (const s of [-1, 1]) { rr(c, s * (h.a + 2) - 5.5, -9, 11, 21, 5, "#2f7fe0"); rr(c, s * (h.a + 5) - 2.5, -5, 5, 13, 2.5, "#9cc8ff", 1.6); } },
};

// ---------- faces ----------
const FACE = {
  calm: {}, happy: { eye: "arc", mouth: "smile" }, grin: { eye: "dot", mouth: "grin", brow: -.1 },
  laugh: { eye: "arc", mouth: "laugh", brow: -.15 }, shock: { eye: "ring", mouth: "o", brow: -.25, up: 5 },
  angry: { eye: "dot", mouth: "frown", brow: .55, up: -2 }, rage: { eye: "dot", mouth: "teeth", brow: .7, up: -3 },
  worry: { eye: "ring", mouth: "wave", brow: -.55, up: 3 }, smug: { eye: "half", mouth: "smirk", brow: .1, one: 5 },
  bored: { eye: "half", mouth: "flat", brow: 0 }, sad: { eye: "dot", mouth: "frown", brow: -.55, up: 2 },
  hurt: { eye: "tight", mouth: "wave", brow: -.4 }, blank: { eye: "ring", mouth: "flat", brow: 0, up: 5 },
  sing: { eye: "arc", mouth: "o", brow: -.3 }, focus: { eye: "dot", mouth: "flat", brow: .3, up: -1 },
};

function face(c, L, s, h) {
  const F = FACE[s.face] || FACE.calm, x = (s.turn || 0) * h.a * .36, lx = (s.look || 0) * 2.6, ly = (s.lookY || 0) * 2.6, d = L.eye || 9.5, y = L.ey ?? 0, blink = s.blink && !/arc|tight/.test(F.eye || "dot");
  c.save(); c.translate(x, y);
  for (const q of [-1, 1]) {
    const ex = q * d * (1 - .14 * q * (s.turn || 0) * q), up = (F.up || 0) + (q > 0 ? F.one || 0 : 0), k = F.eye || "dot";
    c.save(); c.translate(ex, 0);
    if (blink) ln(c, 2.4, INK, -4, 0, 4, 0);
    else if (k === "dot") { el(c, lx, ly, 2.9, 3.7, INK, 0); el(c, lx + 1, ly - 1.4, .9, .9, "#fff", 0); }
    else if (k === "ring") { el(c, 0, 0, 6.2, 6.8, "#fff", 2.2); el(c, lx * .9, ly * .9, 2, 2.2, INK, 0); }
    else if (k === "arc") { c.strokeStyle = INK; c.lineWidth = 2.7; c.beginPath(); c.arc(0, 2.5, 5, PI + .25, -.25); c.stroke(); }
    else if (k === "half") { el(c, lx, 1, 3.6, 3.4, INK, 0); c.fillStyle = L.skin || "#fff"; c.fillRect(-7, -5, 14, 5.4); ln(c, 2.4, INK, -5.6, .2, 5.6, .2); }
    else if (k === "tight") { ln(c, 2.6, INK, -4 * q, -4, 3 * q, 0, -4 * q, 4); }
    if (L.lash && k !== "arc") { ln(c, 1.7, INK, q * 4, -3.5, q * 7.5, -6); ln(c, 1.7, INK, q * 5, -1, q * 8.5, -2.5); }
    c.translate(0, -10.5 - up); c.rotate(-q * (F.brow || 0) * .75); ln(c, L.brow || 3.6, L.browC || INK, -5, 0, 5, 0);
    c.restore();
  }
  if (L.glasses) { for (const q of [-1, 1]) el(c, q * d, 0, 8.2, 8, "rgba(190,225,255,.22)", 2.2); ln(c, 2.2, INK, -d + 8, 0, d - 8, 0); }
  // Cool dark sunglasses for Chhenghour ("Thang Phu Hour") — can slide down his nose in shock!
  if (s.shades) {
    const dy = (s.shadesDrop || 0) * 9, tilt = (s.shadesDrop || 0) * .12;
    c.save(); c.translate(0, dy); c.rotate(tilt);
    for (const q of [-1, 1]) {
      rr(c, q * d - 9.5, -6.5, 19, 13.5, 4, "#191526", 2.2);
      ln(c, 2, "rgba(255,245,210,.65)", q * d - 5, -3.5, q * d - 1, 3.5);
      ln(c, 1.4, "rgba(255,245,210,.45)", q * d - 1.5, -4, q * d + 2, 3);
    }
    ln(c, 2.4, "#ffd559", -d + 9, -2, d - 9, -2);
    c.restore();
  }
  if (L.blush || s.face === "laugh") for (const q of [-1, 1]) el(c, q * (d + 7), 7.5, 4.2, 2.6, "rgba(255,110,130,.45)", 0);
  if (L.old) for (const q of [-1, 1]) { qd(c, 1.2, "#9a8d9c", q * (d + 6), 3, q * (d + 9), 1, q * (d + 11), 4); qd(c, 1.3, "#9a8d9c", q * 7, 8, q * 11, 11, q * 9, 16); }
  const m = s.talk > .06 ? "talk" : F.mouth || "flat", my = 13, o = clamp(s.talk || 0), wide = /happy|laugh|grin/.test(s.face) ? 1.25 : /rage|angry/.test(s.face) ? 1.2 : 1;
  c.translate(0, my);
  if (L.stache) { fs(c, path(c, "M0,-4 C5,-9 13,-6 17,1 C10,2 5,1 0,-1 C-5,1 -10,2 -17,1 C-13,-6 -5,-9 0,-4Z"), INK, 0); c.translate(0, 4.5); }
  if (m === "talk" || m === "laugh") {
    const a = m === "laugh" ? 9 : 6.6 * wide, b = m === "laugh" ? 8 : 1.5 + 8 * o, p = path(c, `M${-a},-2 Q0,-4 ${a},-2 Q${a * .9},${b * 1.5} 0,${b * 1.55} Q${-a * .9},${b * 1.5} ${-a},-2Z`);
    fs(c, p, "#7a1428", 0); inside(c, p, () => { el(c, 0, b * 1.65, a * .7, b * .75, "#ff7f86", 0); c.fillStyle = "#fff"; c.fillRect(-a, -5, 2 * a, 4.4); }); fs(c, p, null, 2.2);
  } else if (m === "flat") ln(c, 2.4, INK, -4.5, 0, 4.5, 0);
  else if (m === "smile") qd(c, 2.5, INK, -7, -1.5, 0, 6, 7, -1.5);
  else if (m === "smirk") qd(c, 2.5, INK, -5, 1, 3, 3.5, 7, -3);
  else if (m === "frown") qd(c, 2.5, INK, -6, 3, 0, -4.5, 6, 3);
  else if (m === "o") el(c, 0, 2, 4, 5, "#7a1428", 2.2);
  else if (m === "wave") { c.strokeStyle = INK; c.lineWidth = 2.3; c.beginPath(); c.moveTo(-8, 1); for (let i = 0; i < 4; i++) c.quadraticCurveTo(-6 + i * 4, i % 2 ? 4.5 : -3, -4 + i * 4, 1); c.stroke(); }
  else {
    const a = m === "teeth" ? 9 : 8, p = m === "teeth" ? path(c, `M${-a},4 Q0,-9 ${a},4 Q0,7 ${-a},4Z`) : path(c, `M${-a},-3 Q0,-1 ${a},-3 Q0,13 ${-a},-3Z`);
    fs(c, p, "#fff", 2.2); inside(c, p, () => { for (let i = -2; i < 3; i++) ln(c, 1.1, INK, i * 3.4, -8, i * 3.4, 12); ln(c, 1.1, INK, -9, 1, 9, 1); });
  }
  c.restore();
}

// ---------- hand props ----------
export const PROPS = {
  mic(c) { c.rotate(-.2); rr(c, -2.2, -6, 4.4, 20, 2, "#3b3650", 2); el(c, 0, -10, 5.2, 5.6, "#c9c6da", 2); },
  corn(c) { ln(c, 3, "#c99554", 0, 12, 0, -4); el(c, 0, -15, 6, 13, "#ffcf33", 2.2); for (let y = -24; y < -5; y += 5) for (let x = -3; x < 4; x += 3) el(c, x, y, .9, .9, "#d28d10", 0); },
  ladle(c) { ln(c, 5.6, INK, 0, 8, 0, -30); ln(c, 2.6, "#c8cede", 0, 8, 0, -30); fs(c, path(c, "M-11,-37 L11,-37 Q10,-25 0,-25 Q-10,-25 -11,-37Z"), "#dfe3ef", 2.2); },
  phone(c) { rr(c, -7, -16, 14, 24, 3, "#2f8de0", 2.2); el(c, -3, -12, 1.6, 1.6, "#cfe6ff", 1); },
  livephone(c) { rr(c, -8.5, -18, 17, 28, 3.5, "#191526", 2.2); rr(c, -6.5, -15, 13, 21, 2, "#39a8ff", 1.2); rr(c, -4.5, -13, 9, 4.5, 1.5, "#ff3040", 0); },
  fan(c) { fs(c, path(c, "M0,4 L-15,-20 Q0,-32 15,-20Z"), "#ffb14a", 2.2); for (let i = -2; i < 3; i++) ln(c, 1.2, "#a85a14", 0, 2, i * 6, -22); },
  // Hero red-and-gold martial arts folding fan for Thang Phu Hour!
  goldfan(c) {
    fs(c, path(c, "M0,5 L-24,-22 Q0,-40 24,-22Z"), "#c91c2b", 2.4);
    fs(c, path(c, "M0,5 L-19,-18 Q0,-32 19,-18Z"), "#ffd44a", 1.8);
    for (let i = -3; i <= 3; i++) ln(c, 1.3, "#8a420c", 0, 3, i * 6.5, -24 + abs(i) * 1.4);
    el(c, 0, 4, 3, 3, "#ffd44a", 1.6);
  },
  // Steaming hot tea cup offered by Teacher to "Pu Hour"
  teacup(c, t = 0) {
    el(c, 0, 5, 12, 3.5, "#d8dfea", 2);
    fs(c, path(c, "M-8,-8 L8,-8 L6,3 Q0,6 -6,3Z"), "#fffaf0", 2.2);
    qd(c, 2.2, INK, 8, -6, 13, -3, 7, 1);
    el(c, 0, -8, 8, 2.4, "#c97a2a", 1.6);
    for (let i = -1; i <= 1; i++) {
      const ph = sin(t * 5 + i * 2) * 2;
      qd(c, 1.6, "rgba(255,255,255,.85)", i * 4, -12, i * 4 + ph, -19, i * 4 - ph, -26);
    }
  },
  // New Year red ang-pao lucky money envelope
  angpao(c) {
    rr(c, -8, -14, 16, 22, 2.5, "#e0222e", 2.2);
    fs(c, path(c, "M-8,-12 L0,-4 L8,-12Z"), "#b81420", 1.8);
    el(c, 0, -3, 3.8, 3.8, "#ffd54a", 1.6);
  },
  // Classic blue Khmer plastic stool carried by Grandma
  stool(c) {
    rr(c, -13, -4, 26, 6, 2, "#2f8be0", 2.2);
    ln(c, 3.4, INK, -9, 2, -12, 20); ln(c, 3.4, INK, 9, 2, 12, 20);
    ln(c, 2, "#2f8be0", -9, 2, -12, 20); ln(c, 2, "#2f8be0", 9, 2, 12, 20);
    ln(c, 2.4, "#2f8be0", -10, 12, 10, 12);
  },
  flower(c) { ln(c, 2.4, "#2f8f4a", 0, 8, 0, -8); for (let i = 0; i < 6; i++) el(c, 5 * cos(i * 1.05), -13 + 5 * sin(i * 1.05), 4, 4, "#ff8fb8", 1.6); el(c, 0, -13, 3, 3, "#ffd34d", 1.4); },
  coco(c) { el(c, 0, -5, 11, 11, "#7db845", 2.4); el(c, 0, -13, 6, 2.6, "#fff6dc", 1.8); ln(c, 2.4, "#ff4a5c", 1, -13, 6, -26, 10, -27); },
  shard(c) { fs(c, path(c, "M-12,-12 L-4,-7 L2,-14 L9,-9 L13,-12 Q16,8 0,10 Q-15,8 -12,-12Z"), "#6c6a7c", 2.4); qd(c, 1.6, "#a9a7bc", -8, -2, -6, 5, 0, 6); },
};

// ---------- cast looks ----------
export const LOOKS = {
  songha: { a: 29, b: 24, w: 24, n: 50, leg: 46, hair: "quiff", hairC: "#241c30", hat: "phones", top: "#f2702a", pat: "none", polo: true, low: "shorts", lowC: "#2f6fd6", lowP: ["flowers", "#fff"], badge: true, scarf: "#2a58b8", ears: true, brow: 4.2 },
  hour: { a: 22, b: 29, w: 18, n: 56, leg: 54, hair: "bowl", hairC: "#3a2418", hat: "bucket", top: "#7b45c4", pat: ["bananas", "#ffd84a"], low: "shorts", lowC: "#36b59a", lowP: ["stripes", "#bff0df"], eye: 8, ears: true, brow: 3, bag: "#e8443f" },
  teacher: { a: 25, b: 25, w: 20, n: 52, leg: 46, hair: "bun", hairC: "#2b1c2a", top: "#fffaf0", pat: "none", collar: "#d9c9a8", low: "sampot", lowC: "#1f4fa0", glasses: true, lash: true, blush: true, pearls: true },
  mc: { a: 26, b: 23, w: 25, n: 52, leg: 46, hair: "bald", hairC: "#241c30", top: "#ffc93a", pat: ["dots", "#fff1a8"], bow: "#d8243c", low: "sampotman", lowC: "#7a1f3c", lowP: ["phamuong", "#f4bd3c"], stache: true, ears: true },
  mae: { a: 27, b: 24, w: 28, n: 52, leg: 38, hair: "perm", hairC: "#3b2330", top: "#e2457c", pat: ["flowers", "#ffe9f2"], low: "sampot", lowC: "#4a2a7c", lowP: ["phamuong", "#e9c24d"], apron: "#fff4da", lash: true, brow: 4.4, earring: true },
  grandma: { a: 24, b: 21, w: 19, n: 42, leg: 30, hair: "bowl", hairC: "#d9d4e0", hat: "krama", top: "#fbf6ee", pat: "none", sash: "#c9a24a", low: "sampot", lowC: "#3c3348", lowP: ["bars", "#5c5068"], old: true, browC: "#a79fb4", brow: 2.8 },
  kid1: { a: 22, b: 20, w: 15, n: 32, leg: 24, hair: "tails", hairC: "#2b1c2a", top: "#ffd23f", pat: ["dots", "#ff6f91"], low: "skirt", lowC: "#ff6f91", lash: true, blush: true },
  kid2: { a: 21, b: 20, w: 14, n: 31, leg: 24, hair: "bowl", hairC: "#241c30", top: "#36a0e0", pat: ["stripes", "#e8f6ff"], low: "shorts", lowC: "#e8443f", hat: "party", ears: true },
  drum: { a: 25, b: 23, w: 21, n: 50, leg: 46, hair: "bowl", hairC: "#241c30", top: "#2f9e6a", pat: ["checks", "#d6f4e0"], low: "sampotman", lowC: "#24478f", lowP: ["phamuong", "#f4bd3c"], stache: true, ears: true },
  aps: { a: 21, b: 22, w: 14, n: 50, leg: 50, hair: "crown", hairC: "#241c30", top: "#f2b63a", pat: ["phamuong", "#c23a2c"], low: "sampot", lowC: "#c8283f", lowP: ["phamuong", "#ffd768"], lash: true, blush: true, sashG: true },
};
{
  const tops = ["#4f9fe0", "#f0564c", "#36b28a", "#ffb638", "#b06be0", "#ff7fa8", "#8fbf3f", "#e07a3a"];
  const pats = [["stripes", "#fff4e0"], ["hearts", "#fff0f0"], ["checks", "#ffffff"], ["dots", "#fffbe0"], ["flowers", "#fff"], ["bars", "#fff0d8"], "none", ["bananas", "#fff3a8"]];
  const hair = ["bowl", "long", "quiff", "bun", "bald", "perm", "long", "bowl"];
  const hats = [0, 0, "straw", 0, "cap", 0, 0, "krama", "party", 0, 0, "straw", 0, 0, "party", 0];
  const cols = ["#241c30", "#3a2218", "#2b1c2a", "#4a2c20", "#5b5368"];
  for (let i = 0; i < 16; i++) {
    const g = [1, 3, 5, 6].includes(i % 8);
    LOOKS["c" + i] = {
      a: 21 + (i * 7) % 9, b: 21 + (i * 5) % 8, w: 16 + (i * 11) % 11, n: 44 + (i * 13) % 14, leg: 36 + (i * 17) % 17,
      hair: hair[i % 8], hairC: cols[(i * 3) % 5], hat: hats[i] || null, top: tops[(i * 5) % 8], pat: pats[(i * 3 + 1) % 8],
      low: g ? "sampot" : i % 3 ? "shorts" : "sampotman", lowC: ["#7a2f6c", "#c9a24a", "#2a4f9a", "#a8324a", "#39724f"][i % 5],
      lowP: [["phamuong", "#f4d27a"], ["checks", "#fff"], ["bars", "#e9d9a0"]][i % 3],
      lash: g, blush: g, stache: !g && i % 5 === 2, glasses: i === 9 || i === 4, ears: !g, old: i === 12, sash: i % 7 === 3 ? "#ffd768" : null,
    };
  }
}
export const height = L => L.leg + L.n + 2 * L.b - 8;

// ---------- poses ----------
export const POSE = {
  rest: { L: [-7, 38, 7], R: [7, 38, 7] },
  hips: { L: [2, 28, 20], R: [-2, 28, 20] },
  type: { L: [12, 30, 10], R: [-12, 30, 10] },
  mic: { L: [-7, 38, 7], R: [-13, 6, 14] },
  shout: { L: [-26, -20, 7], R: [-13, 5, 14] },
  up: { L: [-15, -44, 7], R: [15, -44, 7] },
  cheer: { L: [-24, -38, 5], R: [24, -38, 5] },
  stop: { L: [-32, -9, 4], R: [32, -9, 4] },
  point: { L: [-7, 38, 7], R: [36, -9, 3] },
  pointL: { L: [-36, -9, 3], R: [7, 38, 7] },
  pointUp: { L: [2, 28, 18], R: [15, -38, 8] },
  shrug: { L: [-26, 6, -9], R: [26, 6, -9] },
  think: { L: [14, 24, 12], R: [-11, -4, 16] },
  face: { L: [-6, -23, 11], R: [6, -23, 11] },
  head: { L: [-1, -34, 19], R: [1, -34, 19] },
  phone: { L: [-7, 38, 7], R: [11, 0, 13] },
  hold: { L: [-7, 38, 7], R: [16, 12, 9] },
  offer: { L: [-12, 24, 9], R: [28, 6, 6] },
  offerL: { L: [-28, 6, 6], R: [12, 24, 9] },
  sompeah: { L: [14, 2, 13], R: [-14, 2, 13] },
  hero: { L: [2, 26, 20], R: [28, -24, 8] },
  slump: { L: [-5, 44, 4], R: [5, 44, 4] },
  carry: { L: [8, -40, 10], R: [-8, -40, 10] },
  backache: { L: [16, 34, 16], R: [22, -10, 6] },
  run: { L: [-17, 14, 9], R: [17, 14, 9] },
  whisper: { L: [-7, 38, 7], R: [2, -20, 16] },
  dance1: { L: [-23, -13, -8], R: [22, 8, -9] },
  dance2: { L: [-22, 8, -9], R: [23, -13, -8] },
  beg: { L: [16, 6, 13], R: [-16, 6, 13] },
  wave: { L: [-7, 38, 7], R: [18, -40, 8] },
  push: { L: [22, 2, 7], R: [30, 2, 7] },
};
export function blend(a, b, u) { const f = (p, q) => p.map((v, i) => mix(v, q[i], u)); return { L: f(a.L, b.L), R: f(a.R, b.R) }; }

function drawPerson(c, L, s) {
  const t = s.t || 0, step = s.step ?? 0, m = s.move || 0, bob = abs(sin(step)) * 3.6 * m + (s.beat || 0) * 2.5, breath = sin(t * 1.9 + (s.id || 0)) * .5;
  const hip = -L.leg - bob + (s.sit ? 14 : 0), sh = hip - L.n + 8, sq = s.squash || 0, pose = s.pose || POSE.rest, hx = s.hands || {};
  c.lineCap = c.lineJoin = "round"; c.save(); c.scale(1 + sq * .5, 1 - sq); const side = s.dir || 0;

  // Dramatic golden aura sparkles behind Chhenghour during his "Thang Phu Hour" flex!
  if (s.aura) {
    c.save(); c.globalAlpha = s.aura * .85;
    const g = c.createRadialGradient(0, sh - 10, 10, 0, sh - 10, 88);
    g.addColorStop(0, "rgba(255,224,110,.55)"); g.addColorStop(.55, "rgba(255,175,55,.18)"); g.addColorStop(1, "rgba(255,175,55,0)");
    c.fillStyle = g; c.fillRect(-100, sh - 105, 200, 200);
    for (let i = 0; i < 6; i++) {
      const a = t * 2.2 + i * PI / 3, rx = 56 * cos(a), ry = sh - 14 + 54 * sin(a * 1.1);
      c.save(); c.translate(rx, ry); c.scale(.8 + .35 * sin(t * 6 + i), .8 + .35 * sin(t * 6 + i));
      c.fillStyle = "#fff3a6"; c.beginPath(); c.moveTo(0, -8); c.lineTo(2.4, -2.4); c.lineTo(8, 0); c.lineTo(2.4, 2.4); c.lineTo(0, 8); c.lineTo(-2.4, 2.4); c.lineTo(-8, 0); c.lineTo(-2.4, -2.4); c.closePath(); c.fill();
      c.restore();
    }
    c.restore();
  }

  // legs & sandals
  for (const q of [-1, 1]) {
    const a = step + (q > 0 ? PI : 0), kick = m * sin(a), lift = m * max(0, cos(a)) * 9;
    const fx = q * (L.w * .46) + kick * 15 * (side || .15) + (s.stance || 0) * q * 9, fy = -lift - (s.legsUp || 0) * 8;
    qd(c, 5.4, INK, q * L.w * .40, hip - 5, (q * L.w * .40 + fx) / 2 + (side || q * .5) * 5 * (lift / 9 + (s.sit ? 1.6 : .1)), (hip + fy) / 2, fx, fy - 3);
    const d = side || q * .75;
    c.save(); c.translate(fx, fy); c.rotate(-kick * .25 * (side || 0));
    fs(c, path(c, `M${-5 * d},-1 Q${-6 * d},-4 0,-4 L${9 * d},-3 Q${14 * d},-2 ${13 * d},1 L${-5 * d},1Z`), L.shoe || "#8a8296", 2);
    qd(c, 2, "#f4f0ff", 1 * d, -3.6, 6 * d, -6, 8 * d, -2);
    c.restore();
  }

  c.save(); c.translate(0, hip); c.rotate(s.lean || 0); c.translate(0, -hip);
  const w = L.w, low = L.low, y0 = hip - 13, y1 = low === "sampot" ? hip + L.leg * .55 : low === "skirt" ? hip + 9 : hip + 13, sway = m * sin(step) * 2.5;
  const pl = low === "shorts" ? path(c, `M${-w * .93},${y0} L${w * .93},${y0} L${w * 1.03},${y1} L${w * .16},${y1} L0,${y1 - 9} L${-w * .16},${y1} L${-w * 1.03},${y1}Z`)
    : low === "sampotman" ? path(c, `M${-w * .93},${y0} L${w * .93},${y0} C${w * 1.32},${hip + 5} ${w},${y1 + 3} ${w * .5},${y1} Q0,${y1 - 9} ${-w * .5},${y1} C${-w},${y1 + 3} ${-w * 1.32},${hip + 5} ${-w * .93},${y0}Z`)
    : path(c, `M${-w * .92},${y0} L${w * .92},${y0} L${w * (low === "skirt" ? 1.25 : .86) + sway},${y1} Q0,${y1 + 4} ${-w * (low === "skirt" ? 1.25 : .86) + sway},${y1}Z`);
  fs(c, pl, L.lowC, 0);
  if (L.lowP) inside(c, pl, () => { c.save(); c.translate(0, hip + 40); PAT[L.lowP[0]](c, L.lowP[1]); c.restore(); });
  shade(c, pl, -w, y0, w, y1); fs(c, pl, null);
  if (low === "sampotman") ln(c, 2, INK, 0, y0 + 6, 0, y1 - 8);

  const S = q => [q * w * .78, sh + 15];
  const arm = q => {
    const [ax, ay] = S(q), P = q < 0 ? pose.L : pose.R, x = ax + P[0], y = ay + P[1], mx = (ax + x) / 2, my = (ay + y) / 2, dx = x - ax, dy = y - ay, l = hypot(dx, dy) || 1;
    let nx = -dy / l, ny = dx / l; if (nx * q < 0) { nx = -nx; ny = -ny; }
    const ex = mx + nx * P[2] * 1.5, ey = my + ny * P[2] * 1.5;
    qd(c, 5.4, INK, ax, ay, ex, ey, x, y);
    fs(c, path(c, `M${ax - q * 5},${ay - 9} Q${ax + q * 5},${ay - 6} ${mix(ax, ex, .52) + 5.4 * cos(atan2(ey - ay, ex - ax) - PI / 2)},${mix(ay, ey, .52) + 5.4 * sin(atan2(ey - ay, ex - ax) - PI / 2)} L${mix(ax, ex, .52) - 5.4 * cos(atan2(ey - ay, ex - ax) - PI / 2)},${mix(ay, ey, .52) - 5.4 * sin(atan2(ey - ay, ex - ax) - PI / 2)} Q${ax - q * 1},${ay + 7} ${ax - q * 5},${ay + 4}Z`), L.sash ? "#fff" : L.top, 2.2);
    const pr = q < 0 ? hx.L : hx.R;
    c.save(); c.translate(x, y);
    if (pr && PROPS[pr]) { c.save(); if (hx.rot) c.rotate(hx.rot * q); PROPS[pr](c, t); c.restore(); }
    const an = atan2(y - ey, x - ex);
    el(c, 0, 0, 5.8, 5, L.skin || "#fff", 2.2, an);
    ln(c, 2, INK, 2 * cos(an - 1.5), 2 * sin(an - 1.5), 6.5 * cos(an - 1), 6.5 * sin(an - 1));
    if (s.finger && s.finger === q) {
      ln(c, 5.6, INK, 3 * cos(an), 3 * sin(an), 12 * cos(an), 12 * sin(an));
      ln(c, 2.4, "#fff", 3 * cos(an), 3 * sin(an), 11.6 * cos(an), 11.6 * sin(an));
    }
    c.restore();
  };
  if (s.back) { arm(-1); arm(1); }

  const pb = path(c, `M${-w * .62},${sh + 1} C${-w * 1.15},${sh + 6} ${-w * 1.2},${hip - 6} ${-w * .78},${hip - 2 + breath} Q0,${hip + 5 + breath} ${w * .78},${hip - 2 + breath} C${w * 1.2},${hip - 6} ${w * 1.15},${sh + 6} ${w * .62},${sh + 1} Q0,${sh - 5} ${-w * .62},${sh + 1}Z`);
  fs(c, pb, L.top, 0);
  if (L.pat && L.pat !== "none") inside(c, pb, () => { c.save(); c.translate(0, hip + 48); PAT[L.pat[0]](c, L.pat[1]); c.restore(); });
  shade(c, pb, -w, sh, w, hip); fs(c, pb, null, 2.8);

  if (!s.back) {
    if (L.polo) { fs(c, path(c, `M-9,${sh + 1} L0,${sh + 13} L9,${sh + 1} L15,${sh + 5} L5,${sh + 17} L0,${sh + 13} L-5,${sh + 17} L-15,${sh + 5}Z`), "#fff3e0", 2); ln(c, 1.8, INK, 0, sh + 14, 0, sh + 25); el(c, 2.6, sh + 20, .9, .9, INK, 0); }
    if (L.collar) { fs(c, path(c, `M-10,${sh} L0,${sh + 10} L10,${sh} L13,${sh + 8} L0,${sh + 17} L-13,${sh + 8}Z`), "#fff", 2); ln(c, 1.4, "#a89a80", 0, sh + 16, 0, hip - 4); }
    if (L.pearls) for (let i = -3; i < 4; i++) el(c, i * 3.4, sh + 5 + 5 * (1 - i * i / 9), 1.7, 1.7, "#fff", 1.2);
    if (L.bow) fs(c, path(c, `M0,${sh + 9} L-13,${sh + 2} L-13,${sh + 17} Z M0,${sh + 9} L13,${sh + 2} L13,${sh + 17}Z`), L.bow, 2.2);
    if (L.apron) { fs(c, path(c, `M${-w * .6},${sh + 18} L${w * .6},${sh + 18} L${w * .82},${hip + 13} Q0,${hip + 20} ${-w * .82},${hip + 13}Z`), L.apron, 2.2); rr(c, -9, hip - 14, 18, 13, 3, "#ffd9a0", 1.8); }
    if (L.sash || L.sashG) { const p = path(c, `M${-w * .95},${sh + 5} L${-w * .4},${sh - 1} L${w * 1.02},${hip - 10} L${w * .7},${hip}Z`); inside(c, pb, () => fs(c, p, L.sash || "#d8283f", 2.2)); }
    if (L.bag) { inside(c, pb, () => ln(c, 3.4, "#2a1530", -w * .7, sh, w * .9, hip - 6)); rr(c, w * .42, hip - 13, 16, 14, 3, L.bag, 2.2); }
    if (L.scarf) { const p = path(c, `M-18,${sh + 1} Q0,${sh + 13} 18,${sh + 1} L20,${sh - 5} Q0,${sh + 3} -20,${sh - 5}Z M-15,${sh + 3} L-7,${sh + 6} L-9,${sh + 32} L-18,${sh + 30}Z`); fs(c, p, "#f4f6ff", 0); inside(c, p, () => { c.save(); c.translate(0, hip + 40); PAT.checks(c, L.scarf); c.restore(); }); fs(c, p, null, 2.2); }
    if (L.badge) { ln(c, 1.8, "#0c2a86", 4, sh + 10, 10, sh + 24); c.save(); c.translate(10, sh + 23); c.rotate(.06 + .05 * sin(t * 2)); rr(c, -9, 0, 18, 22, 2, "#0c2a86", 2); c.fillStyle = "#f2702a"; c.fillRect(-7, 2, 14, 5); el(c, 0, 12, 4, 4, "#fff", 1.2); c.fillStyle = "#fff"; c.fillRect(-5, 18, 10, 1.8); c.restore(); }
  }

  // head
  const h = { a: L.a * (1 + (s.puff || 0) * .1), b: L.b * (1 + (s.puff || 0) * .06) }, hy = sh - L.b + 7 + (s.headY || 0) + breath * .8;
  c.save(); c.translate((s.headX || 0) + (s.lean || 0) * 8, hy); c.rotate((s.tilt || 0) + m * sin(step) * .035);
  const Hr = HAIR[L.hair]; if (Hr.behind && !s.back) Hr.behind(c, h, L.hairC);
  if (L.ears) for (const q of [-1, 1]) el(c, q * h.a, 3, 4.6, 6, L.skin || "#fff", 2.4);
  const ph = path(c, `M${-h.a},-1 C${-h.a},${-h.b * 1.28} ${h.a},${-h.b * 1.28} ${h.a},-1 C${h.a},${h.b * 1.27} ${-h.a},${h.b * 1.27} ${-h.a},-1Z`), r = s.red || 0;
  fs(c, ph, s.back ? L.hairC : r ? `rgb(255,${floor(255 - 150 * r)},${floor(255 - 155 * r)})` : L.skin || "#fffdfb", 0);
  if (!s.back) inside(c, ph, () => {
    const g = c.createLinearGradient(-h.a, -h.b, h.a * .7, h.b);
    g.addColorStop(0, "rgba(255,235,190,.16)"); g.addColorStop(.45, "rgba(120,90,170,0)"); g.addColorStop(1, "rgba(120,90,170,.24)");
    c.fillStyle = g; c.fillRect(-60, -60, 120, 120);
  });
  fs(c, ph, null, 2.8);
  if (s.back) {
    if (L.hair === "long" || L.hair === "bun") Hr.behind(c, h, L.hairC);
    fs(c, path(c, `M${-h.a - 1},6 C${-h.a - 6},${-h.b - 14} ${h.a + 6},${-h.b - 14} ${h.a + 1},6 Q${h.a - 6},${h.b - 2} 0,${h.b - 3} Q${-h.a + 6},${h.b - 2} ${-h.a - 1},6Z`), L.hairC);
    for (let i = -3; i < 4; i++) qd(c, 1.2, "rgba(180,170,210,.45)", i * 3, -h.b, i * 7.5, -4, i * 6.4, h.b - 8);
  } else {
    c.save(); c.beginPath(); c.rect(-90, -90, 180, 180); face(c, L, s, h); c.restore();
    c.save(); c.translate((s.turn || 0) * 2, 0); Hr.front(c, h, s.turn || 0, L.hairC); c.restore();
  }
  if (L.earring) for (const q of [-1, 1]) el(c, q * (h.a - 1), 15, 3, 3, "#ffd34d", 1.6);
  if (L.hat && !s.nohat) { c.save(); c.translate(0, -(s.hatUp || 0)); HATS[L.hat](c, h); c.restore(); }
  // cartoon bump on Songha's head after Mae's ladle!
  if (s.bump) { el(c, 10, -h.b - 4, 8, 7, "#ff8b8b", 2.2); ln(c, 2, "#fff", 7, -h.b - 7, 12, -h.b - 2); ln(c, 2, "#fff", 12, -h.b - 7, 7, -h.b - 2); }
  if (s.sweat) for (const [x, y, k] of [[-h.a - 6, -14, 0], [h.a + 7, -8, .5]]) { const u = (t * 1.3 + k) % 1; c.globalAlpha = s.sweat * (1 - u); fs(c, path(c, `M${x},${y + u * 16 - 7} q5,8 0,10 q-5,-2 0,-10Z`), "#7fd0ff", 1.8); c.globalAlpha = 1; }
  if (s.steam) for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const u = (t * 1.6 + i / 3) % 1; c.globalAlpha = s.steam * (1 - u); el(c, q * (h.a + 8 + u * 20), -4 - u * 12, 3 + u * 6, 3 + u * 5, "#fff", 1.8); c.globalAlpha = 1; }
  if (s.stars) for (let i = 0; i < 4; i++) { const a = t * 5 + i * PI / 2; c.save(); c.translate(24 * cos(a), -h.b - 8 + 6 * sin(a)); c.beginPath(); for (let j = 0; j < 10; j++) { const z = j * PI / 5 - PI / 2, k = j % 2 ? 2.2 : 5.2; c.lineTo(k * cos(z), k * sin(z)); } c.closePath(); c.fillStyle = "#ffd83c"; c.fill(); c.lineWidth = 1.6; c.strokeStyle = INK; c.stroke(); c.restore(); }
  c.restore();

  if (s.drum) { rr(c, -23, hip - 25, 46, 27, 7, "#b5522b", 2.6); for (let i = -2; i < 3; i++) ln(c, 1.8, "#f4d7a0", i * 9, hip - 24, i * 9 + 4, hip + 1); for (const q of [-1, 1]) el(c, q * 23, hip - 11, 5, 13, "#f7ead0", 2.4); }
  if (!s.back) { arm(-1); arm(1); }
  c.restore(); c.restore();
}

export function portrait(c, look, state, x, y, k) { c.save(); c.translate(x, y); c.scale(k, k); drawPerson(c, LOOKS[look], state); c.restore(); }

const blob = (() => {
  let t; return () => {
    if (t) return t;
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    q.addColorStop(0, "rgba(16,4,30,.78)"); q.addColorStop(.5, "rgba(16,4,30,.42)"); q.addColorStop(1, "rgba(16,4,30,0)");
    g.fillStyle = q; g.fillRect(0, 0, 128, 128);
    return (t = new THREE.CanvasTexture(c));
  };
})();

export function makeActor(world, look, { res = 3.2, tall } = {}) {
  const L = LOOKS[look], k = .01 * (tall ? tall / (height(L) * .01) : 1);
  const cv = document.createElement("canvas"); cv.width = W * res; cv.height = H * res;
  const c = cv.getContext("2d"), map = new THREE.CanvasTexture(cv);
  map.colorSpace = THREE.SRGBColorSpace; map.premultiplyAlpha = true; map.anisotropy = 8;
  const mat = new THREE.MeshBasicMaterial({ map, transparent: true, premultipliedAlpha: true, alphaTest: .04, fog: false, side: 2 });
  const card = new THREE.Mesh(new THREE.PlaneGeometry(W * k, H * k).translate(0, (H / 2 - FOOT) * k, 0), mat);
  card.layers.set(1); card.castShadow = true;
  card.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map, alphaTest: .5, side: 2 });
  const sh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: blob(), transparent: true, depthWrite: false, fog: false }));
  sh.layers.set(1); sh.renderOrder = 1; card.renderOrder = 2;
  world.scene.add(card, sh); card.visible = sh.visible = false;
  return {
    look, L, k, top: height(L) * k, card,
    hide() { card.visible = sh.visible = false; },
    show(s) {
      const g = s.y || 0, z = s.scale || 1;
      card.visible = true; sh.visible = s.shadow !== 0;
      card.position.set(s.x, g + (s.jump || 0), s.z);
      card.rotation.set(0, atan2(world.camera.position.x - s.x, world.camera.position.z - s.z) * .85, s.rot || 0, "YXZ");
      card.scale.set(z, z, z);
      const q = 1 / (1 + 1.6 * (s.jump || 0));
      sh.position.set(s.x, g + .012, s.z + .02);
      sh.scale.set(L.w * k * 4.2 * z * q, 1, L.w * k * 2.3 * z * q);
      const d = s.tint ?? 1;
      // warm golden festival bounce tint so 2D characters harmonize seamlessly with 3D lighting
      mat.color.setRGB(.98 * d, .94 * d, .94 * mix(1.20, 1, clamp(d)));
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cv.width, cv.height);
      c.setTransform(res, 0, 0, res, W / 2 * res, (H - FOOT) * res);
      drawPerson(c, L, s); map.needsUpdate = true;
    },
  };
}

export function track(keys, t, { stride = .42 } = {}) {
  let d = 0, x = keys[0][1], z = keys[0][2], move = 0, dir = 0, dz = 0;
  for (let i = 1; i < keys.length; i++) {
    const [a, x0, z0] = keys[i - 1], [b, x1, z1] = keys[i], L = hypot(x1 - x0, z1 - z0);
    if (t <= a) break;
    const u = clamp((t - a) / max(.001, b - a)), e = mix(u, ease(u), .55);
    x = mix(x0, x1, e); z = mix(z0, z1, e); d += L * e;
    if (u < 1 && L > .02) {
      move = clamp(min((t - a) / .15, (b - t) / .15));
      dir = clamp((x1 - x0) / L * 1.6, -1, 1);
      dz = (z1 - z0) / L;
    }
  }
  return { x, z, step: d / stride * PI, move, dir, dz };
}
