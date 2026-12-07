import { staticFile, continueRender, delayRender } from "remotion";
import poppins from "./poppins.json";

export const W = 1080;
export const H = 1920;
export const FPS = 30;

export const C = {
  ink: "#0B0F14",
  panel: "rgba(10, 14, 20, 0.78)",
  line: "rgba(255,255,255,0.85)",
  text: "#F2F4F7",
  dim: "#9AA4B2",
  accent: "#3FA9F5",      // technical cyan-blue
  clear: "#2BD47D",
  occupied: "#FF4B3E",
  amber: "#FFB020",
  brand: "#C0010F",
};

// Hind supports Devanagari and Latin.
const fontFaces = [
  { file: "fonts/Hind-SemiBold.ttf", weight: "600" },
  { file: "fonts/Hind-Bold.ttf", weight: "700" },
];
let fontsLoaded = false;
export const loadFonts = () => {
  if (fontsLoaded || typeof document === "undefined") return;
  fontsLoaded = true;
  const h = delayRender("fonts");
  Promise.all([
    ...fontFaces.map((f) => {
      const ff = new FontFace("Hind", `url(${staticFile(f.file)})`, { weight: f.weight });
      return ff.load().then((x) => document.fonts.add(x));
    }),
    ...poppins.map((f) => {
      const ff = new FontFace("Poppins", `url(${staticFile(f.file)})`, { weight: f.weight, unicodeRange: f.range });
      return ff.load().then((x) => document.fonts.add(x));
    }),
  ]).then(() => continueRender(h));
};

export const FONT = "Poppins, Hind, 'Noto Sans', sans-serif";

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const easeOut = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const easeInOut = (t: number) => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};
