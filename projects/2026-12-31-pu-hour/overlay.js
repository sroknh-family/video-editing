// 2D canvas overlay: crisp Khmer captions, speaker accents, hero badge, live-stream phone POV, bubbles, title & end cards.
import { portrait, POSE, clamp, ease, mix, back } from "./people.js";

const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], at = (n, p) => mix(S(n), E(n), p), on = (t, a, b) => t >= a && t < b;
const { sin, cos, PI, min, max, floor } = Math;
const INK = "#15101c", NAVY = "#0c2a86", OR = "#f2702a", GOLD = "#ffe27a";
const seg = new Intl.Segmenter("km", { granularity: "word" });

const SPEAKER_COLOR = {
  nar: "#ffe89c",
  hour: "#fff5cc",
  songha: "#ffd5ad",
  mae: "#ffd4e8",
  mc: "#ffe99e",
  grandma: "#f2ebff",
  teacher: "#d9f4ff",
  kid: "#d7ffdf",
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
  const inout = (t, a, b, d = .28) => t < a || t > b ? 0 : t < a + d ? back((t - a) / d) : 1 - ease((t - b + .18) / .18);
  const logoAt = (x, y, h) => { if (logo.naturalWidth) g.drawImage(logo, x, y, h * logo.naturalWidth / logo.naturalHeight, h); };

  // Build sentence-level captions aligned strictly to spoken timing, never breaking Khmer clusters
  const SIZE = 54, caps = [];
  for (const [n, [a, b, who, words]] of lines.entries()) {
    const parts = words.match(/[^!?។]+(?:[!?។]+|$)/g).map(s => s.replace(/^ +/, "").replace(/។$/, "")).filter(s => s.trim());
    const out = [];
    for (const p of parts) {
      const q = out[out.length - 1];
      if (q && q.length + p.length < 20) out[out.length - 1] = q + " " + p;
      else out.push(p);
    }
    const tot = out.reduce((s, p) => s + p.length + 3, 0);
    let u = 0;
    for (const p of out) {
      const v = u + (p.length + 3) / tot;
      caps.push([mix(a, b, u), v > .999 ? min(b + .38, lines[n + 1]?.[0] ?? 1e9) : mix(a, b, v), who, p]);
      u = v;
    }
  }
  const wrap = s => {
    font(SIZE);
    if (g.measureText(s).width < 900) return [s];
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

  const bubble = (x, y, k, str, fill = "#fff", col = INK, size = 48, tail = -1) => pop(x, y, k, 0, () => {
    font(size, "KKoulen, Latin");
    const w = g.measureText(str).width + 68, h = size * 1.95;
    g.beginPath(); g.moveTo(tail * 6, 4); g.lineTo(tail * 34, -34); g.lineTo(tail * 74, -30); g.closePath();
    g.fillStyle = fill; g.strokeStyle = INK; g.lineWidth = 12; g.lineJoin = "round"; g.stroke();
    box(-w / 2, -h - 26, w, h, 30, fill, INK, 6);
    g.beginPath(); g.moveTo(tail * 6, 4); g.lineTo(tail * 36, -36); g.lineTo(tail * 72, -36); g.closePath();
    g.fillStyle = fill; g.fill();
    const m = g.measureText(str);
    text(str, 0, -h / 2 - 26 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2, size, col, { f: "KKoulen, Latin" });
  });

  // Iconic TikTok-style Live-Stream Phone POV frame (for the viral "ពូហ៊ួរ ២០២៧" scene!)
  const LIVE_CHATS = [
    ["សុខា", "ជម្រាបសួរ ពូហ៊ួរ! 🙏"],
    ["នីតា", "ពូហ៊ួរឡូយម្ល៉េះ! 😍"],
    ["ម៉េង", "សួស្តីឆ្នាំថ្មី ពូហ៊ួរ ២០២៧! 🎉"],
    ["ដារ៉ា", "ពូហ៊ួរ ផឹកទឹកតែក្ដៅផង! ☕"],
  ];
  function drawLiveFrame(t) {
    const k = inout(t, M.liveOn, M.liveOff, .26);
    if (k <= .001) return;
    const u = clamp((t - M.liveOn) / max(.1, M.liveOff - M.liveOn));
    const viewers = Math.round(120 + ease(u) * 1420);
    const khDig = s => String(s).replace(/\d/g, d => "០១២៣៤៥៦៧៨៩"[d]);

    pop(540, 930, k, 0, () => {
      // Sleek dark phone bezel framing the live 3D festival scene inside!
      const pw = 920, ph = 1520, px0 = -pw / 2, py0 = -ph / 2;
      g.save();
      // dim edges slightly outside phone bezel
      g.fillStyle = "rgba(8,6,24,.46)";
      g.beginPath(); g.rect(-600, -1000, 1200, 2000); g.roundRect(px0, py0, pw, ph, 72); g.fill("evenodd");
      // outer phone metal rim + bezel
      g.lineWidth = 22; g.strokeStyle = "#181424";
      g.beginPath(); g.roundRect(px0, py0, pw, ph, 72); g.stroke();
      g.lineWidth = 5; g.strokeStyle = "#7a7496";
      g.beginPath(); g.roundRect(px0 - 10, py0 - 10, pw + 20, ph + 20, 80); g.stroke();
      // top speaker notch
      box(-110, py0 + 22, 220, 42, 21, "#120f1c");
      // LIVE header bar
      box(px0 + 38, py0 + 92, 310, 84, 42, "rgba(18,14,36,.72)", "#fff", 3);
      g.save(); g.beginPath(); g.arc(px0 + 82, py0 + 134, 30, 0, 7); g.clip();
      g.fillStyle = "#ffd34d"; g.fillRect(px0 + 50, py0 + 100, 66, 66);
      portrait(g, "hour", { t, face: "shock", pose: POSE.rest, shades: 1, shadesDrop: .8 }, px0 + 82, py0 + 318, 1.32);
      g.restore();
      g.beginPath(); g.arc(px0 + 82, py0 + 134, 30, 0, 7); g.lineWidth = 3; g.strokeStyle = "#fff"; g.stroke();
      text("ពូហ៊ួរ LIVE", px0 + 128, py0 + 148, 34, "#fff", { al: "left" });

      // Red LIVE pill
      box(px0 + 368, py0 + 100, 178, 68, 20, "#e81e34", "#fff", 3);
      text("ផ្សាយផ្ទាល់", px0 + 457, py0 + 146, 30, "#fff", { f: "KKoulen, Latin" });

      // Viewer count pill
      box(px0 + 566, py0 + 100, 290, 68, 20, "rgba(18,14,36,.78)", "#fff", 3);
      // eye icon
      g.strokeStyle = "#fff"; g.lineWidth = 3.5;
      g.beginPath(); g.ellipse(px0 + 606, py0 + 134, 18, 11, 0, 0, 7); g.stroke();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(px0 + 606, py0 + 134, 5, 0, 7); g.fill();
      text(khDig(viewers), px0 + 706, py0 + 148, 36, "#ffe47a");
      // green up triangle
      g.fillStyle = "#3ce87a"; g.beginPath(); g.moveTo(px0 + 820, py0 + 118); g.lineTo(px0 + 836, py0 + 146); g.lineTo(px0 + 804, py0 + 146); g.closePath(); g.fill();

      // Floating animated hearts on right edge
      for (let i = 0; i < 8; i++) {
        const hu = ((t - M.liveOn) * .85 + i * .16) % 1;
        const hx = px0 + pw - 86 + sin(hu * 7 + i * 2) * 34;
        const hy = py0 + ph - 260 - hu * 520;
        const hs = (1 - hu * .3) * 24;
        g.save(); g.globalAlpha = sin(hu * PI); g.translate(hx, hy);
        g.fillStyle = ["#ff4d7d", "#ff7aa2", "#ffd24a", "#ff3b5c"][i % 4];
        g.beginPath(); g.moveTo(0, hs * .4);
        g.bezierCurveTo(-hs, -hs * .2, -hs * .6, -hs, 0, -hs * .35);
        g.bezierCurveTo(hs * .6, -hs, hs, -hs * .2, 0, hs * .4);
        g.fill(); g.restore();
      }

      // Scrolling Khmer live comments at bottom-left inside phone
      for (let i = 0; i < LIVE_CHATS.length; i++) {
        const showAt = M.liveOn + .22 + i * .42;
        if (t < showAt) continue;
        const ck = back((t - showAt) / .24);
        const cy = py0 + ph - 360 + i * 74;
        const [name, msg] = LIVE_CHATS[i];
        pop(px0 + 44, cy, ck, 0, () => {
          font(29);
          const line = `${name}: ${msg}`;
          const bw = min(690, g.measureText(line).width + 52);
          box(0, -44, bw, 58, 29, "rgba(14,12,34,.76)", "rgba(255,255,255,.35)", 2.5);
          text(name + ":", 24, -4, 28, "#ffd666", { al: "left" });
          const nw = g.measureText(name + ": ").width;
          text(msg, 24 + nw, -4, 28, "#fff", { al: "left" });
        });
      }
      g.restore();
    });
  }

  return (real, t, { horns, px }) => {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, 1080, 1920);

    // Loudspeaker sound waves when stage/desk mic is active
    const micLines = [7, 8, 9, 10, 19, 25];
    const micActive = micLines.some(n => on(t, S(n), E(n) + .12));
    if (micActive) {
      const lv = max(mouth.hour?.[floor(t * 30)] || 0, mouth.mc?.[floor(t * 30)] || 0);
      if (lv > .08) {
        for (const [x, y, ok] of horns) if (ok) {
          for (let i = 0; i < 3; i++) {
            const u = (t * 1.7 + i / 3) % 1;
            g.beginPath(); g.arc(x, y, 30 + u * 155, -.75, .75);
            g.strokeStyle = `rgba(255,226,122,${(1 - u) * min(1, lv * 2.1)})`;
            g.lineWidth = 9 * (1 - u) + 2; g.stroke();
          }
        }
      }
    }

    // Opening title over the Khmer bridge & glowing lotus canal
    pop(540, 440, inout(t, M.title + .12, M.desk - .08, .34), -.025, () => {
      text("ហៅខ្ញុំថា", 0, -55, 108, "#fff4d6", { f: "KKoulen, Latin", out: 24, oc: "#6b1028" });
      text("ថាងផូហ៊ួរ!", 0, 92, 152, GOLD, { f: "KKoulen, Latin", out: 30, oc: "#6b1028" });
      box(-260, 134, 520, 72, 36, "rgba(18,12,42,.76)", GOLD, 4);
      text("៣១ ធ្នូ • រឿងភូមិយើង ភាគ២", 0, 182, 34, "#fff4d6");
    });

    // Dramatic martial-arts golden nameplate cleanly ABOVE Chhenghour's yellow bucket hat
    {
      const k = inout(t, M.reveal, M.scratch - .05, .24);
      pop(540, 275, k * (1 + .03 * sin(t * 16)), -.02, () => {
        box(-355, -82, 710, 156, 36, "rgba(145,16,32,.92)", GOLD, 8);
        text("★ ថាងផូហ៊ួរ ★", 0, 22, 102, GOLD, { f: "KKoulen, Latin", out: 20, oc: "#3b0610" });
      });
    }

    // Confused village mishearing bubbles cleanly above the crowd!
    bubble(230, 745, inout(t, M.scratch + .18, M.mcCue + .15, .20), "ផូហ៊ួរ?", "#fff", INK, 50, -1);
    bubble(800, 520, inout(t, M.scratch + .55, M.mcCue + .20, .20), "ពូហ៊ួរ?!", "#fff5cc", "#c91c2b", 58, 1);

    // Comic "Typo!" badge tucked neatly below the stage LED screen (zero occlusion of ពូហ៊ួរ ២០២៧!)
    {
      const k = inout(t, M.ledBoom + .08, S(20) - .25, .24);
      pop(540, 1465, k, .018 * sin(t * 22), () => {
        box(-315, -52, 630, 104, 26, "#d91c28", "#fff", 6);
        text("វាយខុស! ➔ ពូហ៊ួរ ២០២៧", 0, 15, 44, "#fff", { f: "KKoulen, Latin" });
      });
    }

    // Viral Live-Stream Phone POV
    drawLiveFrame(t);

    // Grand Finale End Card over fireworks & Khmer bridge
    const e = clamp((t - M.end) / .55);
    if (e > 0) {
      g.fillStyle = `rgba(10,10,48,${.32 * ease(e)})`;
      g.fillRect(0, 0, 1080, 1920);
      pop(540, 440, back((t - M.end - .15) / .38), 0, () => {
        text("សួស្តីឆ្នាំថ្មី ២០២៧", 0, 0, 134, GOLD, { f: "KKoulen, Latin", out: 28, oc: "#6b1028" });
      });
      pop(540, 585, back((t - M.end - .55) / .35), 0, () => {
        text("ហៅខ្ញុំថា ថាងផូហ៊ួរ... មិនមែនពូហ៊ួរទេ!", 0, 0, 48, "#fff4d6", { out: 14, oc: INK });
      });
      pop(540, 720, back((t - M.end - .90) / .35), 0, () => {
        box(-295, -52, 590, 104, 52, "#fff8ea", INK, 6);
        logoAt(-266, -32, 62);
        text("រឿងភូមិយើង • Sroknh", 262, 14, 34, NAVY, { al: "right" });
      });
    }

    // Top-left series pill (hidden during Live-Stream POV and End Card so it stays super clean)
    if (t < M.end && !on(t, M.liveOn, M.liveOff)) {
      box(44, 78, 366, 74, 37, "#fff8ea", INK, 5);
      logoAt(66, 91, 48);
      text("រឿងភូមិយើង", 392, 126, 31, INK, { al: "right" });
    }

    // Captions with subtle bottom contrast scrim so Khmer letters are 100% legible on every shot
    const c = caps.find(([a, b]) => real >= a && real < b);
    if (c) {
      const L = wrap(c[3]), k = min(1, .92 + (real - c[0]) * 1.15);
      const sc = g.createLinearGradient(0, 1510, 0, 1870);
      sc.addColorStop(0, "rgba(10,6,26,0)");
      sc.addColorStop(.45, "rgba(10,6,26,.45)");
      sc.addColorStop(1, "rgba(10,6,26,.62)");
      g.fillStyle = sc;
      g.fillRect(0, 1510, 1080, 360);
      const fill = SPEAKER_COLOR[c[2]] || "#fff";
      L.forEach((s, i) => {
        g.save();
        g.shadowColor = "rgba(8,0,24,.90)"; g.shadowBlur = 18;
        g.translate(540, 1680 + (i - (L.length - 1) / 2) * 86);
        g.scale(k, k);
        text(s, 0, 0, SIZE, fill, { out: 14 });
        g.restore();
      });
    }
  };
}
