import React from "react";
import { AbsoluteFill, continueRender, delayRender, Img, staticFile, useCurrentFrame } from "remotion";

export const BRAND = {
  orange: "#F97316",
  red: "#EF4444",
  yellow: "#FACC15",
  graphite: "#171923",
  white: "#F5F5F0",
};

const FONTS: [string, string, string][] = [
  ["JKI Inter", "atm/fonts/Inter-Medium.otf", "500"],
  ["JKI Inter", "atm/fonts/Inter-SemiBold.otf", "600"],
  ["JKI Inter", "atm/fonts/Inter-Bold.otf", "700"],
  ["JKI Inter", "atm/fonts/Inter-Black.otf", "900"],
  ["JKI Deva", "atm/fonts/FreeSans.ttf", "400"],
];

let fontsLoaded: Promise<void> | null = null;
export const useBrandFonts = () => {
  const [handle] = React.useState(() => delayRender("brand fonts"));
  React.useEffect(() => {
    if (!fontsLoaded) {
      fontsLoaded = Promise.all(
        FONTS.map(([family, file, weight]) => {
          const f = new FontFace(family, `url(${staticFile(file)})`, { weight });
          return f.load().then((ff) => {
            document.fonts.add(ff);
          });
        }),
      ).then(() => undefined);
    }
    fontsLoaded.then(() => continueRender(handle));
  }, [handle]);
};

export const SANS = "'JKI Inter', 'JKI Deva', sans-serif";
export const DEVA = "'JKI Deva', 'JKI Inter', sans-serif";

/** Channel logo bug: the supplied Just KnowIt logo (white brain + wordmark on the channel
 *  red), top-left on every frame — fully visible from frame 0, never faded out. */
export const LogoBug: React.FC = () => (
  <div
    style={{
      position: "absolute",
      left: 48,
      top: 40,
      height: 64,
      padding: "0 20px 0 14px",
      display: "flex",
      alignItems: "center",
      background: "#C0010F",
      borderRadius: 6,
      boxShadow: "0 6px 22px rgba(0,0,0,.45)",
    }}
  >
    <Img src={staticFile("atm/brand/jki_logo.png")} style={{ height: 44 }} />
  </div>
);

/** Filmic finishing: vignette, very light grain, subtle warm/cool split tone. */
export const FilmFinish: React.FC = () => {
  const f = useCurrentFrame();
  const seed = f % 8;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 75% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(5,6,10,.55) 100%)",
        }}
      />
      <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "linear-gradient(180deg, rgba(40,70,120,.18), rgba(249,115,22,.06))" }} />
      <svg width="100%" height="100%" style={{ position: "absolute", opacity: 0.06, mixBlendMode: "overlay" }}>
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} stitchTiles="stitch" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};
