// Lists the Blender frames that exist on disk so the SpeedBreaker composition can hold the
// nearest rendered frame while the render is still running. Run before studio/render.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const renders = path.join(here, "..", "public", "sb", "renders");
const audio = path.join(here, "..", "public", "sb", "audio");
const frames = {};
for (const shot of fs.existsSync(renders) ? fs.readdirSync(renders) : []) {
  const dir = path.join(renders, shot);
  if (!fs.statSync(dir).isDirectory()) continue;
  frames[shot] = fs
    .readdirSync(dir)
    .filter((f) => /^\d{4}\.png$/.test(f) && fs.statSync(path.join(dir, f)).size > 0)
    .map((f) => parseInt(f, 10))
    .sort((a, b) => a - b);
}
const pdir = path.join(here, "..", "public", "sb", "preview");
const preview = fs.existsSync(pdir)
  ? fs.readdirSync(pdir).filter((f) => /^\d{4}\.png$/.test(f) && fs.statSync(path.join(pdir, f)).size > 0).map((f) => parseInt(f, 10)).sort((a, b) => a - b)
  : [];
const vo = fs.existsSync(path.join(audio, "vo.mp3")) ? "vo.mp3" : fs.existsSync(path.join(audio, "vo.wav")) ? "vo.wav" : null;
fs.writeFileSync(path.join(here, "..", "src", "speedbreaker", "manifest.json"), JSON.stringify({ frames, preview, vo }));
const n = Object.values(frames).reduce((a, b) => a + b.length, 0);
console.log(`manifest: ${n} frames, vo=${vo}`);
