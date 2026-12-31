// Quick still pictures without the video tool:  node shots.mjs OUT_FOLDER 1.5 2 7.25 [--page other.html] [--scale .5]
import http from "http"; import fs from "fs"; import path from "path"; import puppeteer from "../../node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";
const here = path.dirname(new URL(import.meta.url).pathname.replace(/%20/g, " ")), a = process.argv.slice(2), opt = (n, d) => { const i = a.indexOf(n); return i < 0 ? d : a.splice(i, 2)[1]; };
const page = opt("--page", "index.html"), scale = +opt("--scale", .5), out = a.shift(), times = a.map(Number); fs.mkdirSync(out, { recursive: true });
const type = { ".js": "text/javascript", ".html": "text/html", ".css": "text/css" };
const srv = http.createServer((q, r) => { const f = path.join(here, decodeURIComponent(q.url.split("?")[0])); if (!f.startsWith(here) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": type[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(0, "127.0.0.1");
await new Promise(r => srv.once("listening", r));
const dir = process.env.HOME + "/Library/Caches/ms-playwright/chromium-1234", find = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) { const r = find(p); if (r) return r; } else if (/^(Google Chrome for Testing|Chromium)$/.test(e.name) && p.includes("MacOS")) return p; } };
const b = await puppeteer.launch({ executablePath: find(dir), headless: true, args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] }), p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
p.on("console", m => { if (/error|warn/.test(m.type()) && !/favicon|404/.test(m.text())) console.log(m.type(), m.text().slice(0, 900)); }); p.on("pageerror", e => { console.log("PAGE", String(e.stack || e).slice(0, 900)); process.exit(1); });
await p.goto(`http://127.0.0.1:${srv.address().port}/${page}`); const t0 = Date.now();
await p.waitForFunction("window.__draw", { timeout: 30000 }).catch(() => { console.log("not ready"); process.exitCode = 1; }); console.log("ready", Date.now() - t0, "ms", await p.evaluate(() => { const g = document.createElement("canvas").getContext("webgl2"), e = g.getExtension("WEBGL_debug_renderer_info"); return e && g.getParameter(e.UNMASKED_RENDERER_WEBGL); }));
if (!process.exitCode) for (const t of times) { const s = Date.now(); await p.evaluate(t => window.__draw(t), t); await p.screenshot({ path: path.join(out, `t${t.toFixed(2).padStart(6, "0")}.jpg`), type: "jpeg", quality: 88, clip: { x: 0, y: 0, width: 1080, height: 1920, scale } }); console.log(t, Date.now() - s, "ms"); }
await b.close(); srv.close();
