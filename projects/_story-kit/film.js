import { makeWorld } from "./engine.js";
import { loadMap } from "./map.js";
import { makePlayer } from "./player.js";
import { makeOverlay } from "./overlay.js";
const S = window.STORY;
async function build() {
  await document.fonts.ready; await document.fonts.load("700 50px KBat", "ក");
  const world = makeWorld(document.getElementById("scene"), !!S.light), map = await loadMap(world), play = makePlayer(world, map, S), over = makeOverlay(S); window.PLAY = play; window.WORLD = world;
  return t => { const shot = play.draw(t); over(t); return shot; };
}
let last = window.__hfThreeTime ?? 0; const ready = build();
addEventListener("hf-seek", e => { const t = last = Number(e.detail?.time) || 0; e.detail?.waitUntil?.(ready.then(d => { if (last === t) d(Math.min(S.length, t)); })); });
const draw = await ready; draw(last); window.__draw = draw;
window.__timelines = window.__timelines || {}; window.__timelines.main = gsap.timeline({ paused: true }).to({}, { duration: S.length });
