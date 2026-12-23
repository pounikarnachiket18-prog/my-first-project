// Links the Blender renders, sound effects and the voice files into public/ and writes src/data/manifest.json:
// for every shot, the best picture that exists (final 1080x1920 render, else the test frame), the frame list of
// the animated train shots, and the length of every voice file found in ../audio (N01.mp3, D01_vatsalabai.mp3 …).
// Run again whenever new renders or voice files arrive:  node scripts/sync-assets.mjs
import fs from "node:fs";
import path from "node:path";
import {execFileSync} from "node:child_process";

const here = path.dirname(new URL(import.meta.url).pathname);
const root = path.resolve(here, "..");
const proj = path.resolve(root, "..");
const pub = path.join(root, "public");
fs.mkdirSync(pub, {recursive: true});

const link = (name, target) => {
  const p = path.join(pub, name);
  try { fs.unlinkSync(p); } catch {}
  fs.symlinkSync(path.relative(pub, target), p);
};
link("r", path.join(proj, "renders"));
link("sfx", path.join(proj, "assets", "audio", "sfx"));
link("vo", path.join(proj, "audio"));
link("fonts", path.join(proj, "assets", "fonts"));

// shot id -> [final still name, test-frame fallback]
const STILLS = {
  "1.2": ["1.2", "wip/ls12"], "1.4": ["1.4", "wip/s1_4"], "1.6": ["1.6", "wip/ph16"], "1.7": ["1.7", "wip/ph17"],
  "2.1": ["2.1", "wip/st_2_1"], "2.2": ["2.2", "wip/cb22"], "2.3_red": ["2.3_red", "wip/st23_red"],
  "2.3_green": ["2.3_green", "wip/st23_green"], "2.5": ["2.5", "wip/st25"], "2.6": ["2.6", "wip/st26"],
  "3.1": ["3.1", "wip/st31"], "3.2": ["3.2", "wip/cb32"], "3.3": ["3.3", "wip/cb33"], "3.4": ["3.4", "wip/in34"],
  "3.5a": ["3.5a", "wip/st35"], "3.5b": ["3.5b", "wip/ls35"], "4.2": ["4.2", "wip/tr42"], "4.3": ["4.3", "wip/in43"],
  "4.4": ["4.4", "wip/s4_4"], "4.6": ["4.6", "wip/ph46"], "4.7": ["4.7", "wip/ph47b"], "5.1": ["5.1", "wip/sh51"],
  "5.2": ["5.2", "wip/st52"], "5.3": ["5.3", "wip/cab53"], "5.4": ["5.4", "wip/cab54"], "5.5": ["5.5", "wip/fb55"],
  "5.6": ["5.6", "wip/cab56"], "6.1": ["6.1", "wip/ck61"], "6.2": ["6.2", "wip/cab62"], "6.3": ["6.3", "wip/ph63"],
  "6.4": ["6.4", "wip/room64"], "6.5": ["6.5", "wip/cy65"], "7.1": ["7.1", "wip/cy71"], "7.2": ["7.2", "wip/cy72"],
  "7.3": ["7.3", "wip/cy73"], "8.1": ["8.1", "wip/cy81"], "8.2": ["8.2", "wip/cy82"], "8.3": ["8.3", "wip/cy83"],
  "8.4": ["8.4", "wip/cy84"], "8.5": ["8.5", "wip/cy85"], "8.6": ["8.6", "wip/cy86"], "8.7": ["8.7", "wip/cy87"],
  "9.2": ["9.2", "wip/gold_valley"], "9.3": ["9.3", "wip/cy93"], "9.4": ["9.4", "wip/cy94"], "9.5": ["9.5", "wip/ck95"],
  "9.7": ["9.7", "wip/ls97"],
  "clock": ["clock_full", "wip/st_1_1"],
};
const R = path.join(proj, "renders");
const stills = {}, final = {}, missing = [];
for (const [id, [fin, wip]] of Object.entries(STILLS)) {
  if (fs.existsSync(path.join(R, "stills/final", fin + ".png"))) { stills[id] = `r/stills/final/${fin}.png`; final[id] = true; }
  else if (fs.existsSync(path.join(R, wip + ".png"))) stills[id] = `r/${wip}.png`;
  else missing.push(id);
}
const pivotFile = path.join(R, "stills/final/clock_pivot.json");
const clockPivot = fs.existsSync(pivotFile) ? (({x, y}) => [x, y])(JSON.parse(fs.readFileSync(pivotFile, "utf8"))) : undefined;
const clockLayers = ["dial", "hour", "minute", "second"].every((l) => fs.existsSync(path.join(R, `stills/final/clock_${l}.png`)));

const seq = {};
for (const s of ["1.3", "1.5", "1.8", "4.5", "9.6"]) {
  const d = path.join(R, "shots", s);
  if (fs.existsSync(d)) seq[s] = fs.readdirSync(d).filter((f) => f.endsWith(".png")).sort().map((f) => `r/shots/${s}/${f}`);
}

const vo = {};
const A = path.join(proj, "audio");
for (const f of fs.existsSync(A) ? fs.readdirSync(A) : []) {
  const m = f.match(/^([ND]\d\d)[^.]*\.(mp3|wav|m4a)$/i);
  if (!m) continue;
  let dur = 0;
  try {
    dur = parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(A, f)]).toString());
  } catch {}
  vo[m[1].toUpperCase()] = {file: `vo/${f}`, duration: dur};
}

const manifest = {stills, final, clockLayers, clockPivot, seq, vo};
fs.mkdirSync(path.join(root, "src/data"), {recursive: true});
fs.writeFileSync(path.join(root, "src/data/manifest.json"), JSON.stringify(manifest, null, 1));
console.log(`stills ${Object.keys(stills).length} (final ${Object.keys(final).length}), missing: ${missing.join(",") || "none"}; ` +
  `train shots ${Object.entries(seq).map(([k, v]) => k + ":" + v.length).join(" ")}; voice files ${Object.keys(vo).length}; clock layers ${clockLayers}`);
