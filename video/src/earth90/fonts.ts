import { staticFile } from "remotion";

// Same OFL fonts as the 50 s reel (public/earth/fonts), declared with plain CSS @font-face so a slow font load can
// never stall a render tab (no delayRender).
const FACES: [string, string, string][] = [
  ["Anton", "anton-latin-400-normal.woff2", "400"],
  ["Montserrat", "montserrat-latin-600-normal.woff2", "600"],
  ["Montserrat", "montserrat-latin-800-normal.woff2", "800"],
  ["Montserrat", "montserrat-latin-900-normal.woff2", "900"],
  ["JetBrains Mono", "jetbrains-mono-latin-500-normal.woff2", "500"],
  ["JetBrains Mono", "jetbrains-mono-latin-700-normal.woff2", "700"],
];

let started = false;
export const loadEarth90Fonts = () => {
  if (started || typeof document === "undefined") return;
  started = true;
  const el = document.createElement("style");
  el.textContent = FACES.map(([f, file, w]) =>
    `@font-face{font-family:'${f}';src:url('${staticFile(`earth/fonts/${file}`)}') format('woff2');font-weight:${w};font-style:normal;font-display:block;}`).join("\n");
  document.head.appendChild(el);
  for (const [f, , w] of FACES) document.fonts.load(`${w} 20px '${f}'`).catch(() => undefined);
};
