// 2D Canvas HUD & Storytelling Overlays for 'Alone in Front of the Palace' (NYE 2027).
// Crisp Khmer captions, date/rewind stamps, Lina's incoming call, Dec 14 "Seen" heartbreak chat,
// comic Heartbreak Combo tag, couple camera flash, 00:00 Lina midnight message, title & end cards.
import { portrait, POSE, clamp, ease, mix, back } from "./people.js";

const { lines, marks: M, mouth } = TIMING;
const S = n => lines[n - 1][0], E = n => lines[n - 1][1], on = (t, a, b) => t >= a && t < b;
const { sin, min, max, floor } = Math;
const INK = "#15101c", NAVY = "#0c2a86", GOLD = "#ffe27a", PINK = "#ff9cc4";
const seg = new Intl.Segmenter("km", { granularity: "word" });

const SONG = { title: "បួងសួង", by: "Nick IT" }, SONG2 = { title: "គាំង", by: "Nick IT ft. Chan Sreykhouch" };

const SPEAKER_COLOR = {
  nar: "#ffe89c",
  songha: "#ffd7b2",
  lina: "#ffd6ec",
  uncle: "#fff2b5",
  dara: "#d6f2ff",
  hour: "#fff5c2",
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

  // Song scene: old photos of the two of them on his phone. In the last one she fades out of the picture.
  const SHOTS = [
    { sky: ["#ffb978", "#ff7f8e"], a: ["heartL", "laugh"], b: ["heartR", "happy"] },
    { sky: ["#8fd8ff", "#d6f4ff"], a: ["cheer", "happy"], b: ["wave", "laugh"] },
    { sky: ["#3a2f7c", "#c56aa6"], a: ["slump", "soft"], b: ["rest", "happy"] },
  ];
  function photos(t) {
    if (t < M.photos || t > M.cry) return;
    const u = t - M.photos, len = M.cry - M.photos, k = ease(u / .45) * (1 - ease((u - len + .35) / .35)), STEP = 1.85;
    g.save(); g.globalAlpha = k; g.fillStyle = "rgba(8,8,32,.50)"; g.fillRect(0, 0, 1080, 1920); g.globalAlpha = 1;
    g.translate(540, 960 + (1 - k) * 1100 + 6 * sin(t * 1.4)); g.rotate(-.035 + .008 * sin(t * 1.1));
    box(-372, -610, 744, 1220, 84, "#15131f", "#4a4766", 8);
    g.beginPath(); g.roundRect(-340, -578, 680, 1156, 58); g.clip(); g.fillStyle = "#0b0a18"; g.fillRect(-340, -578, 680, 1156);
    const pos = min(2, floor(u / STEP) + ease((u % STEP - STEP + .4) / .4) * (u < 2 * STEP ? 1 : 0));
    SHOTS.forEach((p, i) => {
      const x = (i - pos) * 700; if (Math.abs(x) > 690) return;
      const gone = i === 2 ? ease((u - 2 * STEP - .9) / 1.3) : 0;
      g.save(); g.translate(x, 0); box(-312, -530, 624, 1050, 20, "#fff9ee");
      g.beginPath(); g.rect(-280, -498, 560, 860); g.clip();
      const q = g.createLinearGradient(0, -498, 0, 362); q.addColorStop(0, p.sky[0]); q.addColorStop(1, p.sky[1]); g.fillStyle = q; g.fillRect(-280, -498, 560, 860);
      g.fillStyle = "rgba(255,244,214,.55)"; for (let j = 0; j < 14; j++) { g.beginPath(); g.arc(-250 + (j * 97) % 520, -420 + (j * 143) % 420, 9 + (j * 7) % 20, 0, 7); g.fill(); }
      g.fillStyle = "rgba(60,36,80,.35)"; g.fillRect(-280, 285, 560, 80);
      if (gone < 1) { g.save(); g.globalAlpha = 1 - gone; portrait(g, "lina", { t, id: 2, face: p.b[1], pose: POSE[p.b[0]], blush: 1, turn: -.35 }, 126, 372, 3.5); g.restore(); }
      portrait(g, "songha", { t, id: 1, face: p.a[1], pose: POSE[p.a[0]], turn: .35 * (1 - gone) }, -126, 372, 3.5);
      if (gone) { g.fillStyle = `rgba(38,44,92,${.45 * gone})`; g.fillRect(-280, -498, 560, 860); }
      g.restore();
      g.save(); g.translate(x, 446); g.fillStyle = gone ? "#8d8aa6" : "#ff5f96"; g.scale(2.6, 2.6); g.beginPath(); g.moveTo(0, 8); g.bezierCurveTo(-16, -3, -8, -14, 0, -5); g.bezierCurveTo(8, -14, 16, -3, 0, 8); g.fill(); g.restore();
    });
    // His tears land on the glass
    for (const [a, x, y, r] of [[1.2, -170, 160, 20], [2.7, 150, -120, 25], [3.9, -40, 40, 31], [4.7, 190, 250, 24], [5.2, -200, -230, 28]]) {
      const d = u - a; if (d < 0) continue;
      const f = min(1, d / .16);
      if (f < 1) { g.fillStyle = "rgba(190,234,255,.9)"; g.beginPath(); g.ellipse(x, y - 520 * (1 - f), r * .5, r, 0, 0, 7); g.fill(); continue; }
      const w = ease((d - .16) / .35);
      g.strokeStyle = `rgba(214,242,255,${.8 * (1 - w)})`; g.lineWidth = 5; g.beginPath(); g.ellipse(x, y, r * (1 + 2.4 * w), r * (1 + 2.1 * w), 0, 0, 7); g.stroke();
      const run = ease((d - .7) / 1.4) * 150;
      g.fillStyle = "rgba(176,226,255,.38)"; g.beginPath(); g.roundRect(x - r * .35, y, r * .7, run + 1, r * .3); g.fill();
      g.fillStyle = "rgba(186,232,255,.62)"; g.beginPath(); g.ellipse(x, y + run, r, r * 1.08, 0, 0, 7); g.fill();
      g.fillStyle = "rgba(255,255,255,.9)"; g.beginPath(); g.ellipse(x - r * .34, y + run - r * .4, r * .24, r * .16, -.6, 0, 7); g.fill();
    }
    g.restore();
  }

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

    // 1. Opening Title over the glowing Royal Palace & Chaktomuk River
    pop(540, 395, inout(t, M.title, M.rewind - .08, .32), -.02, () => {
      text("ផឹកម្នាក់ឯង...", 0, -45, 118, "#fff6dc", { f: "KKoulen, Latin", out: 24, oc: "#3d0e2a" });
      text("មុខព្រះបរមរាជវាំង", 0, 96, 114, GOLD, { f: "KKoulen, Latin", out: 26, oc: "#4a1228" });
      box(-280, 140, 560, 70, 35, "rgba(14,12,44,.78)", GOLD, 4);
      text("៣១ ធ្នូ ២០២៦ • មាត់ទន្លេចតុមុខ", 0, 188, 33, "#fff4d8");
    });

    // 2. Rewind Flashback Banner (31 Dec -> 12 Dec — clearly mid-December!)
    pop(540, 290, inout(t, M.rewind, M.dec12 + 1.4, .20), 0, () => {
      box(-360, -58, 720, 116, 30, "rgba(180,22,42,.92)", "#fff4d8", 6);
      text("◄◄ ត្រឡប់ទៅ ១២ ធ្នូ ២០២៦", 0, 18, 52, "#fff8e0", { f: "KKoulen, Latin" });
    });

    // 3. Persistent clean Date Stamp Pill during Mid-December Flashbacks (Dec 12 & Dec 14!)
    if (on(t, M.dec12, M.seenEnd)) {
      const is14 = t >= M.dec14;
      const label = is14 ? "១៤ ធ្នូ ២០២៦ • កាហ្វេភ្នំពេញ" : "១២ ធ្នូ ២០២៦ • ម៉ោង ១១:៣០ យប់";
      box(46, 174, 520, 62, 31, "rgba(22,16,44,.82)", "#ff8aa8", 3.5);
      text(label, 306, 216, 28, "#ffe4ec");
    }

    // 4. Lina's Incoming Call Card (Dec 12 Coding Crunch)
    {
      const k = inout(t, S(5) - .25, E(6) + .1, .24);
      pop(780, 445, k, .03 * sin(t * 20), () => {
        box(-225, -145, 450, 290, 36, "rgba(18,16,42,.90)", PINK, 6);
        g.save(); g.beginPath(); g.arc(0, -34, 68, 0, 7); g.clip();
        g.fillStyle = "#ffeaf4"; g.fillRect(-72, -106, 144, 144);
        portrait(g, "lina", { t, face: "happy", talk: mouth.lina?.[floor(t * 30)] || 0, pose: POSE.wave }, 0, 165, 1.55);
        g.restore();
        g.beginPath(); g.arc(0, -34, 68, 0, 7); g.lineWidth = 5; g.strokeStyle = PINK; g.stroke();
        text("លីណា • កំពុងខល", 0, 82, 32, "#fff");
        text("📞 ១២ ធ្នូ", 0, 122, 26, "#86f4a8");
      });
    }

    // 5. Heartbreak Phone Screen: "Seen • 14 December" (17 days of silence!)
    {
      const k = inout(t, M.seen, M.seenEnd, .28);
      pop(540, 725, k, 0, () => {
        box(-355, -315, 710, 630, 50, "rgba(14,16,38,.94)", "#7e86b2", 8);
        // Header bar
        box(-330, -290, 660, 108, 34, "#1e224c");
        g.save(); g.beginPath(); g.arc(-260, -236, 38, 0, 7); g.clip();
        g.fillStyle = "#ffeaf4"; g.fillRect(-300, -276, 80, 80);
        portrait(g, "lina", { t, face: "sad", pose: POSE.rest }, -260, -110, .92);
        g.restore();
        text("លីណា", -196, -242, 38, "#fff", { al: "left" });
        text("អសកម្មតាំងពី ១៤ ធ្នូ", -196, -204, 24, "#a8b2dc", { al: "left" });

        // Songha's blue unanswered bubbles
        box(-90, -142, 395, 76, 28, "#2974e6");
        text("អូន... បងសុំទោសណា 🙏", 275, -92, 30, "#fff", { al: "right" });
        box(-200, -42, 505, 76, 28, "#2974e6");
        text("បងធ្វើ Sroknh ជិតចប់ហើយ អូន...", 275, 8, 30, "#fff", { al: "right" });
        box(-90, 58, 395, 76, 28, "#2974e6");
        text("ឆ្លងឆ្នាំនេះ ទៅមើលវាំងអត់?", 275, 108, 30, "#fff", { al: "right" });

        // Painful "Seen Dec 14" tag!
        box(-265, 168, 530, 88, 28, "rgba(218,38,68,.24)", "#ff6b8a", 4);
        text("✓✓ បានអាន • ១៤ ធ្នូ (១៧ ថ្ងៃហើយ)", 0, 224, 30, "#ff9eb5");
      });
    }

    // 6. Comic "Heartbreak Combo" Tag when Uncle drops the free tissue box!
    pop(540, 310, inout(t, S(13) + 1.2, E(14) + .1, .22), -.03, () => {
      box(-365, -62, 730, 124, 30, "rgba(210,36,84,.92)", "#fff4d8", 6);
      text("ឈុតខូចចិត្តឆ្លងឆ្នាំ • ហ្វ្រីក្រដាសជូតទឹកភ្នែក!", 0, 16, 39, "#fff9e2", { f: "KKoulen, Latin" });
    });

    // 6b. Song credit: small when the song first starts, big while Songha listens
    pop(540, 245, inout(t, .5, M.title - .1, .3), 0, () => {
      box(-330, -40, 660, 80, 40, "rgba(18,16,44,.86)", GOLD, 4);
      note(-282, 14, 1);
      text(`${SONG.title} • ${SONG.by}`, 22, 11, 32, "#fff4d8");
    });
    pop(540, 450, inout(t, M.dec14 + 1.2, M.seen - .2, .3), 0, () => {
      box(-330, -36, 660, 72, 36, "rgba(18,16,44,.86)", GOLD, 4);
      note(-286, 13, .9);
      text(`${SONG2.title} • ${SONG2.by}`, 22, 10, 29, "#fff4d8");
    });
    photos(t);
    pop(540, 330, inout(t, M.sadTurn + .7, M.photos - .1, .35), 0, () => {
      box(-420, -112, 840, 224, 44, "rgba(18,16,44,.90)", GOLD, 6);
      box(-388, -80, 160, 160, 28, "#f2702a", INK, 5);
      note(-322, 38, 2.5);
      text(`បទ៖ ${SONG.title}`, -196, -28, 58, GOLD, { al: "left" });
      text("ច្រៀងដោយ", -196, 26, 30, "#c9cdf0", { al: "left" });
      text(SONG.by, -196, 76, 36, "#fff", { al: "left", f: "Latin" });
      for (let i = 0; i < 6; i++) { const h = 14 + 30 * Math.abs(sin(t * (3.1 + i * .7) + i * 1.9)); box(268 + i * 20, -22 - h, 11, h, 5, PINK); }
    });

    // 7. Camera Shutter Flash when Songha photographs Dara & Nita!
    if (on(t, M.flash, M.flash + .45)) {
      const fl = 1 - clamp((t - M.flash) / .45);
      g.fillStyle = `rgba(255,252,240,${fl * .88})`;
      g.fillRect(0, 0, 1080, 1920);
    }
    pop(540, 325, inout(t, M.flash + .08, E(16) + .2, .18), .02, () => {
      box(-220, -48, 440, 96, 26, "rgba(18,16,38,.86)", "#fff", 5);
      text("📸 ១... ២... ៣! 💔", 0, 15, 42, "#ffe57a");
    });

    // 8. Dramatic Midnight Countdown Big Numbers (5-4-3-2-1 matched to voice -> 2027!)
    if (on(t, S(24), E(24) + 1.2)) {
      const u = clamp((t - S(24)) / (E(24) - S(24)));
      const labels = ["៥", "៤", "៣", "២", "១", "២០២៧!"];
      const idx = u < .11 ? 0 : u < .22 ? 1 : u < .33 ? 2 : u < .44 ? 3 : u < .56 ? 4 : 5;
      const beat = idx < 5 ? (u - idx * .11) / .11 : (u - .56) / .44;
      const sc = idx === 5 ? back(min(1, beat * 2.5)) : 1 + .25 * (1 - ease(beat * 2));
      pop(540, 420, sc, 0, () => {
        text(labels[idx], 0, 40, idx === 5 ? 168 : 210, GOLD, { f: "KKoulen, Latin", out: 30, oc: "#6b0e28" });
      });
    }

    // 9. Midnight Surprise Message Notification from Lina (00:00 • 1 Jan 2027)!
    {
      const k = inout(t, M.ping, M.linaReveal + .35, .26);
      pop(540, 345, k, 0, () => {
        box(-430, -108, 860, 216, 40, "rgba(18,16,44,.92)", PINK, 6);
        g.save(); g.beginPath(); g.arc(-335, 0, 56, 0, 7); g.clip();
        g.fillStyle = "#ffeaf4"; g.fillRect(-395, -60, 120, 120);
        portrait(g, "lina", { t, face: "soft", pose: POSE.rest }, -335, 160, 1.32);
        g.restore();
        g.beginPath(); g.arc(-335, 0, 56, 0, 7); g.lineWidth = 4; g.strokeStyle = PINK; g.stroke();
        text("លីណា • 00:00 (១ មករា ២០២៧)", -254, -36, 28, "#ff9ec4", { al: "left" });
        text("អូនឃើញបងផឹកម្នាក់ឯងមុខវាំងហើយ...", -254, 18, 34, "#fff", { al: "left" });
        text("ងាកក្រោយមក! 🧋", -254, 66, 32, GOLD, { al: "left" });
      });
    }

    // 10. Grand Finale End Card over Royal Palace & Fireworks
    const e = clamp((t - M.end) / .55);
    if (e > 0) {
      g.fillStyle = `rgba(10,10,44,${.30 * ease(e)})`;
      g.fillRect(0, 0, 1080, 1920);
      pop(540, 390, back((t - M.end - .12) / .38), 0, () => {
        text("សួស្តីឆ្នាំថ្មី ២០២៧", 0, 0, 128, GOLD, { f: "KKoulen, Latin", out: 28, oc: "#6b1028" });
      });
      pop(540, 520, back((t - M.end - .48) / .35), 0, () => {
        text("ទោះរវល់យ៉ាងណា កុំភ្លេចមនុស្សក្បែរខ្លួនណា!", 0, 0, 44, "#fff5dc", { out: 14, oc: INK });
      });
      pop(540, 650, back((t - M.end - .82) / .35), 0, () => {
        box(-355, -52, 710, 104, 52, "#fff8ea", INK, 6);
        logoAt(-322, -32, 62);
        text("sroknh.com • edu.sroknh.com", 322, 13, 33, NAVY, { al: "right", f: "Latin" });
      });
    }

    pop(540, 768, back((t - M.end - 1.2) / .35), 0, () => {
      box(-355, -42, 710, 84, 42, "rgba(18,16,44,.88)", GOLD, 4);
      note(-318, 14, .9);
      text(`បទចម្រៀង៖ ${SONG.title}, ${SONG2.title} • ${SONG2.by}`, 20, 10, 25, "#fff4d8");
    });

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
