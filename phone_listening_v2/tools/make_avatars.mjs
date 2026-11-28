// Export the two friends as rigged GLBs from the CC0 VRM Avatar Maker, headless.
// Serves /home/user/ffunch/vrm-avatar-maker, opens the editor with the recipe in its #r= share link,
// clicks "Download as GLB" and saves assets/models/<name>.glb plus a preview screenshot.
import { chromium } from "/opt/node22/lib/node_modules/playwright/index.mjs";
import { spawn } from "node:child_process";
import { deflateRawSync } from "node:zlib";
import path from "node:path";
import fs from "node:fs";

const REPO = "/home/user/ffunch/vrm-avatar-maker";
const OUT = path.join(path.dirname(new URL(import.meta.url).pathname), "..", "assets", "models");
const MAKEUP = { eyeshadow: { amount: 0, color: "#7a5a8c" }, lips: { amount: 0, color: "#a8323e" }, nails: { amount: 0, color: "#b0283a" } };
const recipe = (kw) => ({ version: 1, editor: "AvatarEditor", name: "", skin: { tone: 0.5, color: null }, eyes: "brown", face: {},
  eyebrowHeight: 0.8, moustache: null, beard: null, glasses: null, hat: null, outfit: null, top: null, bottom: null,
  shoes: "shoes02", makeup: MAKEUP, ...kw });

const AVATARS = {
  friend_you: recipe({ name: "friend_you",
    body: { gender: 1, age: 0.47, muscle: 0.55, weight: 0.52, race: { african: 0.18, asian: 0.12, caucasian: 0.70 } },
    skin: { tone: 0.52, color: null }, hair: { style: "short02", color: "#15110f" }, eyebrows: "eyebrow004",
    beard: "paint_stubble", top: "namuhekam_male_polo_shirt", bottom: "toigo_wool_pants", shoes: "shoes01" }),
  friend_her: recipe({ name: "friend_her",
    body: { gender: 0, age: 0.44, muscle: 0.5, weight: 0.48, race: { african: 0.2, asian: 0.12, caucasian: 0.68 } },
    skin: { tone: 0.46, color: null }, hair: { style: "braid01", color: "#120e0c" }, eyebrows: "eyebrow001",
    top: "toigo_basic_tucked_t-shirt", bottom: "toigo_wool_pants", shoes: "toigo_mj_cloth_shoes",
    makeup: { ...MAKEUP, lips: { amount: 0.15, color: "#8a3a3a" } } }),
};
const link = (r) => deflateRawSync(Buffer.from(JSON.stringify(r)), { level: 9 }).toString("base64url");
const only = process.argv.slice(2);

fs.mkdirSync(OUT, { recursive: true });
const srv = spawn("python3", ["-m", "http.server", "5288", "--bind", "127.0.0.1"], { cwd: REPO, stdio: "ignore" });
await new Promise((r) => setTimeout(r, 1500));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
try {
  for (const [name, r] of Object.entries(AVATARS)) {
    if (only.length && !only.includes(name)) continue;
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, acceptDownloads: true });
    page.on("console", (m) => { if (m.type() === "error") console.log("  [console]", m.text()); });
    await page.goto(`http://127.0.0.1:5288/web/editor/#r=${link(r)}`);
    await page.waitForFunction(() => !document.getElementById("download-glb").disabled, null, { timeout: 300000 });
    await page.waitForTimeout(5000);
    await page.screenshot({ path: path.join(OUT, `${name}_preview.png`) });
    const [dl] = await Promise.all([page.waitForEvent("download", { timeout: 600000 }), page.click("#download-glb")]);
    const file = path.join(OUT, `${name}.glb`);
    await dl.saveAs(file);
    console.log(name, Math.round(fs.statSync(file).size / 1024), "KB");
    await page.close();
  }
} finally { await browser.close(); srv.kill(); }
