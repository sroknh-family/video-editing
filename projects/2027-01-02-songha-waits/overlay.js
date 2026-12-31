// Captions and pictures on top of the film «Songha Waits».
import { portrait, POSE, clamp, ease, mix, back } from "./people.js";

const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], on = (t, a, b) => t >= a && t < b;
const { sin, min, max, floor, abs, PI } = Math;
const INK = "#15101c", NAVY = "#0c2a86", GOLD = "#ffe27a", PINK = "#ff9cc4", RED = "#6b1420";
const seg = new Intl.Segmenter("km", { granularity: "word" });
const SONG = { title: "បួងសួង", by: "Nick IT" };
const SPEAKER_COLOR = { nar: "#ffe89c", songha: "#ffd7b2", lina: "#ffd6ec", hour: "#fff5c2", student: "#d8ffe0" };

export function makeOverlay() {
  const cv = document.getElementById("over"), g = cv.getContext("2d");
  const logo = new Image(); logo.src = "assets/sroknh-logo.webp";

  const font = (s, f = "KBat, Latin") => (g.font = `700 ${s}px ${f}`);
  const text = (s, x, y, size, fill, { f, out = 0, oc = INK, al = "center" } = {}) => {
    font(size, f); g.textAlign = al; g.textBaseline = "alphabetic";
    if (out) { g.lineJoin = "round"; g.lineWidth = out; g.strokeStyle = oc; g.strokeText(s, x, y); }
    g.fillStyle = fill; g.fillText(s, x, y);
  };
  const box = (x, y, w, h, r, fill, line, lw = 6) => {
    g.beginPath(); g.roundRect(x, y, w, h, r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (line) { g.lineWidth = lw; g.strokeStyle = line; g.stroke(); }
  };
  const pop = (x, y, k, r, f) => {
    if (k <= .001) return;
    g.save(); g.translate(x, y); g.rotate(r); g.scale(k, k); f(); g.restore();
  };
  const note = (x, y, k) => {
    g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = g.strokeStyle = "#ffe9a0"; g.lineWidth = 4; g.lineCap = g.lineJoin = "round";
    g.beginPath(); g.ellipse(-5, 0, 7, 5.4, -.3, 0, 7); g.fill(); g.beginPath(); g.moveTo(0, -1); g.lineTo(0, -28); g.lineTo(12, -21); g.stroke(); g.restore();
  };
  const inout = (t, a, b, d = .26) => t < a || t > b ? 0 : t < a + d ? back((t - a) / d) : 1 - ease((t - b + .18) / .18);
  const logoAt = (x, y, h) => { if (logo.naturalWidth) g.drawImage(logo, x, y, h * logo.naturalWidth / logo.naturalHeight, h); };

  // Khmer kbach: a row of flame leaves growing from both sides to a lotus in the middle
  const kbach = (x, y, w, k, c = GOLD) => {
    g.save(); g.translate(x, y); g.strokeStyle = g.fillStyle = c; g.lineWidth = 4; g.lineCap = "round";
    for (const q of [-1, 1]) {
      g.save(); g.scale(q, 1); g.beginPath(); g.moveTo(34, 0); g.lineTo(34 + (w - 34) * k, 0); g.stroke();
      for (let i = 0; i < 9; i++) { const u = clamp(k * 10 - i), X = 48 + i * (w - 60) / 9, h = 26 * u * (1 - i * .06); if (u <= 0) continue; g.beginPath(); g.moveTo(X - 10, 0); g.bezierCurveTo(X - 6, -h, X + 12, -h * .7, X + 5, -h * 1.35); g.bezierCurveTo(X + 25, -h * .8, X + 21, -h * .2, X + 14, 0); g.fill(); }
      g.restore();
    }
    for (let i = -2; i < 3; i++) { g.save(); g.rotate(i * .42); g.beginPath(); g.moveTo(0, 4); g.bezierCurveTo(-13, -12, -8, -30, 0, -40 * back(k)); g.bezierCurveTo(8, -30, 13, -12, 0, 4); g.fill(); g.restore(); }
    g.restore();
  };

  // Build sentence-aligned captions that never split Khmer clusters AND never overflow frame margins!
  const SIZE = 50, caps = [];
  for (const [n, [a, b, who, words]] of lines.entries()) {
    const rawParts = words.match(/[^!?។]+(?:[!?។]+|$)/g).map(s => s.replace(/^ +/, "").replace(/។$/, "")).filter(s => s.trim());
    const merged = [];
    for (const p of rawParts) {
      const q = merged[merged.length - 1];
      if (q && q.length + p.length < 22) merged[merged.length - 1] = q + " " + p;
      else merged.push(p);
    }
    // Further split any extra-long clause (>56 chars) cleanly at Khmer word space so captions stay 2 snappy lines!
    const out = [];
    for (const p of merged) {
      if (p.length > 56 && p.includes(" ")) {
        const sp = p.split(" ");
        let bestI = 1, bestD = 1e9, acc = 0;
        for (let i = 0; i < sp.length - 1; i++) {
          acc += sp[i].length + 1;
          const d = Math.abs(acc - p.length / 2);
          if (d < bestD) { bestD = d; bestI = i + 1; }
        }
        out.push(sp.slice(0, bestI).join(" "), sp.slice(bestI).join(" "));
      } else {
        out.push(p);
      }
    }
    const tot = out.reduce((s, p) => s + p.length + 3, 0);
    let u = 0;
    for (const p of out) {
      const v = u + (p.length + 3) / tot;
      caps.push([mix(a, b, u), v > .999 ? min(b + .36, lines[n + 1]?.[0] ?? 1e9) : mix(a, b, v), who, p]);
      u = v;
    }
  }
  const wrap = s => {
    font(SIZE);
    if (g.measureText(s).width < 880) return [s];
    const w = [...seg.segment(s)].map(q => q.segment);
    let best = null;
    for (let i = 1; i < w.length; i++) {
      if (/^[!?។,.]/.test(w[i].trim() || " ") && w[i].trim()) continue;
      const a = w.slice(0, i).join("").trimEnd(), b = w.slice(i).join("").trimStart();
      const A = g.measureText(a).width, B = g.measureText(b).width;
      const c = max(A, B) + (/ $/.test(w[i - 1]) || /^ /.test(w[i]) ? -140 : 0) + (B > A ? 0 : 12);
      if (!best || c < best[0]) best = [c, a, b];
    }
    return best ? [best[1], best[2]] : [s];
  };

  return t => {
    const real = t;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1920);

    // Title over the morning palace
    pop(540, 420, inout(t, M.out + .5, M.sit - .15, .35), 0, () => {
      kbach(0, -120, 360, ease((t - M.out - .6) / .9));
      text("សង្ហាចាំ", 0, 40, 190, GOLD, { f: "KKoulen, Latin", out: 30, oc: RED });
      box(-250, 92, 500, 70, 35, "rgba(14,12,44,.80)", GOLD, 4); text("ភាគ ៣ • ចប់រឿង", 0, 139, 34, "#fff4d8");
    });

    // His voice message to Lina
    pop(540, 360, inout(t, M.sit + .35, E(2) + 1.0, .28), 0, () => {
      const sent = t > E(2) + .1; box(-400, -112, 800, 224, 44, "rgba(18,16,44,.92)", sent ? "#86f4a8" : PINK, 6);
      g.save(); g.beginPath(); g.arc(-305, 0, 62, 0, 7); g.clip(); g.fillStyle = "#ffeaf4"; g.fillRect(-370, -66, 130, 130); portrait(g, "lina", { t, face: "soft", pose: POSE.rest }, -305, 172, 1.42); g.restore();
      g.beginPath(); g.arc(-305, 0, 62, 0, 7); g.lineWidth = 5; g.strokeStyle = PINK; g.stroke();
      text("លីណា", -212, -42, 38, "#fff", { al: "left" }); text(sent ? "✓ បានផ្ញើ" : "● កំពុងថតសំឡេង", 366, -44, 28, sent ? "#86f4a8" : "#ff7f8e", { al: "right" });
      for (let i = 0; i < 34; i++) { const q = t - (34 - i) * .085, h = 6 + 66 * (mouth.songha?.[floor((sent ? E(2) - (34 - i) * .15 : q) * 30)] || 0) * (.6 + .4 * abs(sin(i * 2.3))); box(-208 + i * 17, 30 - h / 2, 9, h, 4.5, sent ? "#86f4a8" : "#ffd6ec"); }
    });

    // The hours fly past
    [[S(5) - .15, "៥ នាទី"], [S(5) + 1.0, "១ ម៉ោង"], [S(5) + 2.3, "២ ម៉ោង"]].forEach(([a, s], i, L) => {
      const z = L[i + 1]?.[0] ?? M.lapseEnd + .1; if (!on(t, a, z)) return; const u = t - a;
      pop(540, 440, (1.35 - .35 * back(u / .28)) * (z - t < .12 ? (z - t) / .12 : 1), 0, () => { text(s, 0, 40, 176, GOLD, { f: "KKoulen, Latin", out: 28, oc: RED }); kbach(0, 130, 260, ease(u / .5)); });
    });

    // The song: black bars come in, and the singer's name
    const bar = 118 * ease((t - M.song + .2) / 1.2) * (1 - ease((t - M.songEnd + .6) / .7));
    if (bar > .5) { g.fillStyle = "#05040c"; g.fillRect(0, 0, 1080, bar); g.fillRect(0, 1920 - bar, 1080, bar); }
    pop(540, 340, inout(t, M.song + .9, M.open - .4, .35), 0, () => {
      box(-420, -112, 840, 224, 44, "rgba(18,16,44,.90)", GOLD, 6); box(-388, -80, 160, 160, 28, "#b3202c", INK, 5); note(-322, 38, 2.5);
      text(`បទ៖ ${SONG.title}`, -196, -28, 58, GOLD, { al: "left" }); text("ច្រៀងដោយ", -196, 26, 30, "#c9cdf0", { al: "left" }); text(SONG.by, -196, 76, 36, "#fff", { al: "left", f: "Latin" });
      for (let i = 0; i < 6; i++) { const h = 14 + 30 * abs(sin(t * (3.1 + i * .7) + i * 1.9)); box(268 + i * 20, -22 - h, 11, h, 5, PINK); }
    });

    // White flash when the memory breaks, and when lightning strikes
    for (const [a, k, d] of [[M.gone, .55, .7], [M.sob - .25, .38, .22], [M.fall - .5, .46, .25], [M.fall + 2.65, .28, .2]]) if (on(t, a, a + d)) { g.fillStyle = `rgba(236,240,255,${k * (1 - (t - a) / d) ** 2})`; g.fillRect(0, 0, 1080, 1920); }

    // Pu Hour calls
    pop(540, 360, inout(t, M.call, M.quiet + .1, .24), t < S(9) ? .025 * sin(t * 34) : 0, () => {
      box(-330, -108, 660, 216, 44, "rgba(18,16,44,.92)", "#ffd23f", 6);
      g.save(); g.beginPath(); g.arc(-222, 0, 72, 0, 7); g.clip(); g.fillStyle = "#e4d8ff"; g.fillRect(-300, -76, 160, 152); portrait(g, "hour", { t, face: "worry", sweat: 1, talk: mouth.hour?.[floor(t * 30)] || 0, pose: POSE.head }, -222, 208, 1.5); g.restore();
      g.beginPath(); g.arc(-222, 0, 72, 0, 7); g.lineWidth = 5; g.strokeStyle = "#ffd23f"; g.stroke();
      text("ពូហ៊ួរ", -118, -14, 48, "#fff", { al: "left" }); text(t < S(9) - .1 ? "កំពុងខល..." : "កំពុងនិយាយ", -118, 42, 30, "#86f4a8", { al: "left" });
      const q = t > M.quiet - .35; g.fillStyle = "#e23a4c"; g.beginPath(); g.arc(248, 0, q ? 40 : 46, 0, 7); g.fill(); g.save(); g.translate(248, 8); g.rotate(PI); g.strokeStyle = "#fff"; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.arc(0, -16, 26, .5, PI - .5); g.stroke(); g.restore();
    });

    // The end
    const e = clamp((t - M.card) / .8);
    if (e > 0) {
      const q = g.createLinearGradient(0, 0, 0, 980); q.addColorStop(0, `rgba(10,8,36,${.62 * ease(e)})`); q.addColorStop(1, "rgba(10,8,36,0)"); g.fillStyle = q; g.fillRect(0, 0, 1080, 980);
      kbach(540, 300, 400, ease((t - M.card - .1) / 1.1));
      pop(540, 400, back((t - M.card - .2) / .5), 0, () => text("ប្រាំនាទីរបស់អ្នក", 0, 20, 92, GOLD, { f: "KKoulen, Latin", out: 24, oc: RED }));
      pop(540, 510, back((t - M.card - .7) / .5), 0, () => text("អាចជាពេញមួយថ្ងៃ របស់អ្នកដែលរង់ចាំ", 0, 10, 46, "#fff5dc", { out: 14 }));
      pop(540, 640, back((t - M.card - 1.5) / .4), 0, () => { box(-300, -44, 600, 88, 44, "#fff8ea", INK, 6); logoAt(-270, -28, 54); text("sroknh.com", 262, 13, 38, NAVY, { al: "right", f: "Latin" }); });
      pop(540, 746, back((t - M.card - 1.9) / .4), 0, () => { box(-280, -36, 560, 72, 36, "rgba(18,16,44,.86)", GOLD, 4); note(-238, 13, .9); text(`បទចម្រៀង៖ ${SONG.title} • ${SONG.by}`, 22, 10, 28, "#fff4d8"); });
    }
    if (t > M.length - .7) { g.fillStyle = `rgba(4,3,12,${ease((t - M.length + .7) / .65)})`; g.fillRect(0, 0, 1080, 1920); }

    // Series name, hidden during the song and on the end card
    const pill = 1 - max(ease((t - M.song + .6) / .5) * (1 - ease((t - M.songEnd) / .4)), ease((t - M.card + .5) / .5));
    if (pill > .01) { g.globalAlpha = pill; box(44, 78, 376, 74, 37, "#fff8ea", INK, 5); logoAt(66, 91, 48); text("រឿងភ្នំពេញ", 398, 126, 31, INK, { al: "right" }); g.globalAlpha = 1; }

    // Bottom Khmer Captions with subtle dark gradient scrim for 100% WCAG legibility
    const c = caps.find(([a, b]) => real >= a && real < b);
    if (c) {
      const L = wrap(c[3]), k = min(1, .92 + (real - c[0]) * 1.15);
      const sc = g.createLinearGradient(0, 1510, 0, 1920);
      sc.addColorStop(0, "rgba(10,6,26,0)");
      sc.addColorStop(.45, "rgba(10,6,26,.46)");
      sc.addColorStop(1, "rgba(10,6,26,.65)");
      g.fillStyle = sc;
      g.fillRect(0, 1510, 1080, 410);
      const fill = SPEAKER_COLOR[c[2]] || "#fff";
      font(SIZE);
      const maxW = max(...L.map(s => g.measureText(s).width));
      const drawSize = maxW > 910 ? floor(SIZE * 910 / maxW) : SIZE;
      L.forEach((s, i) => {
        g.save();
        g.shadowColor = "rgba(8,0,24,.92)"; g.shadowBlur = 18;
        g.translate(540, 1680 + (i - (L.length - 1) / 2) * (drawSize * 1.62));
        g.scale(k, k);
        text(s, 0, 0, drawSize, fill, { out: 14 });
        g.restore();
      });
    }
  };
}
