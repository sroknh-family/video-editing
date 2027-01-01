// Quick still pictures without the video tool:  node shots.mjs OUT_FOLDER 1.5 2 7.25 [--root FOLDER] [--page other.html] [--scale .5]
import http from "http"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url"; import puppeteer from "../../node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";
const here = path.dirname(fileURLToPath(import.meta.url)), a = process.argv.slice(2), opt = (n, d) => { const i = a.indexOf(n); return i < 0 ? d : a.splice(i, 2)[1]; };
const root = path.resolve(opt("--root", here)), page = opt("--page", "index.html"), scale = +opt("--scale", .5), out = a.shift(), times = a.map(Number); fs.mkdirSync(out, { recursive: true });
const type = { ".js": "text/javascript", ".html": "text/html", ".css": "text/css", ".json": "application/json", ".glb": "model/gltf-binary" };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0])); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": type[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0, "127.0.0.1");
await new Promise(r => srv.once("listening", r));
// any Chrome on this computer: the one that came with the tools, or the normal one
const home = process.env.HOME || process.env.USERPROFILE, find = d => { if (!fs.existsSync(d)) return; for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) { const r = find(p); if (r) return r; } else if (/^(Google Chrome for Testing|Chromium)$/.test(e.name) && p.includes("MacOS") || /^(chrome|chrome\.exe|chrome-headless-shell|chrome-headless-shell\.exe)$/.test(e.name) && e.isFile()) return p; } };
const chrome = process.env.CHROME || [`${home}/.cache/hyperframes`, `${home}/.cache/puppeteer`, `${home}/Library/Caches/ms-playwright`, `${home}/AppData/Local/ms-playwright`].map(find).find(Boolean) || ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "C:/Program Files/Google/Chrome/Application/chrome.exe", "/usr/bin/google-chrome"].find(p => fs.existsSync(p));
if (!chrome) { console.log("Install Google Chrome first"); process.exit(1); }
// Windows: Direct3D needs minutes to prepare the map's materials, so Vulkan is tried first, then OpenGL, then the browser's own choice
let b, p; for (const mode of { darwin: ["metal"], win32: ["vulkan", "gl", ""] }[process.platform] || [""]) {
  b = await puppeteer.launch({ executablePath: chrome, headless: true, args: [...(mode ? [`--use-angle=${mode}`] : []), "--enable-gpu", "--ignore-gpu-blocklist"] }); p = await b.newPage();
  if (process.platform !== "win32" || !mode || await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2"), e = g && g.getExtension("WEBGL_debug_renderer_info"); return !!e && !/SwiftShader|Basic Render/.test(g.getParameter(e.UNMASKED_RENDERER_WEBGL)); })) break;
  await b.close();
}
await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
p.on("console", m => { if (/error|warn/.test(m.type()) && !/favicon|404/.test(m.text())) console.log(m.type(), m.text().slice(0, 900)); }); p.on("pageerror", e => { console.log("PAGE", String(e.stack || e).slice(0, 900)); process.exit(1); });
await p.goto(`http://127.0.0.1:${srv.address().port}/${page}`); const t0 = Date.now();
await p.waitForFunction("window.__draw", { timeout: 120000 }).catch(() => { console.log("not ready"); process.exitCode = 1; }); console.log("ready", Date.now() - t0, "ms", await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2"), e = g.getExtension("WEBGL_debug_renderer_info"); return e && g.getParameter(e.UNMASKED_RENDERER_WEBGL); }));
if (!process.exitCode) for (const t of times) { const s = Date.now(); await p.evaluate(t => window.__draw(t), t); await p.screenshot({ path: path.join(out, `t${t.toFixed(2).padStart(6, "0")}.jpg`), type: "jpeg", quality: 88, clip: { x: 0, y: 0, width: 1080, height: 1920, scale } }); console.log(t, Date.now() - s, "ms"); }
await b.close(); srv.close();
