// Screenshot every style frame (1920x1080) and lay each direction out as a 2x2 contact sheet.
//   node look/styleframes/render.mjs [A1 B2 ...]
import { createRequire } from "module";
import { readdirSync } from "fs";
import path from "path";
import { fileURLToPath } from "url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const here = path.dirname(fileURLToPath(import.meta.url));
const only = process.argv.slice(2);
const frames = readdirSync(here).filter((f) => /^[A-C]\d\.html$/.test(f)).map((f) => f.slice(0, 2))
  .filter((f) => !only.length || only.includes(f));

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
for (const f of frames) {
  await page.goto("file://" + path.join(here, f + ".html"), { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(here, f + ".jpg"), type: "jpeg", quality: 92 });
  console.log("frame", f);
}
const names = { A: "A · Evidence Room", B: "B · Paper & Ink", C: "C · Cinema Archive" };
for (const d of ["A", "B", "C"]) {
  const cells = [1, 2, 3, 4].map((i) => `<img src="file://${path.join(here, d + i + ".jpg")}">`).join("");
  await page.setContent(`<html><body style="margin:0;background:#111;width:1920px;height:1080px;font:600 26px Inter,sans-serif;color:#ddd">
    <div style="display:grid;grid-template-columns:948px 948px;gap:8px;padding:8px 8px 0">${cells.replace(/<img /g, '<img style="width:948px;height:533px;display:block" ')}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:0"></div></body></html>`);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(here, `sheet-${d}.jpg`), type: "jpeg", quality: 92, clip: { x: 0, y: 0, width: 1920, height: 1082 } });
  console.log("sheet", d, names[d]);
}
await browser.close();
