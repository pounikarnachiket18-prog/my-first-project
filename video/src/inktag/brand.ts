import { continueRender, delayRender, staticFile } from "remotion";

export const B = {
  orange: "#F97316",
  red: "#EF4444",
  yellow: "#FACC15",
  ink: "#1d2a6e", // dye colour (deep indigo, like real ink tags)
  skin: "#c48a68",
  night: "#07080c",
};

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const TOTAL = 870; // 29 s, matches the reference length (28.9 s)

// Local font files (no network at render time).
export const DISPLAY = "JKI Montserrat";
export const BODY = "JKI Inter";
let fontsLoaded = false;
export const loadFonts = () => {
  if (fontsLoaded || typeof document === "undefined") return;
  fontsLoaded = true;
  const h = delayRender("fonts");
  const faces = [
    new FontFace(DISPLAY, `url(${staticFile("inktag/fonts/montserrat.woff2")})`, { weight: "100 900" }),
    new FontFace(BODY, `url(${staticFile("inktag/fonts/inter.woff2")})`, { weight: "100 900" }),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      continueRender(h);
    })
    .catch(() => continueRender(h));
};
