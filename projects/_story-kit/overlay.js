// Khmer captions, title, big words and the end card.
import { clamp, ease, mix, back } from "./people2d.js";
const { min, max, floor } = Math, INK = "#15101c", GOLD = "#ffe27a", RED = "#6b1420", NAVY = "#0c2a86", seg = new Intl.Segmenter("km", { granularity: "word" });
const COLOR = { nar: "#ffe89c", songha: "#ffd7b2", hour: "#fff0a0", leap: "#ffe066", longheng: "#9cf2e6", lina: "#ffd6ec", dara: "#cfe6ff", nita: "#dcd6ff", uncle: "#ffd9c4", mae: "#ffc4e0", teacher: "#d9f4ff", kid: "#fff3b0", kidboy: "#cdf3ff", grandma: "#ffe7c9", grandpa: "#f2e6cf", sophea: "#ffec99", meng: "#b8f5d8" };

export function makeOverlay(story) {
  const cv = document.getElementById("over"), g = cv.getContext("2d"), logo = new Image(); logo.src = "assets/sroknh-logo.webp";
  const font = (s, f = "KBat, Latin") => (g.font = `700 ${s}px ${f}`);
  const text = (s, x, y, size, fill, { f, out = 0, oc = INK, al = "center" } = {}) => { font(size, f); g.textAlign = al; if (out) { g.lineJoin = "round"; g.lineWidth = out; g.strokeStyle = oc; g.strokeText(s, x, y); } g.fillStyle = fill; g.fillText(s, x, y); };
  const fit = (s, size, width, f) => { font(size, f); const w = g.measureText(s).width; return w > width ? floor(size * width / w) : size; };
  const box = (x, y, w, h, r, fill, line, lw = 6) => { g.beginPath(); g.roundRect(x, y, w, h, r); if (fill) { g.fillStyle = fill; g.fill(); } if (line) { g.lineWidth = lw; g.strokeStyle = line; g.stroke(); } };
  const pop = (x, y, k, f) => { if (k <= .001) return; g.save(); g.translate(x, y); g.scale(k, k); f(); g.restore(); };
  const inout = (t, a, b, d = .28) => t < a || t > b ? 0 : t < a + d ? back((t - a) / d) : 1 - ease((t - b + .18) / .18);
  const logoAt = (x, y, h) => { if (logo.naturalWidth) g.drawImage(logo, x, y, h * logo.naturalWidth / logo.naturalHeight, h); };
  const kbach = (x, y, w, k, c = GOLD) => { // a row of flame leaves from both sides of a lotus
    if (k <= 0) return; g.save(); g.translate(x, y); g.strokeStyle = g.fillStyle = c; g.lineWidth = 4; g.lineCap = "round";
    for (const q of [-1, 1]) { g.save(); g.scale(q, 1); g.beginPath(); g.moveTo(34, 0); g.lineTo(34 + (w - 34) * k, 0); g.stroke(); for (let i = 0; i < 9; i++) { const u = clamp(k * 10 - i), X = 48 + i * (w - 60) / 9, h = 26 * u * (1 - i * .06); if (u <= 0) continue; g.beginPath(); g.moveTo(X - 10, 0); g.bezierCurveTo(X - 6, -h, X + 12, -h * .7, X + 5, -h * 1.35); g.bezierCurveTo(X + 25, -h * .8, X + 21, -h * .2, X + 14, 0); g.fill(); } g.restore(); }
    for (let i = -2; i < 3; i++) { g.save(); g.rotate(i * .42); g.beginPath(); g.moveTo(0, 4); g.bezierCurveTo(-13, -12, -8, -30, 0, -40 * back(k)); g.bezierCurveTo(8, -30, 13, -12, 0, 4); g.fill(); g.restore(); } g.restore(); };

  // Split the words in two lines between whole Khmer words, never inside one
  const wrap = (s, size, width, f) => { font(size, f); if (g.measureText(s).width < width) return [s]; const w = [...seg.segment(s)].map(q => q.segment); let best = null; for (let i = 1; i < w.length; i++) { if (/^[!?។៕,.»”)]/.test(w[i].trim() || " ") && w[i].trim()) continue; const a = w.slice(0, i).join("").trimEnd(), b = w.slice(i).join("").trimStart(), A = g.measureText(a).width, B = g.measureText(b).width, c = max(A, B) + (/ $/.test(w[i - 1]) || /^ /.test(w[i]) ? -140 : 0) + (B > A ? 0 : 12); if (!best || c < best[0]) best = [c, a, b]; } return best ? [best[1], best[2]] : [s]; };
  const SIZE = 58, caps = [], lines = story.scenes.flatMap(s => s.beats).filter(b => b.say);
  for (const [n, b] of lines.entries()) {
    const words = b.text || b.say, parts = words.match(/[^!?។៕]+(?:[!?។៕]+|$)/g)?.map(s => s.trim().replace(/[។៕]$/, "")).filter(Boolean) || [words], merged = []; for (const p of parts) { const q = merged[merged.length - 1]; if (q && q.length + p.length < 22) merged[merged.length - 1] = q + " " + p; else merged.push(p); }
    const out = []; const cut = p => { if (p.length <= 58) return out.push(p); const w = [...seg.segment(p)].map(q => q.segment); let i = 1, best = 1e9, acc = 0; for (let j = 0; j < w.length - 1; j++) { acc += w[j].length; const d = Math.abs(acc - p.length / 2) - (w[j] === " " || w[j + 1] === " " ? 12 : 0); if (d < best) { best = d; i = j + 1; } } cut(w.slice(0, i).join("").trim()); cut(w.slice(i).join("").trim()); }; merged.forEach(cut);
    const tot = out.reduce((s, p) => s + p.length + 3, 0); let u = 0; for (const p of out) { const v = u + (p.length + 3) / tot; caps.push([mix(b.start, b.end, u), v > .999 ? min(b.end + .36, lines[n + 1]?.start ?? 1e9) : mix(b.start, b.end, v), b.who, p]); u = v; }
  }
  const big = story.scenes.flatMap(s => s.beats).filter(b => b.card), E = story.endAt, T = story.titleAt ?? .25;
  // badminton on TV: the score in the top corner, and a coloured band that sweeps over the picture before and after a replay
  const wipe = t => { for (const b of story.scenes.flatMap(s => s.beats).filter(b => b.replay)) for (const at of [b.start - .12, b.end + .04]) { const u = (t - at + .28) / .56; if (u <= 0 || u >= 1) continue; const x = mix(-1900, 1900, ease(u)); g.save(); g.transform(1, 0, -.28, 1, 270, 0); for (const [d, w, c] of [[-60, 1560, GOLD], [0, 1440, "#10335f"], [60, 1320, "#7a1a24"]]) { g.fillStyle = c; g.fillRect(x + d - 180, 0, w, 1920); } g.restore(); logoAt(x + 300, 850, 190); } };
  const scoreBug = t => { const s = story.scenes.find(s => s.match?.names && t >= s.start && t < (s.end ?? story.length)); if (!s) return; const M = s.match, P = [...(M.score || [0, 0])], who = s.cast.map(c => c.who || c); let serve = 0; for (const b of s.beats) if (b.rally && t >= b.end - .55) { serve = max(0, who.indexOf(b.winner || who[0])) % 2; P[serve]++; } const km = n => String(n).replace(/\d/g, d => "០១២៣៤៥៦៧៨៩"[d]), k = ease((t - s.start - .3) / .35); if (k <= 0) return;
    g.save(); g.globalAlpha = k; g.translate(-40 * (1 - k), 0); M.names.forEach((n, i) => { const y = 92 + i * 76; box(40, y, 400, 70, 8, "rgba(10,22,44,.90)", null); g.fillStyle = i ? "#3f86d8" : "#d23b41"; g.fillRect(40, y, 12, 70); text(n, 74, y + 47, fit(n, 36, 240), "#ffffff", { al: "left" }); if (serve === i) { g.fillStyle = GOLD; g.beginPath(); g.arc(336, y + 35, 7, 0, 7); g.fill(); } g.fillStyle = GOLD; g.fillRect(356, y, 84, 70); text(km(P[i]), 398, y + 49, 42, "#10203c"); }); const r = s.beats.find(b => b.replay && t >= b.start && t < b.end); if (r) { box(780, 92, 260, 66, 8, "#7a1a24", null); text("មើលឡើងវិញ", 910, 137, 34, "#ffffff"); } g.restore(); };
  const liveBeats = story.scenes.flatMap(s => s.beats).filter(b => b.live);
  const drawLive = (t, lb) => {
    const u = clamp((t - lb.start) / .28), fadeOut = lb.end - t < .18 ? clamp((lb.end - t) / .18) : 1;
    const lv = lb.live, al = min(u, fadeOut);
    if (al <= .01) return;
    g.save(); g.globalAlpha = al;
    // Subtle Live phone camera corner brackets
    g.strokeStyle = "rgba(255,255,255,.42)"; g.lineWidth = 4; g.lineCap = "round";
    for (const [x, y, dx, dy] of [[32, 74, 34, 34], [1048, 74, -34, 34], [32, 1440, 34, -34], [1048, 1440, -34, -34]]) {
      g.beginPath(); g.moveTo(x + dx, y); g.lineTo(x, y); g.lineTo(x, y + dy); g.stroke();
    }
    // Top-left streamer pill: avatar + handle
    box(38, 86, 378, 78, 39, "rgba(18,14,28,.72)", "rgba(255,255,255,.22)", 2);
    g.fillStyle = "#f4c44e"; g.beginPath(); g.arc(78, 125, 27, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#ff385c"; g.lineWidth = 4; g.stroke();
    text("V", 78, 137, 34, INK, { f: "Latin" });
    text(lv.handle || "@broV_loklak", 118, 121, 25, "#ffffff", { al: "left", f: "Latin" });
    text(lv.sub || "អាលាភលក់ឡុកឡាក់", 118, 150, 21, "#ffe066", { al: "left", f: "KBat, Latin" });
    // Pulsing LIVE badge + animated climbing viewer count!
    const pulse = .75 + .25 * Math.sin(t * 9);
    box(430, 94, 130, 60, 14, `rgba(235,34,68,${.85 + .15 * pulse})`, null, 0);
    g.fillStyle = "#ffffff"; g.beginPath(); g.arc(454, 124, 7, 0, Math.PI * 2); g.fill();
    text("LIVE", 470, 135, 30, "#ffffff", { al: "left", f: "Latin" });
    // Interpolate viewer count smoothly upward during this beat
    const v0 = lv.views?.[0] ?? 1200, v1 = lv.views?.[1] ?? v0;
    const cur = Math.round(mix(v0, v1, clamp((t - lb.start) / max(.2, lb.end - lb.start))));
    const fmt = cur >= 1e6 ? (cur / 1e6).toFixed(1) + "M" : cur >= 1000 ? (cur >= 10000 ? (cur / 1000).toFixed(1) + "K" : cur.toLocaleString("en-US")) : String(cur);
    box(572, 94, 185, 60, 14, "rgba(18,14,28,.72)", "rgba(255,255,255,.22)", 2);
    g.fillStyle = "#ff6b8b"; g.beginPath(); g.arc(600, 124, 9, 0, Math.PI * 2); g.fill();
    text(fmt, 622, 135, 29, "#ffffff", { al: "left", f: "Latin" });
    // Scrolling real Khmer live comments (positioned cleanly above captions: y = 1135..1400)
    const msgs = lv.chat || [];
    const prog = (t - lb.start) / max(.2, lb.end - lb.start);
    msgs.forEach((m, idx) => {
      const appear = idx * .26;
      if (prog < appear) return;
      const k = clamp((prog - appear) / .14), y = 1365 - (msgs.length - 1 - idx) * 76 + (1 - k) * 28;
      g.save(); g.globalAlpha = al * k;
      const line = `${m[0]}: ${m[1]}`;
      font(28, "KBat, Latin"); const tw = min(760, g.measureText(line).width + 58);
      box(40, y - 42, tw, 60, 30, "rgba(14,10,24,.68)", "rgba(255,255,255,.18)", 1.5);
      text(m[0], 62, y - 2, 27, "#ffe066", { al: "left", f: "KBat, Latin" });
      const nw = g.measureText(m[0] + " ").width;
      text(m[1], 62 + nw, y - 2, 27, "#ffffff", { al: "left", f: "KBat, Latin" });
      g.restore();
    });
    // Floating TikTok Live hearts & sparkles rising up the right side!
    const cols = ["#ff3864", "#ff9e2c", "#ffe052", "#ff66b2", "#4cc9ff"];
    for (let i = 0; i < 9; i++) {
      const ph = ((t * .75 + i * .19) % 1), x = 975 + 28 * Math.sin(t * 3.2 + i * 1.7), y = 1410 - ph * 410, sc = (.7 + .45 * Math.sin(ph * Math.PI)) * (1 - ph * .25);
      g.save(); g.globalAlpha = al * Math.sin(ph * Math.PI) * .92; g.translate(x, y); g.scale(sc, sc);
      g.fillStyle = cols[i % cols.length]; g.beginPath(); g.moveTo(0, 10); g.bezierCurveTo(-22, -6, -14, -24, 0, -9); g.bezierCurveTo(14, -24, 22, -6, 0, 10); g.fill();
      g.restore();
    }
    g.restore();
  };
  return t => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920); g.textBaseline = "alphabetic";
    const activeLive = liveBeats.find(b => t >= b.start && t <= b.end);
    if (activeLive && t < E) drawLive(t, activeLive);
    if (t < E) { scoreBug(t); wipe(t); }
    pop(540, 400, inout(t, T, T + 2.7, .35), () => { const L = wrap(story.title, 150, 930, "KKoulen, Latin"), s = min(...L.map(q => fit(q, 150, 940, "KKoulen, Latin"))); kbach(0, -130, 360, ease((t - T - .1) / .9)); L.forEach((q, i) => text(q, 0, 40 + i * s * 1.5, s, GOLD, { f: "KKoulen, Latin", out: 28, oc: RED })); });
    for (const b of big) pop(540, 430, inout(t, b.start, max(b.end, b.start + 1.3), .25), () => { const s = fit(b.card, 130, 920, "KKoulen, Latin"); text(b.card, 0, 40, s, GOLD, { f: "KKoulen, Latin", out: 26, oc: RED }); kbach(0, 130, 260, ease((t - b.start) / .5)); });
    const e = clamp((t - E) / .7);
    if (e > 0) { const q = g.createLinearGradient(0, 0, 0, 1100); q.addColorStop(0, `rgba(10,8,36,${.72 * ease(e)})`); q.addColorStop(1, "rgba(10,8,36,0)"); g.fillStyle = q; g.fillRect(0, 0, 1080, 1100); kbach(540, 300, 400, ease((t - E - .1) / 1));
      const L = wrap(story.end, 84, 900, "KKoulen, Latin"), s = min(...L.map(q => fit(q, 84, 920, "KKoulen, Latin"))); L.forEach((q, i) => pop(540, 430 + i * s * 1.55, back((t - E - .2 - i * .2) / .5), () => text(q, 0, 0, s, GOLD, { f: "KKoulen, Latin", out: 24, oc: RED })));
      pop(540, 720, back((t - E - 1) / .4), () => { box(-300, -44, 600, 88, 44, "#fff8ea", INK, 6); logoAt(-270, -28, 54); text("sroknh.com", 262, 13, 38, NAVY, { al: "right", f: "Latin" }); }); }
    if (t > story.length - .6) { g.fillStyle = `rgba(4,3,12,${ease((t - story.length + .6) / .55)})`; g.fillRect(0, 0, 1080, 1920); }
    const c = caps.find(([a, b]) => t >= a && t < b);
    if (c) { const L = wrap(c[3], SIZE, 890), k = min(1, .92 + (t - c[0]) * 1.15), sc = g.createLinearGradient(0, 1480, 0, 1920); sc.addColorStop(0, "rgba(10,6,26,0)"); sc.addColorStop(.45, "rgba(10,6,26,.42)"); sc.addColorStop(1, "rgba(10,6,26,.62)"); g.fillStyle = sc; g.fillRect(0, 1480, 1080, 440); const s = min(...L.map(q => fit(q, SIZE, 930)));
      L.forEach((q, i) => { g.save(); g.shadowColor = "rgba(8,0,24,.92)"; g.shadowBlur = 18; g.translate(540, 1545 + (i - (L.length - 1) / 2) * s * 1.62); g.scale(k, k); text(q, 0, 0, s, COLOR[c[2]] || "#ffffff", { out: 14 }); g.restore(); }); }
  };
}
