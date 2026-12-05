// Usage: node tools/debit_stills.mjs 60,200,300 [scale]  → out/st/fNNNN.jpg + contact sheet
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const frames = process.argv[2].split(",").map(Number);
const scale = Number(process.argv[3] ?? 0.4);
const serveUrl = await bundle({ entryPoint: path.resolve("src/debit/index.ts") });
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const chromiumOptions = { gl: "swangle" };
const composition = await selectComposition({ serveUrl, id: "DebitCardSilent", browserExecutable, chromiumOptions });
for (const frame of frames) {
  await renderStill({ composition, serveUrl, frame, output: `out/st/f${String(frame).padStart(4, "0")}.jpeg`, imageFormat: "jpeg", scale, browserExecutable, chromiumOptions });
  console.log("frame", frame);
}
