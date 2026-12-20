// Render QC stills: node stills.mjs 19.8 25.5 ...  (seconds) -> ../renders/_qc/edit_<t>.jpg
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
import fs from 'fs';
const out = path.resolve('../renders/_qc'); fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const comp = await selectComposition({serveUrl, id: 'Doc', browserExecutable});
for (const t of process.argv.slice(2)) {
  const frame = Math.round(parseFloat(t) * 30);
  const output = path.join(out, `edit_${parseFloat(t).toFixed(2).padStart(6, '0')}.jpg`);
  await renderStill({composition: comp, serveUrl, frame, output, imageFormat: 'jpeg', jpegQuality: 85, browserExecutable, scale: 0.5});
  console.log(output);
}
