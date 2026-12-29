// Takes sharp phone-size pictures of the real sroknh.com. It never submits a form.
// node projects/NAME/capture.mjs "/path/to/chrome"
import puppeteer from "puppeteer-core";
import { writeFileSync } from "node:fs";
const out = new URL("./assets/screens/", import.meta.url).pathname.replaceAll("%20", " ");
const browser = await puppeteer.launch({ executablePath: process.argv[2], headless: true });
const page = await browser.newPage(), boxes = {};
await page.setViewport({ width: 412, height: 780, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await page.setExtraHTTPHeaders({ "Accept-Language": "km" });
const go = async path => { await page.goto("https://sroknh.com" + path, { waitUntil: "networkidle2", timeout: 30000 }); await new Promise(r => setTimeout(r, 900)); };
const shot = async name => {
  await page.screenshot({ path: out + name + ".png" });
  boxes[name] = await page.evaluate(() => [...document.querySelectorAll("a,button,input,h1,h2")].map(e => { const b = e.getBoundingClientRect(); return { text: (e.innerText || e.getAttribute("aria-label") || e.type || "").trim(), type: e.type || e.tagName, x: b.x, y: b.y, w: b.width, h: b.height }; }).filter(b => b.w > 0 && b.y < 780 && b.y >= 0));
};
await go("/"); await shot("home");
await go("/profile"); await shot("profile");
await go("/login?next=/profile"); await shot("login");
const fields = await page.$$("form input:not([type=hidden])");
await fields[0].type("dara"); await page.evaluate(() => document.activeElement.blur()); await shot("login-name");
await fields[1].type("example-only"); await page.evaluate(() => document.activeElement.blur()); await shot("login-password");
await page.click('form button[aria-label="Show password"]').catch(() => page.mouse.click(365, 286)); await page.evaluate(() => document.activeElement.blur()); await shot("login-eye");
await go("/signup"); await shot("signup");
writeFileSync(out + "boxes.json", JSON.stringify(boxes, null, 1));
await browser.close();
