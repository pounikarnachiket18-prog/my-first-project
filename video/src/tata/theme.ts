import { staticFile, continueRender, delayRender } from "remotion";
import poppins from "./poppins.json";

export const W = 1080;
export const H = 1920;
export const FPS = 30;

let fontsLoaded = false;
export const loadFonts = () => {
  if (fontsLoaded || typeof document === "undefined") return;
  fontsLoaded = true;
  const h = delayRender("poppins");
  Promise.all(
    (poppins as { file: string; weight: string; range: string }[]).map((f) => {
      const ff = new FontFace("Poppins", `url(${staticFile(f.file)})`, { weight: f.weight, unicodeRange: f.range });
      return ff.load().then((x) => document.fonts.add(x));
    }),
  )
    .then(() => continueRender(h))
    .catch((e) => {
      console.error("font load failed", e);
      continueRender(h);
    });
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
