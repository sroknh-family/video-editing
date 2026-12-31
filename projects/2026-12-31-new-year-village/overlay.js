// Everything flat on top of the 3D picture: captions, chat bubbles, the phone screen, titles.
import { clamp, ease, mix } from "./cast.js";
const { lines, marks: M } = TIMING, L = [null, ...lines], S = n => L[n][0], E = n => L[n][1], at = (n, p) => mix(S(n), E(n), p), pop = u => { u = clamp(u); return u <= 0 ? 0 : 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2; }, { sin, PI } = Math;
const ICON = { cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 2.5v4M16 2.5v4"/></svg>', cls: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 6C9 4 5 4 3 5v14c2-1 6-1 9 1 3-2 7-2 9-1V5c-2-1-6-1-9 1zM12 6v14"/></svg>', file: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"><path d="M3 7a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>' };
// a caption is cut at the end of a sentence; two short lines at most
const SPLIT = { 2: ["ឈប់សិន! ឆ្នាំថ្មី កុំទាន់មក!", "អញនៅសល់ប៊ូតុងមួយទៀត!"], 5: ["គេឆ្លងឆ្នាំអស់ហើយ!", "ហែងនៅឆ្លង Error ទៀត?"], 6: ["ប្រាំនាទីទៀត!", "អញកំពុងធ្វើ sroknh edu!"], 7: ["ប្រាំនាទីស្អី?", "ឯងថាអញ្ចឹង<br>តាំងពីបុណ្យអុំទូក!"], 9: ["សូមស្វាគមន៍!", "យប់នេះ អ្នកណាមិនរាំ<br>ត្រូវលាងចាន!"], 10: ["ញ៉ាំ! រាំ! លេង!", "បិទកុំព្យូទ័រភ្លាម អាប្រុស!"], 11: ["ដៃមួយរាំ ដៃមួយវាយកូដ!", "ឡូយអត់?"], 16: ["រាំស្អីកើត!", "សិស្សសាមសិបនាក់<br>សួរសំណួរតែមួយ!"], 17: ["អ្នកគ្រូ ស្អែករៀនទេ?", "អ្នកគ្រូ ស្អែករៀនទេ?"], 18: ["ហ្នឹងហើយ!", "បានជាខ្ញុំធ្វើ sroknh edu!"], 19: ["កាលវិភាគ ថ្នាក់ ឯកសារ<br>នៅកន្លែងតែមួយ!"], 20: ["ប្ដូរម៉ោងតែម្ដង<br>សិស្សដឹងទាំងអស់!", "អត់បាច់ឆ្លើយសាមសិបដង!"], 21: ["ល្អណាស់!", "ប្ដូរថ្នាក់ស្អែក ទៅថ្ងៃច័ន្ទ!"], 23: ["ឈប់សិន! ឆ្នាំថ្មី កុំទាន់មក!", "នៅសល់ប៊ូតុងមួយទៀត!"], 24: ["មួយ!", "សួស្តីឆ្នាំថ្មី!"], 25: ["ស្អែកអត់រៀនទេ!", "រួចខ្លួនហើយ!"], 27: ["រោទ៍ឱ្យវារោទ៍ទៅ!", "ស្អែកចាំមើល!"] };
export function makeOverlay(project) {
  const over = document.getElementById("over"), list = [];
  const el = (cls, html, a, b, f, style = "") => { const e = document.createElement("div"); e.className = cls; e.innerHTML = html; e.style.cssText = style; over.append(e); list.push([a, b, e, f]); return e; };
  const place = (e, x, y, k = 1, r = 0, o = 1) => { e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotate(${r.toFixed(2)}deg) scale(${Math.max(.001, k).toFixed(3)})`; e.style.opacity = o.toFixed(3); };

  el("chip", '<img src="assets/sroknh-logo.webp" alt="Sroknh"><span>រឿងភូមិយើង</span>', 0, M.end, () => {}, "z-index:9");
  // titles
  el("title", "៦ ម៉ោងមុន<small>ថ្ងៃទី ៣១ ធ្នូ</small>", M.card, M.card + 1.75, (e, t) => { const u = t - M.card; place(e, 0, 40 * (1 - ease(u / .3)), pop(u / .35), 0, 1 - ease((u - 1.45) / .3)); });
  el("title", "ព្រឹកឡើង<small>ថ្ងៃទី ១ មករា</small>", M.morning + .35, M.morning + 2.1, (e, t) => { const u = t - M.morning - .35; place(e, 0, 0, pop(u / .35), 0, 1 - ease((u - 1.45) / .3)); });
  // sad song notes
  for (let i = 0; i < 9; i++) el("bub", "♪", M.home, S(4) - .12, (e, t) => { const q = ((t - M.home) * .42 + i / 9) % 1; place(e, 690 + (i % 2 ? 150 : -40) * q + 40 * sin(q * 9 + i), 760 - 560 * q, .8 + .5 * q, 14 * sin(q * 7 + i), sin(PI * q)); }, "background:none;box-shadow:none;color:#cfe0ff;font-size:96px;padding:0;-webkit-text-stroke:6px #2a2350;paint-order:stroke fill;font-family:sans-serif");

  // the teacher's phone fills with the same question
  const Q = ["អ្នកគ្រូ ស្អែករៀនទេ?", "ស្អែករៀនទេ អ្នកគ្រូ?", "អ្នកគ្រូ! ស្អែករៀនអត់?", "អ្នកគ្រូ ស្អែករៀនទេ???"], face = ["#f57a2a", "#3a78d8", "#2f9e6a", "#e2437c", "#9b5bd0", "#ffc933"], from = S(16) - .1, end = S(18) - .12, N = 30;
  const when = i => i < 3 ? M.teacher + [.1, .45, .7][i] : mix(from, E(17) - .2, ((i - 3) / (N - 4)) ** .85);
  for (let i = 0; i < N; i++) { const h = (i * i * 31 + i * 53) % 97 / 97, g = (i * 6577) % 89 / 89, x = i < 3 ? [90, 520, 210][i] : 20 + h * 560, y = i < 3 ? [420, 540, 670][i] : 230 + ((i * 5) % 14) * 82 + g * 26; el("bub", `<i style="background:${face[i % 6]}"></i>${Q[i % 4]}`, when(i), end, (e, t) => { const u = t - when(i), out = ease((t - end + .22) / .2); place(e, x + 5 * sin(t * 22 + i) * (t > S(17) ? 1 : .2), y + 1200 * out * (i % 2 ? 1 : -1), pop(u / .22) * (.92 + .22 * g), (h - .5) * 9, 1); }); }
  const cnt = el("count", "", M.teacher + .1, end, (e, t) => { let n = 0; for (let i = 0; i < N; i++) if (t >= when(i)) n++; const kh = String(n).replace(/\d/g, d => "០១២៣៤៥៦៧៨៩"[d]); if (e.textContent !== kh) e.textContent = kh; place(e, 0, 0, 1 + .18 * Math.max(0, 1 - ((t * 7) % 1) * 2), 0, 1); }); cnt.style.zIndex = 3;

  // the phone with sroknh edu
  const p0 = M.app, p1 = S(21) - .1, move = at(20, .12), moved = at(20, .34);
  const ph = el("phone", `<div class="screen"><div class="kr"></div><h1>sroknh <em>edu</em></h1><h2>កាលវិភាគ</h2>
    <div class="day" style="top:250px">ថ្ងៃសុក្រ 1 មករា</div><div class="day" style="top:530px">ថ្ងៃច័ន្ទ 4 មករា</div>
    <div class="les gone" style="top:330px;border-style:dashed;border-width:5px;border-color:#b9c3ea;background:none;box-shadow:none"></div><div class="les card" style="top:330px">ថ្នាក់ពេលល្ងាច<small>5:00 PM, បន្ទប់ 1</small></div>
    <div class="toast" style="left:26px;top:818px;font-size:32px;padding:16px 26px 16px 18px"><b>✓</b><span>សិស្ស ៣០ នាក់ដឹងហើយ<small>កាលវិភាគប្ដូរតាមគ្រប់គ្នា</small></span></div>
    <div class="tabs"><div>${ICON.cal}កាលវិភាគ</div><div>${ICON.cls}ថ្នាក់</div><div>${ICON.file}ឯកសារ</div></div></div>`, p0, p1, (e, t) => {
    const a = pop((t - p0) / .4), out = ease((t - p1 + .25) / .25); place(e, 0, 1500 * (1 - ease((t - p0) / .4)) + 1600 * out, 1 - .06 * ease((t - S(20)) / .3) * 0, 5 - 4 * a + 1.2 * sin(t * 1.6), 1);
    const u = ease((t - move) / (moved - move)); e.card.style.transform = `translate(0,${280 * u}px) rotate(${-5 * sin(PI * u)}deg) scale(${1 + .08 * sin(PI * u)})`; e.gone.style.opacity = u; const v = pop((t - moved - .12) / .3); e.toast.style.transform = `scale(${Math.max(.001, v)})`; e.toast.style.opacity = v > 0 ? 1 : 0;
    e.tabs.forEach((d, i) => { const h = t < S(20) ? pop((t - at(19, [.02, .33, .52][i])) / .25) : 1; d.style.color = h > .5 ? "#f2702a" : "#6b7393"; d.style.transform = `scale(${1 + .16 * sin(PI * clamp((t - at(19, [.02, .33, .52][i])) / .35))})`; });
  }); ph.card = ph.querySelector(".card"); ph.gone = ph.querySelector(".gone"); ph.toast = ph.querySelector(".toast"); ph.tabs = [...ph.querySelectorAll(".tabs div")];
  [["cal", "កាលវិភាគ", .02], ["cls", "ថ្នាក់", .33], ["file", "ឯកសារ", .52]].forEach(([ic, w, p], i) => el("feat", ICON[ic] + w, at(19, p), S(20) - .02, (e, t) => { const u = t - at(19, p), out = ease((t - S(20) + .2) / .18); place(e, -700 * (1 - ease(u / .22)) - 900 * out, 1000 + i * 124, .85 + .15 * pop(u / .3), -3 + 1.5 * i, 1); }));

  // the button at midnight
  const b0 = E(23) + .08, b1 = S(24) + .02;
  const pr = el("press", `<p>ថ្នាក់ពេលល្ងាច<br>ថ្ងៃសុក្រ → ថ្ងៃច័ន្ទ</p><div class="btn">ប្ដូរម៉ោង</div><svg viewBox="0 0 1080 1920"><g class="h"><path d="M900,2100 Q860,1500 620,1010" stroke="#b98470" stroke-width="124" fill="none" stroke-linecap="round"/><path d="M900,2100 Q860,1500 620,1010" stroke="#17131c" stroke-width="108" fill="none" stroke-linecap="round"/><circle cx="640" cy="1080" r="112" fill="#17131c"/><path d="M620,1060 L560,880" stroke="#17131c" stroke-width="74" stroke-linecap="round"/><path d="M700,1040 L740,960 M735,1080 L800,1020" stroke="#17131c" stroke-width="62" stroke-linecap="round"/></g></svg>`, b0, b1, (e, t) => { const u = clamp((t - b0) / (M.press - b0)), q = ease(u * 1.05) ** 2, d = ease((t - M.press + .05) / .06); e.h.setAttribute("transform", `translate(${220 * (1 - q)},${620 * (1 - q) + 26 * d})`); e.btn.style.transform = `translateY(${28 * d}px)`; e.btn.style.boxShadow = `0 ${34 - 28 * d}px 0 #b84a12, 0 60px 80px rgba(80,30,0,.35)`; const z = 1 + .10 * u + .06 * d; e.style.transform = `scale(${z})`; }); pr.h = pr.querySelector(".h"); pr.btn = pr.querySelector(".btn");
  el("fade", "", M.press + .1, M.boom + .35, (e, t) => { e.style.opacity = t < S(24) ? .0 : .85 * (1 - ease((t - M.boom) / .35)) * ease((t - M.boom + .06) / .06); });
  // every phone gets the message
  const msg = (a, b, x, y, k, i) => el("toast", `<b>ស</b><span>ថ្នាក់ស្អែក ប្ដូរទៅថ្ងៃច័ន្ទ<small>sroknh edu, ឥឡូវនេះ</small></span>`, a, b, (e, t) => { const u = t - a; place(e, x, y - 26 * u, k * pop(u / .28), (i % 2 ? 1 : -1) * 3, 1 - ease((t - b + .25) / .25)); }, "transform-origin:50% 100%");
  [[60, 860, .78], [390, 1010, .86], [20, 1160, .92], [420, 700, .7], [330, 1270, .95], [40, 560, .66]].forEach(([x, y, k], i) => msg(M.boom + .75 + i * .16, S(25) - .12 + i * .01, x, y, k, i));
  msg(S(26) - .1, E(27) + .1, 200, 330, 1.0, 1);
  el("toast", `<b>ស</b><span>ថ្នាក់ថ្ងៃសុក្រ ប្ដូរទៅថ្ងៃច័ន្ទ<small>sroknh edu, ម្សិលមិញ 12:00 AM</small></span>`, at(30, .25), S(31) - .05, (e, t) => { const u = t - at(30, .25); place(e, 170, 330, 1.05 * pop(u / .3), -2, 1); });
  // end
  const en = el("end", `<div class="wm">sroknh <em>edu</em></div><p>កាលវិភាគតែមួយ<br>គ្រប់គ្នាទាន់ម៉ោង</p><div class="url">edu.sroknh.com</div>`, M.end + .1, M.length + 1, (e, t) => { const u = t - M.end - .1; e.a.style.transform = `scale(${pop(u / .4)})`; e.b.style.transform = `translateY(${70 * (1 - ease((u - .25) / .4))}px)`; e.b.style.opacity = ease((u - .25) / .3); e.c.style.transform = `scale(${pop((u - .7) / .4) * (1 + .025 * sin(t * 5))})`; }); [en.a, en.b, en.c] = en.children;

  // the countdown, one big word for each number
  for (const n of [1, 22]) { const w = (E(n) - S(n)) / 4; ["ប្រាំ!", "បួន!", "បី!", "ពីរ!"].forEach((p, j) => el("big", p, S(n) + j * w, Math.min(S(n) + (j + 1) * w, S(n + 1) - .04), (e, t) => { const u = t - S(n) - j * w; place(e, 0, 0, .6 + .4 * pop(u / .18)); })); }
  // captions
  lines.forEach(([s, e, who, text], i) => { const n = i + 1; if (n === 33) return; const parts = SPLIT[n] || (n === 1 || n === 22 ? ["ប្រាំ!", "បួន!", "បី!", "ពីរ!"] : [text.replace("Error", "Error")]), size = parts.map(p => p.replace(/<br>/g, "").length), all = size.reduce((a, b) => a + b); let a = s - .04; if (n === 1 || n === 22) return; parts.forEach((p, j) => { const b = n === 23 && j === parts.length - 1 ? E(23) + .06 : j === parts.length - 1 ? Math.min(e + .22, lines[i + 1] ? lines[i + 1][0] - .02 : 1e9) : a + (e - s) * size[j] / all; el("cap", `<span>${p}</span>`, a, b, (el, t) => { const u = clamp((t - a0) / .1); el.style.transform = `scale(${.92 + .08 * u})`; }); const a0 = a; a = b; }); });
  return t => { for (const [a, b, e, f] of list) { const on = t >= a && t < b; if (e._on !== on) { e.style.visibility = on ? "visible" : "hidden"; e._on = on; } if (on) f(e, t); } };
}
