import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadDeva } from "@remotion/google-fonts/NotoSansDevanagari";
import { loadFont as loadMont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: deva } = loadDeva("normal", { weights: ["600", "800"], subsets: ["devanagari", "latin"] });
const { fontFamily: mont } = loadMont("normal", { weights: ["600", "800"], subsets: ["latin"] });

export const JKI = { orange: "#F97316", red: "#EF4444", yellow: "#FACC15", graphite: "#171923" };

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);

/** JUST KNOW IT brand bug, top-left, on every frame */
export const BrandBug: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 12], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", top: 44, left: 52, display: "flex", alignItems: "center", gap: 14, opacity: o }}>
      <div style={{ display: "flex", gap: 5, alignItems: "flex-end", height: 34 }}>
        {[JKI.orange, JKI.red, JKI.yellow].map((c, i) => (
          <div key={c} style={{ width: 8, height: 34 - i * 7, background: c, borderRadius: 2 }} />
        ))}
      </div>
      <div
        style={{
          fontFamily: mont, fontWeight: 800, fontSize: 27, letterSpacing: 2.5, color: "#fff",
          textShadow: "0 2px 12px rgba(0,0,0,.45)",
        }}
      >
        JUST KNOW IT
      </div>
    </div>
  );
};

/** Chapter tag that slides in at the top-right */
const Chapter: React.FC<{ n: string; title: string }> = ({ n, title }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [6, 26], [60, 0], { ...clamp, easing: ease });
  const o = interpolate(f, [6, 22, 120, 140], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: "absolute", top: 46, right: 56, opacity: o, transform: `translateX(${x}px)`, display: "flex", alignItems: "center", gap: 14 }}>
      <div style={{ fontFamily: mont, fontWeight: 800, fontSize: 20, color: JKI.graphite, background: JKI.yellow, padding: "6px 12px", borderRadius: 6 }}>{n}</div>
      <div style={{ fontFamily: mont, fontWeight: 800, fontSize: 24, letterSpacing: 4, color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,.5)" }}>{title}</div>
    </div>
  );
};

/** Documentary call-out: dot on the object, leader line, label */
const Callout: React.FC<{ at: number; x: number; y: number; label: string; sub: string }> = ({ at, x, y, label, sub }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 18, stiffness: 120 } });
  const line = interpolate(f - at, [4, 16], [0, 1], { ...clamp, easing: ease });
  const txt = interpolate(f - at, [10, 22], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: x, top: y }}>
      <div style={{ position: "absolute", left: -11, top: -11, width: 22, height: 22, borderRadius: 11, border: `3px solid ${JKI.yellow}`, transform: `scale(${p})`, boxShadow: `0 0 18px ${JKI.yellow}` }} />
      <div style={{ position: "absolute", left: 10, top: -2, width: 150 * line, height: 3, background: JKI.yellow, transformOrigin: "left", transform: "rotate(-18deg)" }} />
      <div style={{ position: "absolute", left: 160, top: -92, opacity: txt, transform: `translateY(${(1 - txt) * 10}px)` }}>
        <div style={{ fontFamily: mont, fontWeight: 800, fontSize: 40, color: "#fff", background: JKI.orange, padding: "4px 16px", borderRadius: 8, boxShadow: "0 8px 24px rgba(0,0,0,.3)" }}>{label}</div>
        <div style={{ fontFamily: mont, fontWeight: 600, fontSize: 21, color: "#fff", marginTop: 8, textShadow: "0 2px 10px rgba(0,0,0,.6)" }}>{sub}</div>
      </div>
    </div>
  );
};

/** Hindi subtitle with smaller English line beneath (channel style) */
export const Subtitle: React.FC<{ from: number; to: number; hi: string; en: string }> = ({ from, to, hi, en }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [from, from + 8, to - 8, to], [0, 1, 1, 0], clamp);
  const y = interpolate(f, [from, from + 10], [14, 0], { ...clamp, easing: ease });
  return (
    <div style={{ position: "absolute", bottom: 78, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", opacity: o, transform: `translateY(${y}px)` }}>
      <div style={{ fontFamily: deva, fontWeight: 800, fontSize: 50, color: "#fff", background: "rgba(23,25,35,.72)", padding: "10px 30px 14px", borderRadius: 14, borderBottom: `4px solid ${JKI.orange}`, maxWidth: 1500, textAlign: "center", lineHeight: 1.35 }}>
        {hi}
      </div>
      <div style={{ fontFamily: mont, fontWeight: 600, fontSize: 24, color: JKI.yellow, marginTop: 10, textShadow: "0 2px 10px rgba(0,0,0,.7)" }}>{en}</div>
    </div>
  );
};

/** Film finish: soft vignette, gentle bloom tint, animated grain */
export const FilmFinish: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(23,25,35,.38) 100%)" }} />
      <AbsoluteFill style={{ opacity: 0.06, mixBlendMode: "overlay", backgroundImage: "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='256' height='256'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='" + (f % 12) + "'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>\")" }} />
    </>
  );
};

export const Scene1Preview: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(150, Math.max(1, f + 1));
  const fadeIn = interpolate(f, [0, 10], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img src={staticFile(`atm/scene1/f${String(n).padStart(4, "0")}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <FilmFinish />
      <Callout at={108} x={1290} y={238} label="AC • 22°C" sub="ATM के ऊपर… पर क्यों?" />
      <Chapter n="01" title="THE QUESTION" />
      <BrandBug />
      <Subtitle
        from={10}
        to={148}
        hi="कभी आपने सोचा है, ATM के छोटे से कमरे में AC क्यों लगा होता है?"
        en="Ever wondered why a tiny ATM room has an AC?"
      />
      <AbsoluteFill style={{ background: "#000", opacity: fadeIn }} />
      <Audio src={staticFile("atm/scene1_audio.wav")} />
    </AbsoluteFill>
  );
};
