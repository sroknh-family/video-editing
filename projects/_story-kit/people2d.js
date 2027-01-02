// The cast, style "2d": flat drawn people who stand in the 3D world. Redrawn for every picture.
// LOOKS, FACE and POSE are shared with the 3D people in people3d.js, so both styles are the same persons.
// Drawing space: feet at (0,0), up is negative, ~1 unit = 1 cm.
import * as THREE from "three";
const { sin, cos, PI, abs, min, max, hypot, atan2, floor } = Math;
export const INK = "#15101c", W = 320, H = 270, FOOT = 14;

export const clamp = (u, a = 0, b = 1) => min(b, max(a, u));
export const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };
export const mix = (a, b, u) => a + (b - a) * u;
export const back = u => { u = clamp(u); const s = 1.5, v = u - 1; return 1 + (s + 1) * v * v * v + s * v * v; };

const path = (c, d) => new Path2D(d);
const fs = (c, p, f, w = 2.6) => { if (f) { c.fillStyle = f; c.fill(p); } if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(p); } };
const el = (c, x, y, a, b, f, w = 2.6, r = 0) => { c.beginPath(); c.ellipse(x, y, abs(a), abs(b), r, 0, 2 * PI); if (f) { c.fillStyle = f; c.fill(); } if (w) { c.strokeStyle = INK; c.lineWidth = w; c.stroke(); } };
const ln = (c, w, col, ...p) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); };
const qd = (c, w, col, a, b, d, e, x, y) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(a, b); c.quadraticCurveTo(d, e, x, y); c.stroke(); };
const rr = (c, x, y, w, h, r, f, l = 2.6) => { c.beginPath(); c.roundRect(x, y, w, h, r); if (f) { c.fillStyle = f; c.fill(); } if (l) { c.strokeStyle = INK; c.lineWidth = l; c.stroke(); } };

// ---------- cloth patterns ----------
export const PAT = {
  none() {},
  flowers(c, b) { for (let y = -110; y < 0; y += 12) for (let x = -44; x < 48; x += 14) { const q = x + (floor(y / 12) % 2 ? 7 : 0); for (let i = 0; i < 5; i++) el(c, q + 2.3 * cos(i * 1.257), y + 2.3 * sin(i * 1.257), 1.7, 1.7, b, 0); el(c, q, y, 1.3, 1.3, "#e8742a", 0); } },
  stripes(c, b) { c.fillStyle = b; for (let y = -112; y < 0; y += 11) c.fillRect(-60, y, 120, 5.2); },
  bars(c, b) { c.fillStyle = b; for (let x = -55; x < 55; x += 9) c.fillRect(x, -120, 4, 130); },
  checks(c, b) { c.fillStyle = b; c.globalAlpha = .75; for (let y = -112; y < 0; y += 7) c.fillRect(-60, y, 120, 2.6); for (let x = -56; x < 60; x += 7) c.fillRect(x, -120, 2.6, 130); c.globalAlpha = 1; },
  dots(c, b) { for (let y = -112; y < 0; y += 9) for (let x = -50; x < 54; x += 10) el(c, x + (floor(y / 9) % 2 ? 5 : 0), y, 2.4, 2.4, b, 0); },
  hearts(c, b) { c.fillStyle = b; for (let y = -108; y < 0; y += 13) for (let x = -44; x < 48; x += 13) { const q = x + (floor(y / 13) % 2 ? 6 : 0); c.beginPath(); c.moveTo(q, y + 3); c.bezierCurveTo(q - 6, y - 2, q - 2, y - 5, q, y - 2); c.bezierCurveTo(q + 2, y - 5, q + 6, y - 2, q, y + 3); c.fill(); } },
  bananas(c, b) { for (let y = -106; y < 0; y += 14) for (let x = -44; x < 48; x += 15) { const q = x + (floor(y / 14) % 2 ? 7 : 0); c.strokeStyle = b; c.lineWidth = 3; c.beginPath(); c.arc(q, y - 3, 4.6, .3, 2.5); c.stroke(); } },
  phamuong(c, b) { c.strokeStyle = b; c.lineWidth = 1.3; for (let y = -70; y < 0; y += 9) for (let x = -48; x < 50; x += 9) { c.beginPath(); c.moveTo(x, y - 3.5); c.lineTo(x + 3, y); c.lineTo(x, y + 3.5); c.lineTo(x - 3, y); c.closePath(); c.stroke(); } c.fillStyle = b; c.fillRect(-60, -36, 120, 3); },
  rips(c, b) { c.lineCap = "round"; for (const [x, y, w] of [[-12, -41, 10], [-10, -34, 7], [11, -39, 10], [13, -32, 7]]) { c.strokeStyle = b; c.lineWidth = 3.2; c.beginPath(); c.moveTo(x - w / 2, y); c.lineTo(x + w / 2, y); c.stroke(); c.strokeStyle = "#f4f9ff"; c.lineWidth = 1.3; c.beginPath(); c.moveTo(x - w / 2 + 1, y - .5); c.lineTo(x + w / 2 - 1, y + .5); c.stroke(); } },
};
const inside = (c, p, f) => { c.save(); c.clip(p); f(); c.restore(); };
const shade = (c, p, x0, y0, x1, y1, k = .30) => inside(c, p, () => {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, "rgba(255,238,185,.24)"); g.addColorStop(.45, "rgba(60,10,70,0)"); g.addColorStop(1, `rgba(48,8,78,${k})`);
  c.fillStyle = g; c.fillRect(-120, -220, 240, 230);
});

