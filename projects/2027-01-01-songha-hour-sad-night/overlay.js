// 2D Canvas HUD & Storytelling Overlays for 'Alone in Front of the Palace' (NYE 2027).
// Crisp Khmer captions, date/rewind stamps, Lina's incoming call, Dec 14 "Seen" heartbreak chat,
// comic Heartbreak Combo tag, couple camera flash, 00:00 Lina midnight message, title & end cards.
import { portrait, POSE, clamp, ease, mix, back } from "./people.js";

const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], on = (t, a, b) => t >= a && t < b;
const { sin, min, max, floor } = Math;
const INK = "#15101c", NAVY = "#0c2a86", GOLD = "#ffe27a", PINK = "#ff9cc4";
const seg = new Intl.Segmenter("km", { granularity: "word" });

const SONG = { title: "គាំង", by: "Nick IT ft. Chan Sreykhouch" };

const SPEAKER_COLOR = {
  nar: "#ffe89c",
  songha: "#ffd7b2",
  lina: "#ffd6ec",
  uncle: "#fff2b5",
  dara: "#d6f2ff",
  hour: "#fff0a0",
  teacher: "#d8f8ff",
  student: "#d8ffe0",
  mc: "#ffe890",
};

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

  return (real, t) => {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, 1080, 1920);

    pop(540, 400, inout(t, M.title + .15, M.call - .05, .32), -.02, () => {
      text("ពូហ៊ួរ", 0, -40, 138, "#fff6dc", { f: "KKoulen, Latin", out: 26, oc: "#14204e" });
      text("ក៏ខូចចិត្តដែរ", 0, 112, 118, GOLD, { f: "KKoulen, Latin", out: 26, oc: "#14204e" });
      box(-190, 160, 380, 66, 33, "rgba(14,12,44,.78)", GOLD, 4);
      text("ភាគ ២", 0, 206, 34, "#fff4d8");
    });

    // 6b. Song credit: small when the song first starts, big while Songha listens
    pop(540, 245, inout(t, .4, M.title - .05, .3), 0, () => {
      box(-330, -40, 660, 80, 40, "rgba(18,16,44,.86)", GOLD, 4);
      note(-282, 14, 1);
      text(`${SONG.title} • ${SONG.by}`, 22, 11, 32, "#fff4d8");
    });
    pop(540, 330, inout(t, M.listen + .5, M.listenEnd, .35), 0, () => {
      box(-420, -112, 840, 224, 44, "rgba(18,16,44,.90)", GOLD, 6);
      box(-388, -80, 160, 160, 28, "#f2702a", INK, 5);
      note(-322, 38, 2.5);
      text(`បទ៖ ${SONG.title}`, -196, -28, 58, GOLD, { al: "left" });
      text("ច្រៀងដោយ", -196, 26, 30, "#c9cdf0", { al: "left" });
      text(SONG.by, -196, 76, 36, "#fff", { al: "left", f: "Latin" });
      for (let i = 0; i < 6; i++) { const h = 14 + 30 * Math.abs(sin(t * (3.1 + i * .7) + i * 1.9)); box(268 + i * 20, -22 - h, 11, h, 5, PINK); }
    });

    const e = clamp((t - M.end) / .8);
    if (e > 0) {
      g.fillStyle = `rgba(8,8,34,${.34 * ease(e)})`; g.fillRect(0, 0, 1080, 1920);
      g.save(); g.globalAlpha = ease(e);
      text("កុំទុកមិត្តឱ្យយំម្នាក់ឯង", 540, 420, 84, GOLD, { f: "KKoulen, Latin", out: 24, oc: "#14204e" });
      g.translate(540, 560);
      box(-355, -46, 710, 92, 46, "rgba(18,16,44,.88)", GOLD, 4); note(-318, 14, .9);
      text(`បទចម្រៀង៖ ${SONG.title} • ${SONG.by}`, 20, 10, 27, "#fff4d8");
      box(-190, 74, 380, 92, 46, "#fff8ea", INK, 6); logoAt(-164, 92, 56); text("sroknh.com", 166, 131, 34, NAVY, { al: "right", f: "Latin" });
      g.restore();
    }

    // Top-left series pill (always crisp, hidden on end card)
    if (t < M.end) {
      box(44, 78, 376, 74, 37, "#fff8ea", INK, 5);
      logoAt(66, 91, 48);
      text("រឿងភ្នំពេញ", 398, 126, 31, INK, { al: "right" });
    }

    // Bottom Khmer Captions with subtle dark gradient scrim for 100% WCAG legibility
    const c = caps.find(([a, b]) => real >= a && real < b);
    if (c) {
      const L = wrap(c[3]), k = min(1, .92 + (real - c[0]) * 1.15);
      const sc = g.createLinearGradient(0, 1510, 0, 1875);
      sc.addColorStop(0, "rgba(10,6,26,0)");
      sc.addColorStop(.45, "rgba(10,6,26,.46)");
      sc.addColorStop(1, "rgba(10,6,26,.65)");
      g.fillStyle = sc;
      g.fillRect(0, 1510, 1080, 365);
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
