// Looks at the real Telegram login. It taps the button once and stops: it never types a phone number.
// node projects/NAME/look-telegram.mjs CHROME OUT_FOLDER
import puppeteer from "puppeteer-core";
const [, , chrome, out] = process.argv, wait = ms => new Promise(r => setTimeout(r, ms));
const b = await puppeteer.launch({ executablePath: chrome, headless: true });
const setup = async p => { await p.setViewport({ width: 412, height: 780, deviceScaleFactor: 3, isMobile: true, hasTouch: true }); await p.setExtraHTTPHeaders({ "Accept-Language": "km" }); };
const p = await b.newPage(); await setup(p);
p.on("framenavigated", f => f === p.mainFrame() && console.log("page:", f.url().split("?")[0]));
b.on("targetcreated", t => console.log("new window:", t.url().split("?")[0]));
await p.goto("https://sroknh.com/login?next=/profile", { waitUntil: "networkidle2", timeout: 30000 }); await p.waitForFunction(() => [...document.querySelectorAll("a,button")].some(e => /telegram/i.test(e.innerText)), { timeout: 20000 }).catch(() => console.log("NO TELEGRAM BUTTON after 20 s"));
await wait(900); await p.screenshot({ path: out + "/tg-1.png" });
console.log("LOGIN PAGE |", await p.evaluate(() => document.body.innerText));
const h = await p.evaluateHandle(() => [...document.querySelectorAll("a,button")].find(e => /telegram/i.test(e.innerText)));
console.log("button:", await h.evaluate(e => e.tagName + " " + e.innerText + " " + (e.href || "")));
await h.asElement().click(); await wait(8000);
let i = 2;
for (const q of await b.pages()) { if (q.url() === "about:blank") continue; await setup(q).catch(() => {}); await wait(1000);
  console.log("TEXT", q.url().split("?")[0], "|", (await q.evaluate(() => document.body.innerText)).slice(0, 900)); console.log("BOXES", JSON.stringify(await q.evaluate(() => [...document.querySelectorAll("a,button,[role=button]")].map(e => { const b = e.getBoundingClientRect(); return [e.innerText.trim(), b.x, b.y, b.width, b.height]; })))); await q.screenshot({ path: `${out}/tg-${i++}.png` }); }
await b.close();