// ---------- hair & hats ----------
const HAIR = {
  quiff: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 5},-22 ${-h.a + 2},${-h.b - 4} -9,${-h.b - 9} C2,${-h.b - 24} 24,${-h.b - 23} 27,${-h.b - 11} C${h.a + 4},${-h.b - 2} ${h.a + 4},-14 ${h.a + 1.5},4 L${h.a - 4},3 C${h.a - 4},-6 ${h.a - 8},-12 ${h.a - 12},-13 C6,${-h.b + 6} -4,${-h.b + 13} ${-h.a + 11},-12 C${-h.a + 6},-9 ${-h.a + 5},-3 ${-h.a + 4},3Z`), k, 2.6); qd(c, 1.7, "#8f86a8", -4, -h.b - 6, 8, -h.b - 17, 21, -h.b - 13); qd(c, 1.4, "#6f6788", -13, -h.b + 1, -20, -h.b + 4, -24, -14); } },
  bowl: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},6 C${-h.a - 7},${-h.b - 14} ${h.a + 7},${-h.b - 14} ${h.a + 2},6 L${h.a - 5},4 L${h.a - 7},-9 Q0,${-h.b + 5} ${-h.a + 7},-9 L${-h.a + 5},4Z`), k); qd(c, 1.6, "#7a7192", -h.a + 8, -14, -8, -h.b - 5, 10, -h.b - 4); } },
  spiky: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},4 C${-h.a - 6},-16 -16,${-h.b - 14} -10,${-h.b - 20} L-4,${-h.b - 11} L4,${-h.b - 22} L10,${-h.b - 11} L18,${-h.b - 16} C${h.a + 6},${-h.b - 4} ${h.a + 5},-10 ${h.a + 2},4 L${h.a - 4},2 Q0,${-h.b + 6} ${-h.a + 4},2Z`), k); } },
  bald: { front(c, h, x, k) { for (const s of [-1, 1]) fs(c, path(c, `M${s * (h.a + 1)},6 Q${s * (h.a + 6)},-6 ${s * (h.a - 3)},-15 Q${s * (h.a - 6)},-4 ${s * (h.a - 5)},5Z`), k); for (let i = -1; i < 2; i++) qd(c, 1.6, INK, i * 5, -h.b + 1, i * 6 + 4, -h.b - 8, i * 8 + 9, -h.b - 3); } },
  long: { behind(c, h, k) { fs(c, path(c, `M${-h.a - 4},-4 C${-h.a - 10},${-h.b - 16} ${h.a + 10},${-h.b - 16} ${h.a + 4},-4 L${h.a + 7},46 Q0,56 ${-h.a - 7},46Z`), k); for (let i = -2; i < 3; i++) ln(c, 1.2, "#5a4a66", i * 9, 20, i * 10, 44); }, front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},14 C${-h.a - 8},${-h.b - 13} ${h.a + 8},${-h.b - 13} ${h.a + 2},14 L${h.a - 4},4 Q${h.a - 6},-11 4,${-h.b + 3} Q${-h.a + 8},-11 ${-h.a + 4},4Z`), k); qd(c, 1.6, "#8a7a96", -h.a + 6, -12, -10, -h.b - 6, 8, -h.b - 5); } },
  linaHair: {
    behind(c, h, k) {
      fs(c, path(c, `M${-h.a - 5},-4 C${-h.a - 12},${-h.b - 17} ${h.a + 12},${-h.b - 17} ${h.a + 5},-4 L${h.a + 9},50 Q0,62 ${-h.a - 9},50Z`), k);
      for (let i = -2; i < 3; i++) qd(c, 1.3, "#6b5478", i * 9, 18, i * 10 + 3, 34, i * 9, 50);
    },
    front(c, h, x, k) {
      fs(c, path(c, `M${-h.a - 3},16 C${-h.a - 9},${-h.b - 14} ${h.a + 9},${-h.b - 14} ${h.a + 3},16 L${h.a - 4},5 Q${h.a - 5},-10 6,${-h.b + 4} Q-4,${-h.b + 9} ${-h.a + 5},-9 L${-h.a + 4},5Z`), k);
      qd(c, 1.7, "#9c84ad", -h.a + 7, -14, -8, -h.b - 6, 10, -h.b - 4);
      // Cute pink flower hairpin on Lina's hair!
      const fx = h.a - 6, fy = -h.b + 3;
      for (let i = 0; i < 5; i++) el(c, fx + 4.2 * cos(i * 1.257), fy + 4.2 * sin(i * 1.257), 3.1, 3.1, "#ff8ab8", 1.5);
      el(c, fx, fy, 2.5, 2.5, "#ffe066", 1.2);
    },
  },
  bun: { behind(c, h, k) { el(c, 0, -h.b - 10, 13, 11, k); }, front(c, h, x, k) { fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 6},${-h.b - 11} ${h.a + 6},${-h.b - 11} ${h.a + 1.5},4 Q${h.a - 5},-12 0,${-h.b + 4} Q${-h.a + 5},-12 ${-h.a - 1.5},4Z`), k); } },
  perm: { front(c, h, x, k) { for (let i = 0; i < 11; i++) { const a = PI + .12 + i * (PI - .24) / 10; el(c, (h.a + 3) * cos(a), -1 + (h.b + 4) * sin(a), 8.5, 8, k, 2.4); } for (const s of [-1, 1]) for (const y of [6, 16]) el(c, s * (h.a + 3), y, 7, 7, k, 2.4); c.fillStyle = k; c.beginPath(); c.ellipse(0, -5, h.a, h.b + 1, 0, PI + .3, -.3); c.quadraticCurveTo(0, -h.b + 3, -h.a * .9, -10); c.fill(); } },
  tails: { behind(c, h, k) { for (const s of [-1, 1]) { fs(c, path(c, `M${s * h.a},-8 C${s * (h.a + 22)},-20 ${s * (h.a + 24)},10 ${s * (h.a + 13)},20 C${s * (h.a + 12)},6 ${s * (h.a + 6)},2 ${s * h.a},0Z`), k); el(c, s * (h.a + 3), -6, 4, 4, "#ff5a8a", 2); } }, front(c, h, x, k) { HAIR.bowl.front(c, h, x, k); } },
  crown: { front(c, h, x, k) { HAIR.bun.front(c, h, x, k); fs(c, path(c, `M${-h.a + 1},-13 L${-h.a - 1},-24 L-14,${-h.b - 4} L-9,${-h.b - 15} L-4,${-h.b - 9} L0,${-h.b - 32} L4,${-h.b - 9} L9,${-h.b - 15} L14,${-h.b - 4} L${h.a + 1},-24 L${h.a - 1},-13 Q0,${-h.b + 5} ${-h.a + 1},-13Z`), "#f4bd3c", 2.4); for (let i = -2; i < 3; i++) el(c, i * 9, -h.b + 4 - (2 - abs(i)) * 1.5 + abs(i) * 2, 2, 2, "#e2374a", 1); } },
  messy: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 2},8 C${-h.a - 8},-12 ${-h.a - 2},${-h.b - 10} -12,${-h.b - 9} L-15,${-h.b - 17} L-3,${-h.b - 12} L2,${-h.b - 20} L9,${-h.b - 12} L20,${-h.b - 15} L18,${-h.b - 7} C${h.a + 8},${-h.b + 2} ${h.a + 5},-8 ${h.a + 2},8 L${h.a - 4},2 L${h.a - 9},-9 L${h.a - 15},-4 L2,-13 L-6,-7 L-13,-13 L${-h.a + 5},-2Z`), k); } },
  side: { front(c, h, x, k) { fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 5},-20 ${-h.a},${-h.b - 12} -4,${-h.b - 13} C18,${-h.b - 15} ${h.a + 5},${-h.b} ${h.a + 1.5},4 L${h.a - 4},3 Q${h.a - 3},-12 ${h.a - 11},-15 C8,${-h.b + 1} -6,${-h.b + 1} -14,${-h.b + 5} Q${-h.a + 3},-12 ${-h.a + 4},3Z`), k); qd(c, 1.5, "#8f86a8", -12, -h.b - 2, 2, -h.b - 8, 16, -h.b - 4); } },
  steav: {
    front(c, h, x, k) {
      // Crisp shaved dark undercut temples on both sides
      fs(c, path(c, `M${-h.a - 1.5},4 C${-h.a - 3.5},-6 ${-h.a - 1.5},-15 ${-h.a + 4},-19 L${-h.a + 8.5},-13 C${-h.a + 5.5},-7 ${-h.a + 4.5},-1 ${-h.a + 3.5},3.5Z`), "#262034", 2.4);
      fs(c, path(c, `M${h.a + 1.5},4 C${h.a + 3.5},-6 ${h.a + 1.5},-15 ${h.a - 4},-19 L${h.a - 8.5},-13 C${h.a - 5.5},-7 ${h.a - 4.5},-1 ${h.a - 3.5},3.5Z`), "#262034", 2.4);
      // Sleek asymmetrical bleached golden-blonde Steav swoop fringe (clean, silky, never blocky!)
      const p = path(c, `M${-h.a + 1},-12 C${-h.a - 2},${-h.b - 6} -12,${-h.b - 15} 5,${-h.b - 14} C21,${-h.b - 13} ${h.a + 8},${-h.b + 1} ${h.a + 9},-6 C${h.a + 3},-9 ${h.a - 2},-11 ${h.a - 6},-10 L${h.a + 2},-5 C${h.a - 6},-8 8,${-h.b + 10} -4,${-h.b + 11} C-13,${-h.b + 12} -18,${-h.b + 8} ${-h.a + 1},-12Z`);
      fs(c, p, k, 2.6);
      // Silky hair sheen + warm underside shading + directional strands
      qd(c, 2.8, "#fff5ba", -11, -h.b - 8, 5, -h.b - 12, 22, -h.b - 3);
      qd(c, 1.8, "#d49120", -16, -h.b + 4, 2, -h.b + 3, 24, -10);
      qd(c, 1.6, "#ffe98c", -16, -14, -2, -h.b - 4, 17, -h.b + 1);
      qd(c, 1.4, "#c98318", -4, -h.b - 7, 11, -h.b - 5, 27, -7);
    },
  },
};
const HATS = {
  bucket(c, h) { fs(c, path(c, `M${-h.a + 1},-13 L${-h.a + 7},${-h.b - 14} Q0,${-h.b - 20} ${h.a - 7},${-h.b - 14} L${h.a - 1},-13Z`), "#ffd23f"); fs(c, path(c, `M${-h.a - 9},-7 Q0,${-h.b - 1} ${h.a + 9},-7 L${h.a - 2},-17 Q0,${-h.b - 7} ${-h.a + 2},-17Z`), "#f2b01f"); },
  krama(c, h) { const p = path(c, `M${-h.a - 3},-6 C${-h.a - 6},${-h.b - 15} ${h.a + 6},${-h.b - 15} ${h.a + 3},-6 Q0,${-h.b - 1} ${-h.a - 3},-6Z`); fs(c, p, "#f4ede4", 0); inside(c, p, () => PAT.checks(c, "#d8343c")); fs(c, p, null); const q = path(c, `M${h.a - 2},-12 q14,-6 17,4 q-3,3 -8,2 q6,8 1,13 q-8,-4 -10,-15Z`); fs(c, q, "#e8a5a0"); },
  cap(c, h) { fs(c, path(c, `M${-h.a},-11 C${-h.a - 2},${-h.b - 13} ${h.a + 2},${-h.b - 13} ${h.a},-11 Q0,${-h.b + 2} ${-h.a},-11Z`), "#2d62c9"); fs(c, path(c, `M-6,-17 Q${h.a + 4},-26 ${h.a + 15},-11 Q${h.a - 5},-15 -6,-12Z`), "#1c4597"); },
  party(c, h) { const p = path(c, `M-13,${-h.b + 1} L2,${-h.b - 34} L15,${-h.b + 1} Q0,${-h.b + 6} -13,${-h.b + 1}Z`); fs(c, p, "#ff5f8f", 0); inside(c, p, () => { c.fillStyle = "#ffe15a"; for (let y = -70; y < 0; y += 10) { c.save(); c.translate(0, y); c.rotate(-.3); c.fillRect(-40, 0, 80, 4); c.restore(); } }); fs(c, p, null); el(c, 2, -h.b - 35, 5, 5, "#fff2a8"); },
  phones(c, h) { c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.ellipse(0, 0, h.a + 4, h.b + 11, 0, PI + .12, -.12); c.stroke(); c.strokeStyle = "#2f7fe0"; c.lineWidth = 3.6; c.beginPath(); c.ellipse(0, 0, h.a + 4, h.b + 11, 0, PI + .12, -.12); c.stroke(); for (const s of [-1, 1]) { rr(c, s * (h.a + 2) - 5.5, -9, 11, 21, 5, "#2f7fe0"); rr(c, s * (h.a + 5) - 2.5, -5, 5, 13, 2.5, "#9cc8ff", 1.6); } },
  straw(c, h) { el(c, 0, -h.b + 3, h.a + 15, 8, "#e6bd6a"); fs(c, path(c, `M${-h.a + 6},${-h.b + 2} Q${-h.a + 8},${-h.b - 21} 0,${-h.b - 22} Q${h.a - 8},${-h.b - 21} ${h.a - 6},${-h.b + 2} Q0,${-h.b + 8} ${-h.a + 6},${-h.b + 2}Z`), "#f0cf85"); qd(c, 4, "#c03a34", -h.a + 6, -h.b - 2, 0, -h.b + 4, h.a - 6, -h.b - 2); },
  nonla(c, h) { fs(c, path(c, `M${-h.a - 19},${-h.b + 9} L0,${-h.b - 27} L${h.a + 19},${-h.b + 9} Q0,${-h.b + 18} ${-h.a - 19},${-h.b + 9}Z`), "#eed293"); for (const q of [-.66, -.33, 0, .33, .66]) qd(c, 1.2, "#b98f48", 0, -h.b - 26, q * h.a, -h.b - 6, q * (h.a + 19), -h.b + 11); },
  helmet(c, h) { fs(c, path(c, `M${-h.a - 5},4 C${-h.a - 10},${-h.b - 20} ${h.a + 10},${-h.b - 20} ${h.a + 5},4 L${h.a - 2},3 Q${h.a - 2},${-h.b + 9} 0,${-h.b + 9} Q${-h.a + 2},${-h.b + 9} ${-h.a + 2},3Z`), "#e8443f"); qd(c, 4, "#fff", -14, -h.b - 3, 0, -h.b - 9, 14, -h.b - 3); },
  guardcap(c, h) { fs(c, path(c, `M${-h.a - 3},-15 C${-h.a - 10},${-h.b - 15} ${h.a + 10},${-h.b - 15} ${h.a + 3},-15 Q0,${-h.b} ${-h.a - 3},-15Z`), "#24406f"); fs(c, path(c, `M${-h.a + 2},-15 Q0,${-h.b + 2} ${h.a - 2},-15 Q0,-7 ${-h.a + 2},-15Z`), "#141a2c"); el(c, 0, -h.b - 2, 4.5, 4.5, "#ffd34d", 1.6); },
  nursecap(c, h) { fs(c, path(c, `M-17,${-h.b + 2} L-13,${-h.b - 15} L13,${-h.b - 15} L17,${-h.b + 2} Q0,${-h.b - 4} -17,${-h.b + 2}Z`), "#fff"); c.fillStyle = "#1fa090"; c.fillRect(-2, -h.b - 13, 4, 10); c.fillRect(-5, -h.b - 10, 10, 4); },
  chef(c, h) { fs(c, path(c, `M-19,${-h.b + 1} L-19,${-h.b - 14} C-36,${-h.b - 20} -26,${-h.b - 38} -12,${-h.b - 33} C-6,${-h.b - 44} 10,${-h.b - 44} 13,${-h.b - 33} C28,${-h.b - 37} 35,${-h.b - 20} 19,${-h.b - 14} L19,${-h.b + 1} Q0,${-h.b - 5} -19,${-h.b + 1}Z`), "#fff"); },
  bandana(c, h) {
    fs(c, path(c, `M${-h.a - 1},-15 Q0,-10 ${h.a + 1},-15 L${h.a + 0.5},-23 Q0,-18 ${-h.a - 0.5},-23Z`), "#d82b3f", 2.2);
    qd(c, 1.8, "#ffe066", -h.a + 3, -19, 0, -15, h.a - 3, -19);
    fs(c, path(c, `M${h.a - 1},-19 L${h.a + 12},-26 L${h.a + 10},-17 L${h.a + 15},-9 L${h.a + 2},-14Z`), "#d82b3f", 2.0);
    // Gold lucky star emblem on upper forehead
    const sx = 0, sy = -16.5; c.beginPath(); for (let i = 0; i < 10; i++) { const ang = -PI / 2 + i * PI / 5, r = i % 2 ? 2.4 : 5.4; i ? c.lineTo(sx + r * cos(ang), sy + r * sin(ang)) : c.moveTo(sx + r * cos(ang), sy + r * sin(ang)); } c.closePath(); c.fillStyle = "#ffe066"; c.fill(); c.strokeStyle = INK; c.lineWidth = 1.4; c.stroke();
  },
};

// ---------- faces ----------
export const FACE = {
  calm: {}, happy: { eye: "arc", mouth: "smile" }, grin: { eye: "dot", mouth: "grin", brow: -.1 },
  laugh: { eye: "arc", mouth: "laugh", brow: -.15 }, shock: { eye: "ring", mouth: "o", brow: -.25, up: 5 },
  angry: { eye: "dot", mouth: "frown", brow: .55, up: -2 }, rage: { eye: "dot", mouth: "teeth", brow: .7, up: -3 },
  worry: { eye: "ring", mouth: "wave", brow: -.55, up: 3 }, smug: { eye: "half", mouth: "smirk", brow: .1, one: 5 },
  bored: { eye: "half", mouth: "flat", brow: 0 }, dead: { eye: "half", mouth: "flat", brow: -.12 },
  sad: { eye: "dot", mouth: "frown", brow: -.58, up: 2 }, soft: { eye: "dot", mouth: "smile", brow: -.28, up: 1 },
  gloom: { eye: "wet", mouth: "frown", brow: -.75, up: -2.5, low: 1 }, cry: { eye: "shut", mouth: "frown", brow: -.8, up: -2.5, low: 1 },
  serious: { eye: "dot", mouth: "flat", brow: -.4, up: -2.5, low: 1 }, sadsmile: { eye: "wet", mouth: "smile", brow: -.7, up: -2.5, low: 1 }, tears: { eye: "wet", mouth: "wave", brow: -.8, up: -2.5, low: 1 }, hope: { eye: "ring", mouth: "o", brow: -.7, up: 4, low: 1 },
  sob: { eye: "shut", mouth: "wail", brow: -1, up: -3, low: 1 },
  pout: { eye: "half", mouth: "frown", brow: .38, up: -1 },
  hurt: { eye: "tight", mouth: "wave", brow: -.45 }, blank: { eye: "ring", mouth: "flat", brow: 0, up: 5 },
  focus: { eye: "dot", mouth: "flat", brow: .35, up: -1 },
};

export function face(c, L, s, h) {
  const F = FACE[s.face] || FACE.calm, x = (s.turn || 0) * h.a * .36, lx = (s.look || 0) * 2.6, ly = (s.lookY || 0) * 2.6, d = L.eye || 9.5, y = (L.ey ?? 0) + (s.bow || 0), blink = s.blink && !/arc|tight|shut/.test(F.eye || "dot");
  c.save(); c.translate(x, y);
  for (const q of [-1, 1]) {
    const ex = q * d * (1 - .14 * q * (s.turn || 0) * q), up = (F.up || 0) + (q > 0 ? F.one || 0 : 0), k = F.eye || "dot";
    c.save(); c.translate(ex, 0);
    if (s.tired) { qd(c, 1.8, "rgba(92,76,130,.58)", -5.5, 5.5, 0, 8.8, 5.5, 5.5); }
    if (blink) ln(c, 2.4, INK, -4, 0, 4, 0);
    else if (k === "dot") { el(c, lx, ly, 2.9, 3.7, INK, 0); el(c, lx + 1, ly - 1.4, .95, .95, "#fff", 0); }
    else if (k === "ring") { el(c, 0, 0, 6.2, 6.8, "#fff", 2.2); el(c, lx * .9, ly * .9, 2, 2.2, INK, 0); }
    else if (k === "arc") { c.strokeStyle = INK; c.lineWidth = 2.7; c.beginPath(); c.arc(0, 2.5, 5, PI + .25, -.25); c.stroke(); }
    else if (k === "half") { el(c, lx, 1.2, 3.5, 3.3, INK, 0); c.fillStyle = L.skin || "#fff"; c.fillRect(-7, -5, 14, 5.4); ln(c, 2.4, INK, -5.6, .2, 5.6, .2); }
    else if (k === "shut") { c.strokeStyle = INK; c.lineWidth = 2.7; c.beginPath(); c.arc(0, -2.5, 5, .3, PI - .3); c.stroke(); }
    else if (k === "wet") { el(c, lx, ly + 1, 3.4, 3.9, INK, 0); el(c, lx + 1.1, ly - .6, 1.2, 1.2, "#fff", 0); el(c, lx - .8, ly + 2.6, 1.7, 1, "#8fd8ff", 0); ln(c, 2.2, INK, -5, q > 0 ? -3.6 : -1.6, 5, q > 0 ? -1.6 : -3.6); }
    else if (k === "tight") { ln(c, 2.6, INK, -4 * q, -4, 3 * q, 0, -4 * q, 4); }
    if (L.lash && k !== "arc") { ln(c, 1.7, INK, q * 4, -3.5, q * 7.5, -6); ln(c, 1.7, INK, q * 5, -1, q * 8.5, -2.5); }
    // Glistening soft tear (1) or comic happy waterfall tears (2)!
    if (s.tear) {
      const u = ((s.t || 0) * 1.4 + (q > 0 ? .5 : 0)) % 1;
      if (s.tear === 3) { // full crying: two wet streams that never stop, and drops falling from the chin
        const w = 2.1 + .5 * sin((s.t || 0) * 7 + q);
        c.fillStyle = "rgba(140,216,255,.80)"; c.beginPath(); c.moveTo(-w * .6, 3.5); c.quadraticCurveTo(-w - q * .6, 13, q * 1.4 - w, 24); c.lineTo(q * 1.4 + w, 24); c.quadraticCurveTo(w - q * .6, 13, w * .6, 3.5); c.closePath(); c.fill();
        c.fillStyle = "rgba(255,255,255,.85)"; const g = ((s.t || 0) * .9 + (q > 0 ? .4 : 0)) % 1; c.beginPath(); c.ellipse(q * g * 1.2, 5 + g * 17, 1, 2.4, 0, 0, 7); c.fill();
        for (const k of [0, .5]) { const v = ((s.t || 0) * .95 + k + (q > 0 ? .27 : 0)) % 1; c.globalAlpha = 1 - v * v; el(c, q * 1.4, 24 + v * v * 46, 2.6, 3.8, "#a4e4ff", 1.2); c.globalAlpha = 1; }
      } else if (s.tear === 1.5) { // quiet crying: a wet line and slow drops from both eyes
        c.fillStyle = "rgba(130,212,255,.55)"; c.beginPath(); c.roundRect(-1.5, 4, 3, 15, 1.5); c.fill();
        const v = ((s.t || 0) * .55 + (q > 0 ? .5 : 0)) % 1;
        c.globalAlpha = 1 - max(0, v - .75) * 4; el(c, 0, 5 + v * 17, 2.7, 3.7, "#94dfff", 1.3); c.globalAlpha = 1;
      } else if (s.tear >= 2) {
        c.fillStyle = "rgba(120,210,255,.85)";
        c.beginPath(); c.roundRect(-2.6, 4, 5.2, 16 + 4 * sin((s.t || 0) * 16), 2.5); c.fill();
        el(c, 0, 8 + u * 16, 2.6, 3.6, "#a4e4ff", 1.2);
      } else if (q > 0) {
        el(c, 1.5, 5 + u * 10, 2.2, 3.1, "#94dfff", 1.2);
      }
    }
    c.translate(0, -10.5 - up); c.rotate(-q * (F.brow || 0) * .75); ln(c, L.brow || 3.6, L.browC || INK, -5, 0, 5, 0);
    c.restore();
  }
  if (L.glasses) { for (const q of [-1, 1]) el(c, q * d, 0, 8.2, 8, "rgba(190,225,255,.22)", 2.2); ln(c, 2.2, INK, -d + 8, 0, d - 8, 0); }
  if (s.shades ?? L.shades) {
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
  if (L.old) for (const q of [-1, 1]) { qd(c, 1.2, "#9a8d9c", q * (d + 6), 3, q * (d + 9), 1, q * (d + 11), 4); qd(c, 1.3, "#9a8d9c", q * 7, 8, q * 11, 11, q * 9, 16); }
  if (L.blush || s.blush || s.face === "laugh") for (const q of [-1, 1]) el(c, q * (d + 7), 7.5, 4.4, 2.6, "rgba(255,105,135,.46)", 0);
  const m = s.talk > .06 ? "talk" : F.mouth || "flat", my = 13, o = clamp(s.talk || 0), wide = /happy|laugh|grin/.test(s.face) ? 1.25 : /rage|angry/.test(s.face) ? 1.2 : 1;
  c.translate(0, my);
  if (L.stache) { fs(c, path(c, "M0,-4 C5,-9 13,-6 17,1 C10,2 5,1 0,-1 C-5,1 -10,2 -17,1 C-13,-6 -5,-9 0,-4Z"), INK, 0); c.translate(0, 4.5); }
  if (m === "talk" && F.low) {
    const b = 2 + 6 * o, p = path(c, `M-6.5,${3 + b * .4} Q-5,${-b} 0,${-b} Q5,${-b} 6.5,${3 + b * .4} Q0,${b * .5} -6.5,${3 + b * .4}Z`); fs(c, p, "#7a1428", 2.2);
  } else if (m === "talk" || m === "laugh") {
    const a = m === "laugh" ? 9 : 6.6 * wide, b = m === "laugh" ? 8 : 1.5 + 8 * o, p = path(c, `M${-a},-2 Q0,-4 ${a},-2 Q${a * .9},${b * 1.5} 0,${b * 1.55} Q${-a * .9},${b * 1.5} ${-a},-2Z`);
    fs(c, p, "#7a1428", 0); inside(c, p, () => { el(c, 0, b * 1.65, a * .7, b * .75, "#ff7f86", 0); c.fillStyle = "#fff"; c.fillRect(-a, -5, 2 * a, 4.4); }); fs(c, p, null, 2.2);
  } else if (m === "flat") ln(c, 2.4, INK, -4.5, 0, 4.5, 0);
  else if (m === "smile") qd(c, 2.5, INK, -7, -1.5, 0, 6, 7, -1.5);
  else if (m === "smirk") qd(c, 2.5, INK, -5, 1, 3, 3.5, 7, -3);
  else if (m === "frown") qd(c, 2.5, INK, -6, 3, 0, -4.5, 6, 3);
  else if (m === "o") el(c, 0, 2, 4, 5, "#7a1428", 2.2);
  else if (m === "wail") { // open crying mouth with a shaking lip
    const o = clamp(s.sob || 0), a = 7.5 + 1.5 * o, b = 3 + 6 * o, z = .8 * sin((s.t || 0) * 31), p = path(c, `M${-a},${5 + z} Q${-a * .8},${-b} 0,${-b} Q${a * .8},${-b} ${a},${5 - z} Q${a * .45},${3 + b * .35} 0,${4 + b * .3 + z} Q${-a * .45},${3 + b * .35} ${-a},${5 + z}Z`);
    fs(c, p, "#7a1428", 0); inside(c, p, () => el(c, 0, 5 + b * .3, a * .55, 2.6, "#ff7f86", 0)); fs(c, p, null, 2.3);
  } else if (m === "wave") { c.strokeStyle = INK; c.lineWidth = 2.3; c.beginPath(); c.moveTo(-8, 1); for (let i = 0; i < 4; i++) c.quadraticCurveTo(-6 + i * 4, i % 2 ? 4.5 : -3, -4 + i * 4, 1); c.stroke(); }
  else {
    const a = m === "teeth" ? 9 : 8, p = m === "teeth" ? path(c, `M${-a},4 Q0,-9 ${a},4 Q0,7 ${-a},4Z`) : path(c, `M${-a},-3 Q0,-1 ${a},-3 Q0,13 ${-a},-3Z`);
    fs(c, p, "#fff", 2.2); inside(c, p, () => { for (let i = -2; i < 3; i++) ln(c, 1.1, INK, i * 3.4, -8, i * 3.4, 12); ln(c, 1.1, INK, -9, 1, 9, 1); });
  }
  c.restore();
}

// ---------- hand props ----------
export const PROPS = {
  mic(c) { c.rotate(-.2); rr(c, -2.2, -6, 4.4, 20, 2, "#3b3650", 2); el(c, 0, -10, 5.2, 5.6, "#c9c6da", 2); },
  ladle(c) { ln(c, 5.6, INK, 0, 8, 0, -30); ln(c, 2.6, "#c8cede", 0, 8, 0, -30); fs(c, path(c, "M-11,-37 L11,-37 Q10,-25 0,-25 Q-10,-25 -11,-37Z"), "#dfe3ef", 2.2); },
  livephone(c) { rr(c, -8.5, -18, 17, 28, 3.5, "#191526", 2.2); rr(c, -6.5, -15, 13, 21, 2, "#39a8ff", 1.2); rr(c, -4.5, -13, 9, 4.5, 1.5, "#ff3040", 0); },
  goldfan(c) {
    fs(c, path(c, "M0,5 L-24,-22 Q0,-40 24,-22Z"), "#c91c2b", 2.4);
    fs(c, path(c, "M0,5 L-19,-18 Q0,-32 19,-18Z"), "#ffd44a", 1.8);
    for (let i = -3; i <= 3; i++) ln(c, 1.3, "#8a420c", 0, 3, i * 6.5, -24 + abs(i) * 1.4);
    el(c, 0, 4, 3, 3, "#ffd44a", 1.6);
  },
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
  angpao(c) {
    rr(c, -8, -14, 16, 22, 2.5, "#e0222e", 2.2);
    fs(c, path(c, "M-8,-12 L0,-4 L8,-12Z"), "#b81420", 1.8);
    el(c, 0, -3, 3.8, 3.8, "#ffd54a", 1.6);
  },
  stool(c) {
    rr(c, -13, -4, 26, 6, 2, "#2f8be0", 2.2);
    ln(c, 3.4, INK, -9, 2, -12, 20); ln(c, 3.4, INK, 9, 2, 12, 20);
    ln(c, 2, "#2f8be0", -9, 2, -12, 20); ln(c, 2, "#2f8be0", 9, 2, 12, 20);
    ln(c, 2.4, "#2f8be0", -10, 12, 10, 12);
  },
  coco(c) { el(c, 0, -5, 11, 11, "#7db845", 2.4); el(c, 0, -13, 6, 2.6, "#fff6dc", 1.8); ln(c, 2.4, "#ff4a5c", 1, -13, 6, -26, 10, -27); },
  money(c) { c.rotate(-.3); for (let i = 0; i < 3; i++) { rr(c, -15 + i * 2, -14 - i * 3, 28, 14, 1.5, ["#8fd0a0", "#a8dfb4", "#bfeac6"][i], 1.8); } el(c, 3, -13, 4, 4, "#4f9f6a", 1.2); },
  bag(c) { fs(c, path(c, "M-13,4 L13,4 L16,32 L-16,32Z"), "#f2a0b8", 2.2); c.strokeStyle = INK; c.lineWidth = 2.4; c.beginPath(); c.arc(0, 4, 7, PI, 0); c.stroke(); el(c, 0, 18, 4, 4, "#fff", 0); },
  suitcase(c) { rr(c, -5, 1, 10, 8, 2, null, 2.6); rr(c, -19, 8, 38, 28, 4, "#c9783a", 2.4); c.fillStyle = "#8f4c20"; c.fillRect(-12, 9, 4, 26); c.fillRect(8, 9, 4, 26); },
  bowl(c, t = 0) { fs(c, path(c, "M-14,-9 L14,-9 Q12,6 0,6 Q-12,6 -14,-9Z"), "#fffaf0", 2.2); el(c, 0, -9, 14, 4, "#e8a04a", 1.8); ln(c, 2, "#8a4a20", 2, -10, 16, -26); ln(c, 2, "#8a4a20", 5, -9, 20, -24); for (let i = -1; i < 2; i++) qd(c, 1.6, "rgba(255,255,255,.8)", i * 5, -14, i * 5 + 3 * sin(t * 4 + i), -21, i * 5, -28); },
  box(c) { rr(c, -17, -14, 34, 26, 2, "#d9a566", 2.4); c.fillStyle = "#f0d9a8"; c.fillRect(-4, -13, 8, 24); },
  clipboard(c) { rr(c, -11, -16, 22, 28, 2, "#a8683a", 2.2); c.fillStyle = "#fff"; c.fillRect(-8, -11, 16, 20); for (let i = 0; i < 4; i++) ln(c, 1.3, "#8a92a8", -6, -7 + i * 4.5, 6, -7 + i * 4.5); rr(c, -4, -19, 8, 5, 1, "#c8cede", 1.6); },
  broom(c) { ln(c, 5, INK, 4, -40, -4, 30); ln(c, 2.4, "#c99554", 4, -40, -4, 30); fs(c, path(c, "M-9,26 L2,28 L6,50 L-18,48Z"), "#e6bd6a", 2.2); },
  keys(c) { c.strokeStyle = "#ffd34d"; c.lineWidth = 2.6; c.beginPath(); c.arc(0, 2, 5, 0, 7); c.stroke(); ln(c, 3, "#ffd34d", 1, 7, 4, 20); ln(c, 3, "#ffd34d", -2, 7, -5, 18); },
  // Khmer paper umbrella, red with gold. The hand holds the stick; the top is above the head.
  leafUmbrella(c) {      // one big leaf to hide from the sun and the rain
    ln(c, 6, INK, 0, 14, -18, -112); ln(c, 3, "#8fbf55", 0, 14, -18, -112); c.save(); c.translate(-26, -40); c.scale(1.35, 1.2); fs(c, path(c, "M-46,-52 C-50,-78 -18,-96 8,-94 C36,-92 56,-74 60,-48 C48,-58 38,-58 30,-52 C22,-60 12,-62 4,-56 C-6,-62 -16,-60 -24,-53 C-32,-58 -40,-57 -46,-52Z"), "#5aa845", 2.6);
    for (const [x, y] of [[-40, -58], [-22, -62], [4, -60], [30, -60], [52, -56]]) qd(c, 2, "#8fd06a", 6, -90, (x + 6) / 2 + (x - 6) * .15, -80, x, y);
    c.restore();
  },
  umbrella(c) {
    ln(c, 5, INK, 2, 14, -22, -118); ln(c, 2.6, "#c98d4a", 2, 14, -22, -118); c.save(); c.translate(-22, 0);
    const p = path(c, "M-78,-104 Q-66,-142 0,-152 Q66,-142 78,-104 Q65,-112 52,-104 Q39,-112 26,-104 Q13,-112 0,-104 Q-13,-112 -26,-104 Q-39,-112 -52,-104 Q-65,-112 -78,-104Z");
    fs(c, p, "#c8242f", 0); inside(c, p, () => { for (let i = -2; i < 3; i += 2) fs(c, path(c, `M0,-154 L${i * 26 - 13},-98 L${i * 26 + 13},-98Z`), "#e2503c", 0); c.strokeStyle = "#ffcf4a"; c.lineWidth = 3; c.beginPath(); c.ellipse(0, -96, 74, 30, 0, PI, 2 * PI); c.stroke(); for (let i = -5; i < 6; i++) el(c, i * 13, -122 + abs(i) * 1.7, 2, 2, "#ffcf4a", 0); });
    for (const q of [-52, -26, 0, 26, 52]) qd(c, 1.6, "rgba(40,6,20,.6)", 0, -152, q * .72, -134, q, -104);
    fs(c, p, null, 2.6); el(c, 0, -154, 3.4, 4.6, "#ffcf4a", 2); c.restore();
  },
  drinkCan(c) {
    rr(c, -6.5, -16, 13, 22, 3, "#1ca68a", 2.2);
    c.fillStyle = "#ffd64a"; c.fillRect(-5.2, -9, 10.4, 6);
    el(c, 0, -16, 6, 2.2, "#dce4f0", 1.8);
    el(c, -2.5, -2, 1.2, 1.6, "#b8f4ff", 0);
  },
  icedCup(c) {
    fs(c, path(c, "M-7,-14 L7,-14 L5.5,7 Q0,9 -5.5,7Z"), "#c97b42", 2.2);
    el(c, 0, -14, 7.2, 2.4, "#fff6eb", 1.8);
    ln(c, 2.4, "#24a87c", 1, -14, 5, -26);
  },
  twoTeas(c) {
    // Carrier with two warm sweet milk tea cups Lina brings for Songha!
    for (const dx of [-8, 8]) {
      fs(c, path(c, `M${dx - 6},-12 L${dx + 6},-12 L${dx + 4.5},8 L${dx - 4.5},8Z`), "#e8a86a", 2.1);
      el(c, dx, -12, 6, 2.2, "#fff5e8", 1.6);
      ln(c, 2.2, "#ff6b98", dx + 1, -12, dx + 4, -22);
    }
    rr(c, -15, 1, 30, 9, 2.5, "#f4d4a8", 2.1);
  },
  tissues(c) {
    rr(c, -13, -7, 26, 15, 3, "#ff7fa8", 2.2);
    fs(c, path(c, "M-5,-7 Q-8,-20 0,-18 Q8,-22 7,-7Z"), "#ffffff", 2);
  },
  laptopOpen(c) {
    rr(c, -18, -3, 36, 6, 2, "#cfd4e2", 2.2);
    fs(c, path(c, "M-16,-3 L-19,-26 L17,-26 L15,-3Z"), "#282c42", 2.2);
    fs(c, path(c, "M-13,-6 L-15,-23 L14,-23 L12,-6Z"), "#4cb4ff", 1.2);
    ln(c, 1.8, "#ffe47a", -10, -18, 8, -18);
    ln(c, 1.8, "#7ef5a8", -10, -13, 5, -13);
  },
  // Badminton racket: the hand holds the grip, the head is above it
  racket(c) {
    c.rotate(.18); ln(c, 7, INK, 0, 9, 0, -6); ln(c, 4, "#1d7a4f", 0, 8, 0, -5); ln(c, 4.6, INK, 0, -6, 0, -27); ln(c, 2, "#dfe3ef", 0, -6, 0, -27);
    el(c, 0, -42, 12.5, 16, "rgba(255,255,255,.35)", 5.4); c.save(); c.beginPath(); c.ellipse(0, -42, 11, 14.5, 0, 0, 7); c.clip();
    for (let i = -2; i < 3; i++) ln(c, .9, "#fff", i * 4.4, -58, i * 4.4, -26); for (let i = -3; i < 4; i++) ln(c, .9, "#fff", -12, -42 + i * 4.4, 12, -42 + i * 4.4);
    c.restore(); c.strokeStyle = "#e8483f"; c.lineWidth = 2.6; c.beginPath(); c.ellipse(0, -42, 12.5, 16, 0, 0, 7); c.stroke();
  },
  phone(c) { rr(c, -7, -16, 14, 24, 3, "#2f8de0", 2.2); el(c, -3, -12, 1.6, 1.6, "#cfe6ff", 1); },
  phoneCam(c, t = 0) {
    rr(c, -12, -10, 24, 15, 3, "#1a1728", 2.2);
    rr(c, -9, -7.5, 18, 10, 1.5, "#42aaff", 1.2);
    el(c, 7, -5, 2, 2, "#ffe57a", 0);
  },
  sparkler(c, t = 0) {
    ln(c, 2.2, "#5a5468", 0, 8, 0, -24);
    for (let i = 0; i < 8; i++) {
      const a = t * 9 + i * PI / 4, r = 6 + 6 * ((t * 5 + i * .37) % 1);
      ln(c, 2, i % 2 ? "#ffe87a" : "#ff9ec4", 0, -24, r * cos(a), -24 + r * sin(a));
    }
    el(c, 0, -24, 3.6, 3.6, "#fffbe0", 0);
  },
  corn(c) { ln(c, 3, "#c99554", 0, 12, 0, -4); el(c, 0, -15, 6, 13, "#ffcf33", 2.2); for (let y = -24; y < -5; y += 5) for (let x = -3; x < 4; x += 3) el(c, x, y, .9, .9, "#d28d10", 0); },
  skewer(c) { ln(c, 2.4, "#d4a464", 0, 10, 0, -24); for (let y = -20; y <= -6; y += 7) el(c, 0, y, 5, 3.8, "#b0481e", 1.8); },
  stoolRed(c) {
    rr(c, -13, -4, 26, 6, 2, "#e2476f", 2.2);
    ln(c, 3.4, INK, -9, 2, -12, 20); ln(c, 3.4, INK, 9, 2, 12, 20);
    ln(c, 2, "#e2476f", -9, 2, -12, 20); ln(c, 2, "#e2476f", 9, 2, 12, 20);
  },
  tray(c) {
    rr(c, -18, -3, 36, 6, 2, "#c6ccd8", 2.2);
    rr(c, -11, -18, 9, 15, 2, "#1ca68a", 2);
    rr(c, 2, -18, 9, 15, 2, "#ffb02e", 2);
  },
  book(c) { rr(c, -10, -14, 20, 24, 2.5, "#2f6fd6", 2.2); c.fillStyle = "#fff"; c.fillRect(-7, -10, 14, 5); },
  flower(c) { ln(c, 2.4, "#2f8f4a", 0, 8, 0, -8); for (let i = 0; i < 6; i++) el(c, 5 * cos(i * 1.05), -13 + 5 * sin(i * 1.05), 4, 4, "#ff8fb8", 1.6); el(c, 0, -13, 3, 3, "#ffd34d", 1.4); },
  wok(c, t = 0) {
    ln(c, 5.8, INK, -8, 3, 2, -2);
    ln(c, 3.0, "#b86d32", -8, 3, 2, -2);
    fs(c, path(c, "M-1,-7 L33,-7 Q30,9 16,9 Q2,9 -1,-7Z"), "#2e2b3c", 2.4);
    el(c, 16, -7, 17, 4.6, "#4d4860", 2.0);
    const hop = abs(sin(t * 12)) * 6.0;
    // Seared Lok Lak beef cubes, tomato slice, crisp lettuce & sunny-side-up fried egg!
    el(c, 24, -8, 4.2, 2.6, "#48bf5c", 1.3);
    el(c, 7, -8, 3.8, 2.4, "#eb3c34", 1.3);
    for (const [dx, dy, col] of [[9, -9, "#7d2c18"], [15, -10 - hop * .6, "#9e3c1f"], [22, -9, "#7d2c18"], [12, -12 - hop, "#8f3219"], [19, -12 - hop * .8, "#b04522"]]) {
      rr(c, dx - 3.0, dy - 2.4, 6.0, 4.8, 1.4, col, 1.6);
    }
    el(c, 16, -11 - hop * .45, 5.5, 3.1, "#fffaf0", 1.4);
    el(c, 16, -11.5 - hop * .45, 2.5, 1.8, "#ffbf24", 1.0);
    // Dancing wok flames + rising steam!
    const f1 = 1 + .35 * sin(t * 18), f2 = 1 + .35 * cos(t * 15);
    fs(c, path(c, `M5,-12 Q9,${-25 * f1} 14,-14 Q17,${-30 * f2} 21,-14 Q24,${-23 * f1} 28,-12 Q16,-10 5,-12Z`), "#ff7020", 1.6);
    fs(c, path(c, `M10,-12 Q16,${-22 * f2} 19,-14 Q22,${-19 * f1} 24,-12Z`), "#ffe052", 0);
    for (let i = -1; i <= 1; i++) {
      const ph = sin(t * 7 + i * 2) * 2.2;
      qd(c, 1.6, "rgba(255,255,255,.8)", 16 + i * 6, -21, 16 + i * 6 + ph, -29, 16 + i * 6 - ph, -37);
    }
  },
  wokEmpty(c, t = 0) {
    ln(c, 5.8, INK, -8, 3, 2, -2);
    ln(c, 3.0, "#b86d32", -8, 3, 2, -2);
    fs(c, path(c, "M-1,-7 L33,-7 Q30,9 16,9 Q2,9 -1,-7Z"), "#2e2b3c", 2.4);
    el(c, 16, -7, 17, 4.6, "#3b374a", 2.0);
    // Sad tiny curls of grey smoke from the empty pan!
    for (let i = -1; i <= 1; i += 2) {
      const ph = sin(t * 4 + i) * 3.5;
      qd(c, 2.0, "rgba(220,224,238,.78)", 16 + i * 4, -12, 16 + i * 4 + ph, -24, 16 + i * 4 - ph, -36);
    }
  },
  spatula(c) {
    // Shiny Cambodian street-food wok spatula (វែកឆា)
    ln(c, 5.2, INK, 0, 8, 0, -24);
    ln(c, 2.6, "#d4dce8", 0, 8, 0, -24);
    rr(c, -3.2, 2, 6.4, 11, 2, "#b86d32", 2);
    fs(c, path(c, "M-9,-36 L9,-36 L6,-22 L-6,-22Z"), "#e4eaf4", 2.2);
    ln(c, 1.5, "#ffffff", -5, -33, 5, -33);
  },
};

// ---------- cast looks ----------
export const LOOKS = {
  songha: { a: 29, b: 24, w: 24, n: 50, leg: 46, hair: "quiff", hairC: "#241c30", hat: "phones", top: "#f2702a", pat: "none", polo: true, low: "shorts", lowC: "#2f6fd6", lowP: ["flowers", "#fff"], badge: true, scarf: "#2a58b8", ears: true, brow: 4.2 },
  lina: { a: 24, b: 24, w: 18, n: 48, leg: 46, hair: "linaHair", hairC: "#24172b", top: "#f8d4e8", pat: ["dots", "#fff4fa"], collar: "#fff", low: "skirt", lowC: "#2c3468", lash: true, blush: true, bag: "#fff5ec", earring: true, brow: 3.0 },
  hour: { a: 22, b: 29, w: 18, n: 56, leg: 54, hair: "bowl", hairC: "#3a2418", hat: "bucket", top: "#7b45c4", pat: ["bananas", "#ffd84a"], low: "shorts", lowC: "#36b59a", lowP: ["stripes", "#bff0df"], eye: 8, ears: true, brow: 3, bag: "#e8443f" },
  uncle: { a: 27, b: 24, w: 26, n: 52, leg: 44, hair: "bald", hairC: "#2c2434", hat: "krama", top: "#f7ecd6", pat: ["stripes", "#d8483f"], apron: "#2c5f9e", low: "shorts", lowC: "#3a344a", stache: true, ears: true, brow: 4.2 },
  dara: { a: 26, b: 24, w: 21, n: 50, leg: 46, hair: "bowl", hairC: "#231c2e", top: "#fffaf2", pat: "none", polo: true, low: "shorts", lowC: "#233c78", shoe: "#e2423a", ears: true, brow: 3.6 },
  nita: { a: 24, b: 24, w: 18, n: 48, leg: 46, hair: "long", hairC: "#24192b", top: "#5c6bc0", pat: "none", collar: "#fff", low: "skirt", lowC: "#2a2846", glasses: true, lash: true, blush: true, brow: 3.0 },
  teacher: { a: 25, b: 25, w: 20, n: 52, leg: 46, hair: "bun", hairC: "#2b1c2a", top: "#fffaf0", pat: "none", collar: "#d9c9a8", low: "sampot", lowC: "#1f4fa0", glasses: true, lash: true, blush: true, pearls: true },
  student: { a: 24, b: 23, w: 19, n: 46, leg: 44, hair: "spiky", hairC: "#231b2c", top: "#ffffff", pat: "none", collar: "#d0d8ec", low: "shorts", lowC: "#1d356b", badge: true, ears: true, brow: 3.4 },
};
{
  const tops = ["#4f9fe0", "#f0564c", "#36b28a", "#ffb638", "#b06be0", "#ff7fa8", "#8fbf3f", "#e07a3a"];
  const pats = [["stripes", "#fff4e0"], ["hearts", "#fff0f0"], ["checks", "#ffffff"], ["dots", "#fffbe0"], ["flowers", "#fff"], ["bars", "#fff0d8"], "none", ["bananas", "#fff3a8"]];
  const hair = ["bowl", "long", "quiff", "bun", "spiky", "long", "bowl", "perm"];
  const hats = [0, 0, "cap", 0, 0, 0, "party", 0, 0, 0, "party", 0, 0, "cap", 0, 0];
  const cols = ["#241c30", "#3a2218", "#2b1c2a", "#4a2c20", "#36283e"];
  for (let i = 0; i < 16; i++) {
    const g = i % 2 === 1;
    LOOKS["c" + i] = {
      a: 21 + (i * 7) % 7, b: 21 + (i * 5) % 6, w: 16 + (i * 11) % 9, n: 44 + (i * 13) % 10, leg: 38 + (i * 17) % 12,
      hair: g ? (i % 4 === 1 ? "long" : "bun") : hair[i % 8], hairC: cols[(i * 3) % 5], hat: hats[i] || null, top: tops[(i * 5) % 8], pat: pats[(i * 3 + 1) % 8],
      low: g ? "skirt" : "shorts", lowC: ["#2a3f7c", "#7a2f6c", "#39524f", "#a8324a", "#2a4f9a"][i % 5],
      lash: g, blush: g, glasses: i === 6 || i === 11, ears: !g,
    };
  }
}
LOOKS.waiter = { ...LOOKS.student, badge: false, apron: "#7a1f2c" };
// ---------- more people ----------
Object.assign(LOOKS, {
  // from the festival stories
  mc: { a: 26, b: 23, w: 25, n: 52, leg: 46, hair: "bald", hairC: "#241c30", top: "#ffc93a", pat: ["dots", "#fff1a8"], bow: "#d8243c", low: "sampotman", lowC: "#7a1f3c", lowP: ["phamuong", "#f4bd3c"], stache: true, ears: true },
  mae: { a: 27, b: 24, w: 28, n: 52, leg: 38, hair: "perm", hairC: "#3b2330", top: "#e2457c", pat: ["flowers", "#ffe9f2"], low: "sampot", lowC: "#4a2a7c", lowP: ["phamuong", "#e9c24d"], apron: "#fff4da", lash: true, brow: 4.4, earring: true },
  grandma: { a: 24, b: 21, w: 19, n: 42, leg: 30, hair: "bowl", hairC: "#d9d4e0", hat: "krama", top: "#fbf6ee", pat: "none", sash: "#c9a24a", low: "sampot", lowC: "#3c3348", lowP: ["bars", "#5c5068"], old: true, browC: "#a79fb4", brow: 2.8 },
  kid1: { a: 22, b: 20, w: 15, n: 32, leg: 24, hair: "tails", hairC: "#2b1c2a", top: "#ffd23f", pat: ["dots", "#ff6f91"], low: "skirt", lowC: "#ff6f91", lash: true, blush: true },
  kid2: { a: 21, b: 20, w: 14, n: 31, leg: 24, hair: "bowl", hairC: "#241c30", top: "#36a0e0", pat: ["stripes", "#e8f6ff"], low: "shorts", lowC: "#e8443f", hat: "party", ears: true },
  drum: { a: 25, b: 23, w: 21, n: 50, leg: 46, hair: "bowl", hairC: "#241c30", top: "#2f9e6a", pat: ["checks", "#d6f4e0"], low: "sampotman", lowC: "#24478f", lowP: ["phamuong", "#f4bd3c"], stache: true, ears: true },
  aps: { a: 21, b: 22, w: 14, n: 50, leg: 50, hair: "crown", hairC: "#241c30", top: "#f2b63a", pat: ["phamuong", "#c23a2c"], low: "sampot", lowC: "#c8283f", lowP: ["phamuong", "#ffd768"], lash: true, blush: true, sashG: true },
  // from the first cartoon kit, drawn again in this style
  meng: { a: 25, b: 24, w: 20, n: 51, leg: 48, hair: "spiky", hairC: "#2a1c1c", top: "#2fa567", pat: "none", zip: true, low: "pants", lowC: "#3a3a4c", shoe: "#ffd23f", ears: true, brow: 4 },
  bro: { a: 25, b: 24, w: 21, n: 52, leg: 47, hair: "side", hairC: "#1c1826", top: "#2b2836", pat: "none", chain: true, low: "pants", lowC: "#4a4660", shoe: "#ffffff", shades: true, ears: true, brow: 4 },
  auntie: { a: 26, b: 23, w: 26, n: 50, leg: 40, hair: "bun", hairC: "#33212b", top: "#2fa39a", pat: ["flowers", "#eafff6"], low: "sampot", lowC: "#7a2f4c", lowP: ["phamuong", "#f4bd3c"], lash: true, earring: true, brow: 3.8 },
  sophea: { a: 24, b: 24, w: 17, n: 48, leg: 46, hair: "long", hairC: "#3b2418", top: "#ffd76a", pat: ["hearts", "#fff8dc"], low: "skirt", lowC: "#3f8f6a", lash: true, blush: true, earring: true, brow: 3 },
  // new people
  grandpa: { a: 24, b: 22, w: 19, n: 44, leg: 34, hair: "bald", hairC: "#dcd8e4", top: "#f4efe2", pat: "none", collar: "#fff", low: "sampotman", lowC: "#5a4634", lowP: ["checks", "#8a7458"], stache: true, old: true, glasses: true, ears: true, browC: "#a79fb4", brow: 4 },
  doctor: { a: 25, b: 24, w: 21, n: 52, leg: 46, hair: "side", hairC: "#241c30", top: "#9fd4ea", pat: "none", coat: "#ffffff", steth: true, low: "pants", lowC: "#35507c", glasses: true, ears: true, brow: 3.4, shoe: "#3a3444" },
  nurse: { a: 24, b: 24, w: 18, n: 48, leg: 46, hair: "bun", hairC: "#2b1c2a", hat: "nursecap", top: "#8fdccb", pat: "none", collar: "#fff", low: "skirt", lowC: "#8fdccb", lash: true, blush: true, brow: 3 },
  seller: { a: 25, b: 23, w: 23, n: 49, leg: 40, hair: "bun", hairC: "#33212b", hat: "nonla", top: "#8a5cc4", pat: ["dots", "#e6d6ff"], apron: "#ffcf4a", low: "sampot", lowC: "#34507a", lash: true, brow: 3.6 },
  farmer: { a: 25, b: 23, w: 21, n: 51, leg: 45, hair: "bowl", hairC: "#241c30", hat: "straw", top: "#5a86b8", pat: ["stripes", "#7aa2cf"], scarf: "#c8242f", low: "shorts", lowC: "#5c4a38", stache: true, ears: true, brow: 3.8 },
  driver: { a: 26, b: 24, w: 24, n: 51, leg: 45, hair: "bowl", hairC: "#241c30", hat: "helmet", top: "#36506f", pat: "none", vest: "#ff8a2a", low: "pants", lowC: "#3a3a4c", stache: true, ears: true, brow: 4 },
  boss: { a: 26, b: 25, w: 27, n: 53, leg: 45, hair: "side", hairC: "#2a2630", top: "#ffffff", pat: "none", coat: "#33405f", tie: "#c8283f", low: "pants", lowC: "#33405f", shoe: "#2a1c1c", ears: true, brow: 4.4 },
  guard: { a: 25, b: 24, w: 24, n: 52, leg: 47, hair: "bowl", hairC: "#241c30", hat: "guardcap", top: "#4f79b0", pat: "none", tie: "#24406f", pocket: true, low: "pants", lowC: "#24406f", shoe: "#2a2230", ears: true, stache: true, brow: 4 },
  groom: { a: 25, b: 24, w: 20, n: 52, leg: 47, hair: "quiff", hairC: "#241c30", top: "#f4c04a", pat: ["phamuong", "#fff0b8"], sash: "#c8283f", low: "sampotman", lowC: "#a8243c", lowP: ["phamuong", "#ffd768"], ears: true, brow: 3.6 },
  bride: { a: 24, b: 24, w: 17, n: 50, leg: 48, hair: "crown", hairC: "#241c30", top: "#f2b63a", pat: ["phamuong", "#c23a2c"], sashG: true, low: "gown", lowC: "#c8283f", lowP: ["phamuong", "#ffd768"], lash: true, blush: true, earring: true, brow: 3 },
  barista: { a: 24, b: 24, w: 18, n: 49, leg: 47, hair: "messy", hairC: "#3a2218", top: "#f6f1e6", pat: "none", collar: "#fff", apron: "#3f6b58", low: "pants", lowC: "#3a3444", ears: true, brow: 3.2 },
  chef: { a: 26, b: 24, w: 26, n: 51, leg: 42, hair: "bowl", hairC: "#241c30", hat: "chef", top: "#ffffff", pat: "none", bow: "#d8243c", apron: "#f4efe6", low: "pants", lowC: "#4a4a5c", stache: true, ears: true, brow: 4.2 },
  leap: { a: 25, b: 24, w: 20, n: 52, leg: 49, hair: "steav", hairC: "#f4c44e", top: "#3b3e52", longSleeve: "#5c6078", pat: "none", steavTop: true, redBelt: true, low: "shorts", lowC: "#2e5da8", lowP: ["rips", "#d6ecff"], shoe: "#3588e6", ears: true, brow: 4.0 },
  longheng: { a: 25, b: 24, w: 21, n: 51, leg: 47, hair: "messy", hairC: "#201828", hat: "bandana", top: "#169c92", pat: ["dots", "#ffe570"], collar: "#fff6e0", low: "shorts", lowC: "#2a3350", shoe: "#e8483f", ears: true, brow: 3.8 },
});
LOOKS.kid = LOOKS.kid1; LOOKS.kidboy = LOOKS.kid2;
// Skin for the 3D people. The 2D people are white like paper.
const TAN = ["#eab68c", "#d99e72", "#e4ad84", "#c98a60", "#f0c09a"]; Object.keys(LOOKS).forEach((n, i) => { LOOKS[n].tan = TAN[i * 3 % 5]; });
export const height = L => L.leg + L.n + 2 * L.b - 8;

// ---------- poses ----------
export const POSE = {
  mic: { L: [-7, 38, 7], R: [-13, 6, 14] },
  shout: { L: [-26, -20, 7], R: [-13, 5, 14] },
  face: { L: [-6, -23, 11], R: [6, -23, 11] },
  sompeah: { L: [14, 2, 13], R: [-14, 2, 13] },
  hero: { L: [2, 26, 20], R: [28, -24, 8] },
  carry: { L: [8, -40, 10], R: [-8, -40, 10] },
  backache: { L: [16, 34, 16], R: [22, -10, 6] },
  whisper: { L: [-7, 38, 7], R: [2, -20, 16] },
  dance1: { L: [-23, -13, -8], R: [22, 8, -9] },
  dance2: { L: [-22, 8, -9], R: [23, -13, -8] },
  push: { L: [22, 2, 7], R: [30, 2, 7] },
  cross: { L: [20, 20, 13], R: [-20, 18, 13] }, count: { L: [14, 20, 12], R: [-6, 6, 14] }, eat: { L: [12, 16, 12], R: [-8, -8, 15] }, scold: { L: [2, 28, 20], R: [30, -20, 5] }, ears: { L: [-5, -22, 13], R: [5, -22, 13] }, sleep: { L: [14, 30, 10], R: [-12, 30, 10] }, drive: { L: [12, 12, 10], R: [-12, 12, 10] },
  rest: { L: [-7, 38, 7], R: [7, 38, 7] },
  hips: { L: [2, 28, 20], R: [-2, 28, 20] },
  listen: { L: [-16, -27, 13], R: [12, 8, 13] },
  listen2: { L: [-16, -27, 13], R: [16, -27, 13] },
  sampeah: { L: [13, 6, 15], R: [-13, 6, 15] }, umb: { L: [-7, 38, 7], R: [18, 10, 9] }, umbGive: { L: [-7, 38, 7], R: [-42, 4, 6] }, umbOut: { L: [-7, 38, 7], R: [22, 6, 8] }, table: { L: [-14, 24, 8], R: [14, 24, 8] }, reachL: { L: [-40, -2, 2], R: [7, 38, 7] }, chest: { L: [17, 14, 13], R: [-15, 10, 14] },
  pray: { L: [12, -5, 16], R: [-12, -5, 16] },
  reach: { L: [-7, 38, 7], R: [38, -4, 2] },
  heart: { L: [-6, 42, 5], R: [-14, 5, 15] },
  wipe1: { L: [-7, 38, 7], R: [-1, -9, 17] },
  wipe2: { L: [0, -9, 17], R: [0, -9, 17] },
  cover: { L: [-13, -17, 13], R: [13, -17, 13] },
  knees: { L: [13, 24, 11], R: [-13, 24, 11] },
  pout: { L: [12, 24, 15], R: [-12, 24, 15] },
  type: { L: [12, 26, 12], R: [-12, 26, 12] },
  toast: { L: [-7, 38, 7], R: [26, -18, 8] },
  sip: { L: [-7, 38, 7], R: [-6, -16, 16] },
  photo: { L: [12, -16, 12], R: [-12, -16, 12] },
  heartL: { L: [-10, -40, 12], R: [22, -40, 10] },
  heartR: { L: [-22, -40, 10], R: [10, -40, 12] },
  wipe: { L: [-7, 38, 7], R: [-10, -24, 14] },
  cheer: { L: [-24, -38, 5], R: [24, -38, 5] },
  up: { L: [-15, -44, 7], R: [15, -44, 7] },
  stop: { L: [-32, -9, 4], R: [32, -9, 4] },
  point: { L: [-7, 38, 7], R: [34, -10, 3] },
  pointL: { L: [-34, -10, 3], R: [7, 38, 7] },
  pointUp: { L: [-7, 38, 7], R: [16, -38, 8] },
  shrug: { L: [-26, 6, -9], R: [26, 6, -9] },
  think: { L: [14, 24, 12], R: [-11, -4, 16] },
  head: { L: [-1, -34, 19], R: [1, -34, 19] },
  phone: { L: [-7, 38, 7], R: [12, 2, 13] },
  hold: { L: [-7, 38, 7], R: [16, 12, 9] },
  holdL: { L: [-16, 12, 9], R: [7, 38, 7] },
  offer: { L: [-12, 24, 9], R: [28, 4, 6] },
  offerL: { L: [-28, 4, 6], R: [12, 24, 9] },
  slump: { L: [-5, 44, 4], R: [5, 44, 4] },
  run: { L: [-17, 14, 9], R: [17, 14, 9] },
  wave: { L: [-7, 38, 7], R: [18, -40, 8] },
  beg: { L: [15, 6, 13], R: [-15, 6, 13] },
  vow: { L: [-7, 38, 7], R: [12, -38, 12] },
  hairflip: { L: [-2, 26, 16], R: [20, -48, 12] },
  steav1: { L: [10, 8, 14], R: [34, -10, 12] },
  steav2: { L: [-34, -10, 12], R: [-10, 8, 14] },
  steavUp: { L: [-2, 26, 16], R: [26, -42, 10] },
  cook: { L: [-16, 10, 12], R: [12, 6, 12] },
  cookToss: { L: [-22, -14, 10], R: [14, -14, 12] },
};
export function blend(a, b, u) { const f = (p, q) => p.map((v, i) => mix(v, q[i], u)); return { L: f(a.L, b.L), R: f(a.R, b.R) }; }

// Details on the front of the body. Also painted on the 3D body.
export function dress(c, L, w, sh, hip) {
  if (L.coat) { for (const q of [-1, 1]) fs(c, path(c, `M${q * 7},${sh} L${q * w * 1.25},${sh - 2} L${q * w * 1.3},${hip + 8} L${q * 5},${hip + 8} L${q * 9},${sh + 22}Z`), L.coat, 2.2); }
  if (L.tie) { fs(c, path(c, `M-3.5,${sh + 6} L3.5,${sh + 6} L2.4,${sh + 11} L5,${hip - 9} L0,${hip - 3} L-5,${hip - 9} L-2.4,${sh + 11}Z`), L.tie, 1.8); }
  if (L.chain) { c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.ellipse(0, sh + 2, 12, 16, 0, .15, PI - .15); c.stroke(); c.strokeStyle = "#ffcf3a"; c.lineWidth = 3.4; c.stroke(); el(c, 0, sh + 19, 4.5, 4.5, "#ffcf3a", 1.6); }
  if (L.steth) { c.strokeStyle = "#3a4660"; c.lineWidth = 2.8; c.beginPath(); c.moveTo(-9, sh + 2); c.quadraticCurveTo(-8, sh + 24, 2, sh + 24); c.quadraticCurveTo(10, sh + 22, 9, sh + 2); c.stroke(); el(c, 3, sh + 29, 3.6, 3.6, "#c8cede", 1.6); }
  if (L.vest) { for (const q of [-1, 1]) fs(c, path(c, `M${q * 5},${sh} L${q * w * 1.25},${sh} L${q * w * 1.25},${hip} L${q * 4},${hip}Z`), L.vest, 2); c.fillStyle = "#fff3a0"; c.fillRect(-w * 1.2, hip - 17, w * 2.4, 4.5); }
  if (L.zip) { ln(c, 2, INK, 0, sh + 4, 0, hip); ln(c, 3, "#fff", -w, hip - 4, w, hip - 4); }
  if (L.pocket) { rr(c, 4, sh + 16, 9, 9, 1.5, null, 1.6); ln(c, 2.2, "#2a62c8", 8, sh + 12, 8, sh + 19); }
  if (L.steavTop) {
    // Cool two-tone streetwear sweatshirt graphic + Bro V emblem + collar trim
    fs(c, path(c, `M${-w * 1.05},${sh + 22} Q0,${sh + 14} ${w * 1.05},${sh + 26} L${w * 1.05},${sh + 37} Q0,${sh + 29} ${-w * 1.05},${sh + 35}Z`), "#5c6078", 0);
    ln(c, 5.2, INK, -9, sh + 12, 0, sh + 28, 9, sh + 12);
    ln(c, 3.2, "#ffe066", -9, sh + 12, 0, sh + 28, 9, sh + 12);
    ln(c, 1.4, "#ffffff", -6.5, sh + 12, 0, sh + 24, 6.5, sh + 12);
    qd(c, 2.4, "#7a809c", -9, sh + 2, 0, sh + 8, 9, sh + 2);
  }
}

function drawPerson(c, L, s) {
  const t = s.t || 0, step = s.step ?? 0, m = s.move || 0, bob = abs(sin(step)) * 3.6 * m + (s.beat || 0) * 2.2, breath = sin(t * 1.9 + (s.id || 0)) * .5;
  const hip = -L.leg - bob + (s.sit ? 16 : 0) + (s.crouch || 0) * (L.leg - 13), sh = hip - L.n + 8, sq = s.squash || 0, pose = s.pose || POSE.rest, hx = s.hands || {};
  c.lineCap = c.lineJoin = "round"; c.save(); c.scale(1 + sq * .5, 1 - sq); const side = s.dir || 0;

  // legs & sandals/shoes
  for (const q of [-1, 1]) {
    const a = step + (q > 0 ? PI : 0), kick = m * sin(a), lift = m * max(0, cos(a)) * 9;
    const fx = q * (L.w * .46) + kick * 15 * (side || .15) + (s.stance || 0) * q * 9 + (s.crouch || 0) * q * 17, fy = -lift;
    qd(c, 5.4, INK, q * L.w * .40, hip - 5, (q * L.w * .40 + fx) / 2 + (side || q * .5) * 5 * (lift / 9 + (s.sit ? 1.8 : .1)), (hip + fy) / 2, fx, fy - 3);
    const d = side || q * .75;
    c.save(); c.translate(fx, fy); c.rotate(-kick * .25 * (side || 0));
    fs(c, path(c, `M${-5 * d},-1 Q${-6 * d},-4 0,-4 L${9 * d},-3 Q${14 * d},-2 ${13 * d},1 L${-5 * d},1Z`), L.shoe || "#8a8296", 2);
    qd(c, 2, "#f4f0ff", 1 * d, -3.6, 6 * d, -6, 8 * d, -2);
    c.restore();
  }

  c.save(); c.translate(0, hip); c.rotate(s.lean || 0); c.translate(0, -hip);
  const w = L.w, low = s.sit && /gown|sampot$/.test(L.low) ? "skirt" : L.low, y0 = hip - 13, y1 = low === "sampot" ? hip + L.leg * .55 : low === "skirt" ? hip + 12 : low === "gown" ? -6 : low === "pants" ? -L.leg * .16 : hip + 14, sway = m * sin(step) * 2.5;
  const pl = low === "pants" && !s.sit ? path(c, `M${-w * .93},${y0} L${w * .93},${y0} L${w * .86},${y1} L${w * .14},${y1} L0,${hip + 6} L${-w * .14},${y1} L${-w * .86},${y1}Z`) : low === "sampotman" ? path(c, `M${-w * .93},${y0} L${w * .93},${y0} C${w * 1.32},${hip + 5} ${w},${y1 + 3} ${w * .5},${y1} Q0,${y1 - 9} ${-w * .5},${y1} C${-w},${y1 + 3} ${-w * 1.32},${hip + 5} ${-w * .93},${y0}Z`) : low === "shorts" || low === "pants" ? path(c, `M${-w * .93},${y0} L${w * .93},${y0} L${w * 1.03},${y1} L${w * .16},${y1} L0,${y1 - 9} L${-w * .16},${y1} L${-w * 1.03},${y1}Z`)
    : path(c, `M${-w * .92},${y0} L${w * .92},${y0} L${w * (low === "skirt" ? 1.24 : low === "gown" ? 1.5 : .86) + sway},${y1} Q0,${y1 + 4} ${-w * (low === "skirt" ? 1.24 : low === "gown" ? 1.5 : .86) + sway},${y1}Z`);
  fs(c, pl, L.lowC, 0);
  if (L.lowP) inside(c, pl, () => { c.save(); c.translate(0, hip + 40); PAT[L.lowP[0]](c, L.lowP[1]); c.restore(); });
  shade(c, pl, -w, y0, w, y1); fs(c, pl, null);

  const S = q => [q * w * .78, sh + 15];
  const arm = q => {
    const [ax, ay] = S(q), P = q < 0 ? pose.L : pose.R, x = ax + P[0], y = ay + P[1], mx = (ax + x) / 2, my = (ay + y) / 2, dx = x - ax, dy = y - ay, l = hypot(dx, dy) || 1;
    let nx = -dy / l, ny = dx / l; if (nx * q < 0) { nx = -nx; ny = -ny; }
    const ex = mx + nx * P[2] * 1.5, ey = my + ny * P[2] * 1.5;
    qd(c, 5.4, INK, ax, ay, ex, ey, x, y);
    if (L.longSleeve) {
      // Full streetwear raglan long sleeve cleanly wrapping the arm down to the wrist cuff!
      const sx = mix(ex, x, .78), sy = mix(ey, y, .78);
      qd(c, 11.4, INK, ax, ay, ex, ey, sx, sy);
      qd(c, 7.0, L.longSleeve, ax, ay, ex, ey, sx, sy);
      qd(c, 3.0, "#3b3e52", mix(ex, x, .68), mix(ey, y, .68), mix(ex, x, .74), mix(ey, y, .74), sx, sy);
    } else {
      fs(c, path(c, `M${ax - q * 5},${ay - 9} Q${ax + q * 5},${ay - 6} ${mix(ax, ex, .52) + 5.4 * q * cos(atan2(ey - ay, ex - ax) - PI / 2)},${mix(ay, ey, .52) + 5.4 * q * sin(atan2(ey - ay, ex - ax) - PI / 2)} L${mix(ax, ex, .52) - 5.4 * q * cos(atan2(ey - ay, ex - ax) - PI / 2)},${mix(ay, ey, .52) - 5.4 * q * sin(atan2(ey - ay, ex - ax) - PI / 2)} Q${ax - q * 1},${ay + 7} ${ax - q * 5},${ay + 4}Z`), L.top, 2.2);
    }
    const pr = q < 0 ? hx.L : hx.R;
    c.save(); c.translate(x, y);
    if (pr && PROPS[pr]) { c.save(); if (hx.rot) c.rotate(hx.rot * q); PROPS[pr](c, t); c.restore(); }
    const an = atan2(y - ey, x - ex);
    el(c, 0, 0, 5.8, 5, L.skin || "#fff", 2.2, an);
    ln(c, 2, INK, 2 * cos(an - 1.5), 2 * sin(an - 1.5), 6.5 * cos(an - 1), 6.5 * sin(an - 1));
    c.restore();
  };
  if (s.back) { arm(-1); arm(1); }

  // Draw long back-hair behind torso so Lina & Nita's blouses stay 100% crisp and visible!
  const h = { a: L.a, b: L.b }, hy = sh - L.b + 7 + (s.headY || 0) + breath * .8;
  const Hr = HAIR[L.hair];
  if (Hr.behind && !s.back) {
    c.save(); c.translate((s.headX || 0) + (s.lean || 0) * 8, hy); c.rotate((s.tilt || 0) + m * sin(step) * .035);
    Hr.behind(c, h, L.hairC);
    c.restore();
  }

  if (s.wind) { const W = s.wind, f = i => 5 * sin(t * 9 - i * 1.1) * i / 5, a = [], b = []; for (let i = 0; i < 7; i++) { const x = W * (-12 - i * 9), y = sh + 4 + i * 1.5 + f(i); a.push([x, y - 6]); b.unshift([x, y + 6]); } const q = new Path2D(); [...a, ...b].forEach(([x, y], i) => i ? q.lineTo(x, y) : q.moveTo(x, y)); q.closePath(); fs(c, q, "#f4f6ff", 0); inside(c, q, () => { c.save(); c.translate(0, sh + 40); PAT.checks(c, "#2a58b8"); c.restore(); }); fs(c, q, null, 2.4); }
  const pb = path(c, `M${-w * .62},${sh + 1} C${-w * 1.15},${sh + 6} ${-w * 1.2},${hip - 6} ${-w * .78},${hip - 2 + breath} Q0,${hip + 5 + breath} ${w * .78},${hip - 2 + breath} C${w * 1.2},${hip - 6} ${w * 1.15},${sh + 6} ${w * .62},${sh + 1} Q0,${sh - 5} ${-w * .62},${sh + 1}Z`);
  fs(c, pb, L.top, 0);
  if (L.pat && L.pat !== "none") inside(c, pb, () => { c.save(); c.translate(0, hip + 48); PAT[L.pat[0]](c, L.pat[1]); c.restore(); });
  shade(c, pb, -w, sh, w, hip); fs(c, pb, null, 2.8);

  if (!s.back) {
    if (L.polo) { fs(c, path(c, `M-9,${sh + 1} L0,${sh + 13} L9,${sh + 1} L15,${sh + 5} L5,${sh + 17} L0,${sh + 13} L-5,${sh + 17} L-15,${sh + 5}Z`), "#fff3e0", 2); ln(c, 1.8, INK, 0, sh + 14, 0, sh + 25); el(c, 2.6, sh + 20, .9, .9, INK, 0); }
    if (L.collar) { fs(c, path(c, `M-10,${sh} L0,${sh + 10} L10,${sh} L13,${sh + 8} L0,${sh + 17} L-13,${sh + 8}Z`), "#fff", 2); ln(c, 1.4, "#a89a80", 0, sh + 16, 0, hip - 4); }
    if (L.pearls) for (let i = -3; i < 4; i++) el(c, i * 3.4, sh + 5 + 5 * (1 - i * i / 9), 1.7, 1.7, "#fff", 1.2);
    if (L.apron) { fs(c, path(c, `M${-w * .6},${sh + 18} L${w * .6},${sh + 18} L${w * .82},${hip + 13} Q0,${hip + 20} ${-w * .82},${hip + 13}Z`), L.apron, 2.2); rr(c, -9, hip - 14, 18, 13, 3, "#ffd9a0", 1.8); }
    inside(c, pb, () => dress(c, L, w, sh, hip));
    if (L.redBelt) {
      // Bright red designer belt + gold buckle cleanly right at the jeans waistband!
      rr(c, -w * .94, hip - 7, w * 1.88, 7.5, 2.5, "#e32636", 2.2);
      rr(c, -6.5, hip - 8.5, 13, 10.5, 2.2, "#ffd54a", 2.2);
      rr(c, -2.6, hip - 5.6, 5.2, 4.6, 1, "#b81a28", 1.2);
    }
    if (L.sash || L.sashG) { const p = path(c, `M${-w * .95},${sh + 5} L${-w * .4},${sh - 1} L${w * 1.02},${hip - 10} L${w * .7},${hip}Z`); inside(c, pb, () => fs(c, p, L.sash || "#d8283f", 2.2)); }
    if (L.bow) fs(c, path(c, `M0,${sh + 9} L-13,${sh + 2} L-13,${sh + 17} Z M0,${sh + 9} L13,${sh + 2} L13,${sh + 17}Z`), L.bow, 2.2);
    if (L.bag) { inside(c, pb, () => ln(c, 3.2, "#3a2540", -w * .7, sh, w * .9, hip - 6)); rr(c, w * .42, hip - 13, 15, 13, 3, L.bag, 2.2); }
    if (L.scarf) { const p = path(c, `M-18,${sh + 1} Q0,${sh + 13} 18,${sh + 1} L20,${sh - 5} Q0,${sh + 3} -20,${sh - 5}Z M-15,${sh + 3} L-7,${sh + 6} L-9,${sh + 32} L-18,${sh + 30}Z`); fs(c, p, "#f4f6ff", 0); inside(c, p, () => { c.save(); c.translate(0, hip + 40); PAT.checks(c, L.scarf); c.restore(); }); fs(c, p, null, 2.2); }
    if (L.badge) { ln(c, 1.8, "#0c2a86", 4, sh + 10, 10, sh + 24); c.save(); c.translate(10, sh + 23); c.rotate(.06 + .05 * sin(t * 2)); rr(c, -9, 0, 18, 22, 2, "#0c2a86", 2); c.fillStyle = "#f2702a"; c.fillRect(-7, 2, 14, 5); el(c, 0, 12, 4, 4, "#fff", 1.2); c.fillStyle = "#fff"; c.fillRect(-5, 18, 10, 1.8); c.restore(); }
    // Lok Lak splatter stuck onto shirt when splatted!
    if (s.splat) {
      fs(c, path(c, `M-10,${sh + 16} Q-4,${sh + 28} -8,${sh + 34} Q-14,${sh + 28} -10,${sh + 16}Z`), "#6b2814", 1.4);
      fs(c, path(c, `M8,${sh + 20} Q13,${sh + 30} 9,${sh + 37} Q4,${sh + 30} 8,${sh + 20}Z`), "#6b2814", 1.4);
      rr(c, -12, sh + 14, 7.5, 6, 1.6, "#8a3018", 1.8);
      rr(c, 4, sh + 24, 7.5, 6, 1.6, "#9e3c1f", 1.8);
      el(c, -2, sh + 30, 5.2, 3.2, "#46b858", 1.5);
    }
  }

  if (s.neck && !s.back) { c.strokeStyle = INK; c.lineWidth = 8; c.beginPath(); c.ellipse(0, sh + 1, 19, 11, 0, .1, PI - .1); c.stroke(); c.strokeStyle = "#2f7fe0"; c.lineWidth = 3.6; c.stroke(); for (const q of [-1, 1]) rr(c, q * 17 - 5, sh - 3, 10, 16, 5, "#2f7fe0"); }
  if (s.shawl) { const p = path(c, `M-10,${sh - 3} Q${-w * 1.25},${sh} ${-w * 1.45},${sh + 34} L${-w * .5},${sh + 40} L0,${sh + 17} L${w * .5},${sh + 40} L${w * 1.45},${sh + 34} Q${w * 1.25},${sh} 10,${sh - 3} L0,${sh + 9}Z`); fs(c, p, "#fbf3e4", 0); inside(c, p, () => { c.save(); c.translate(0, hip + 40); PAT.checks(c, "#c8242f"); c.restore(); }); fs(c, p, null, 2.4); }
  // head
  c.save(); c.translate((s.headX || 0) + (s.lean || 0) * 8, hy); c.rotate((s.tilt || 0) + m * sin(step) * .035);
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
    if (Hr.behind) Hr.behind(c, h, L.hairC);
    fs(c, path(c, `M${-h.a - 1},6 C${-h.a - 6},${-h.b - 14} ${h.a + 6},${-h.b - 14} ${h.a + 1},6 Q${h.a - 6},${h.b - 2} 0,${h.b - 3} Q${-h.a + 6},${h.b - 2} ${-h.a - 1},6Z`), L.hairC);
  } else {
    c.save(); c.beginPath(); c.rect(-90, -90, 180, 180); face(c, L, s, h); c.restore();
    c.save(); c.translate((s.turn || 0) * 2, 0); Hr.front(c, h, s.turn || 0, L.hairC); c.restore();
  }
  if (L.earring) for (const q of [-1, 1]) el(c, q * (h.a - 1), 15, 2.8, 2.8, "#ffd34d", 1.5);
  if (L.hat && !s.nohat) { c.save(); c.translate(0, -(s.hatUp || 0)); HATS[L.hat](c, h); c.restore(); }
  if (s.splat && !s.back) {
    // Detailed Lok Lak splatter on head/hat/face: fried egg draped over hat, beef cubes, tomato slice on cheek, lettuce on ear, dripping sauce!
    const drip = (t * 6) % 10;
    // Lettuce leaf hanging off left ear/brim
    fs(c, path(c, `M${-h.a - 4},-10 Q${-h.a - 14},-4 ${-h.a - 8},8 Q${-h.a - 2},12 ${-h.a + 2},2 Q${-h.a + 1},-8 ${-h.a - 4},-10Z`), "#46c25a", 2.0);
    // Fried egg draped hilariously over top of hat/forehead!
    fs(c, path(c, `M-18,${-h.b - 6} Q-6,${-h.b - 18} 12,${-h.b - 10} Q22,${-h.b - 2} 14,${-h.b + 8} Q4,${-h.b + 4} -4,${-h.b + 12} Q-14,${-h.b + 12} -18,${-h.b - 6}Z`), "#fffaf0", 2.2);
    el(c, 2, -h.b - 4, 6.2, 5.2, "#ffb81c", 1.8);
    el(c, 0, -h.b - 6, 1.8, 1.4, "#fff5ba", 0);
    // Seared Lok Lak beef cubes perched on hat brim
    rr(c, -18, -h.b + 4, 8, 6.5, 1.8, "#7d2c18", 1.8);
    rr(c, 11, -h.b + 2, 8.5, 6.5, 1.8, "#9c3a1d", 1.8);
    // Red tomato slice slapped right onto right cheek!
    el(c, h.a - 6, 8, 6.5, 5.8, "#e83830", 1.8);
    el(c, h.a - 6, 8, 3.6, 3.2, "#ff786e", 0);
    el(c, h.a - 7.5, 7, 1.0, 1.0, "#ffe88a", 0); el(c, h.a - 4.5, 9.5, 1.0, 1.0, "#ffe88a", 0);
    // Dripping pepper-lime sauce streaks running down forehead/cheek!
    fs(c, path(c, `M-11,${-h.b + 10} Q-10,${-h.b + 20 + drip * .5} -12,${-h.b + 24 + drip * .5} Q-15,${-h.b + 20 + drip * .5} -11,${-h.b + 10}Z`), "#6b2814", 1.2);
    fs(c, path(c, `M10,${-h.b + 12} Q12,${-h.b + 22 + ((drip + 4) % 10) * .5} 10,${-h.b + 26 + ((drip + 4) % 10) * .5} Q7,${-h.b + 22 + ((drip + 4) % 10) * .5} 10,${-h.b + 12}Z`), "#6b2814", 1.2);
  }
  if (s.sweat) for (const [x, y, k] of [[-h.a - 6, -14, 0], [h.a + 7, -8, .5]]) { const u = (t * 1.3 + k) % 1; c.globalAlpha = s.sweat * (1 - u); fs(c, path(c, `M${x},${y + u * 16 - 7} q5,8 0,10 q-5,-2 0,-10Z`), "#7fd0ff", 1.8); c.globalAlpha = 1; }
  if (s.steam) for (const q of [-1, 1]) for (let i = 0; i < 3; i++) { const u = (t * 1.6 + i / 3) % 1; c.globalAlpha = s.steam * (1 - u); el(c, q * (h.a + 8 + u * 20), -4 - u * 12, 3 + u * 6, 3 + u * 5, "#fff", 1.8); c.globalAlpha = 1; }
  if (s.wet) for (let i = 0; i < 6; i++) { const u = (t * 1.1 + i * .37) % 1, x = (i - 2.5) * h.a * .42; c.globalAlpha = s.wet * (1 - u * u); if (abs(i - 2.5) > 1) el(c, x, -h.b * .3 + u * u * 62, 1.5, 2.8, "#c8ecff", 0); c.globalAlpha = 1; }
  // Music notes drifting out of the headphones
  if (s.notes) for (let i = 0; i < 4; i++) {
    const q = i % 2 ? 1 : -1, u = (t * .38 + i / 4) % 1;
    c.save(); c.globalAlpha = s.notes * sin(u * PI); c.translate(q * (h.a + 10 + u * 16 + 3 * sin(t * 2 + i)), -6 - u * 38); c.rotate(.2 * sin(t * 2 + i));
    ln(c, 5, INK, 3, 0, 3, -13, 9, -10); el(c, 0, 0, 4, 3.2, "#ffe27a", 2); ln(c, 2.2, "#ffe27a", 3, 0, 3, -13, 9, -10); c.restore();
  }
  // Floating cute pink hearts above happy couples!
  if (s.heart) {
    const u = (t * .9) % 1;
    c.save(); c.globalAlpha = sin(u * PI); c.translate(0, -h.b - 18 - u * 18);
    c.fillStyle = "#ff5f96"; c.beginPath(); c.moveTo(0, 4); c.bezierCurveTo(-10, -4, -6, -12, 0, -4); c.bezierCurveTo(6, -12, 10, -4, 0, 4); c.fill();
    c.restore();
  }
  c.restore();

  if (!s.back) { arm(-1); arm(1); }
  c.restore(); c.restore();
}

export function portrait(c, look, state, x, y, k) { c.save(); c.translate(x, y); c.scale(k, k); drawPerson(c, LOOKS[look], state); c.restore(); }

const blob = (() => {
  let t; return () => {
    if (t) return t;
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const g = c.getContext("2d"), q = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    q.addColorStop(0, "rgba(10,8,7,.76)"); q.addColorStop(.5, "rgba(10,8,7,.40)"); q.addColorStop(1, "rgba(10,8,7,0)");
    g.fillStyle = q; g.fillRect(0, 0, 128, 128);
    return (t = new THREE.CanvasTexture(c));
  };
})();

export function makeFlat(world, look, { res = 3.2, tall } = {}) {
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
      const d = (s.tint ?? 1) * (world.light?.card ?? 1); mat.opacity = s.alpha ?? 1; mat.depthWrite = card.castShadow = !(s.alpha < 1); if (s.alpha < 1) sh.visible = false;
      const u = world.cardTint || [1, .975, .955]; mat.color.setRGB(d * u[0], d * u[1], d * u[2]);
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
