/** "Just KnowIt" branding: corner logo on every frame + the follow/subscribe outro. */
import React from "react";
import { AbsoluteFill, Img, spring, staticFile, useCurrentFrame } from "remotion";
import { DISPLAY, SANS } from "../sms/theme";
import { Kinetic } from "./cards";
import { clamp01, easeOut, prog } from "./three";

export const BRAND_RED = "#C10111";
export const OUTRO_START = 2196;
export const OUTRO_LEN = 176; // 2196 → 2372 (79.07 s): holds until the meme line ends
export const FILM_LEN = OUTRO_START + OUTRO_LEN;

/** Small logo in the top-left corner on every frame (hands over to the big logo in the outro). */
export const BrandBug: React.FC = () => {
  const g = useCurrentFrame();
  const o = 1 - prog(g, OUTRO_START + 10, OUTRO_START + 18);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 44, top: 62, display: "flex", alignItems: "center", gap: 14, opacity: 0.92 * o, filter: "drop-shadow(0 3px 10px rgba(0,0,0,.55))" }}>
      <div style={{ width: 58, height: 58, borderRadius: 14, background: `linear-gradient(160deg, #E0142A, ${BRAND_RED} 55%, #8A000B)`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "inset 0 1px 0 rgba(255,255,255,.3)" }}>
        <Img src={staticFile("brand/logo_brain.png")} style={{ height: 42 }} />
      </div>
      <Img src={staticFile("brand/logo_word.png")} style={{ height: 27 }} />
    </div>
  );
};

/* ---------------- outro ---------------- */
const RIBBONS = [
  { x: 0, w: 140, d: 0, c: "#8E000C" },
  { x: 120, w: 170, d: 3, c: BRAND_RED },
  { x: 270, w: 120, d: 1, c: "#E3132B" },
  { x: 380, w: 200, d: 5, c: BRAND_RED },
  { x: 560, w: 140, d: 2, c: "#8E000C" },
  { x: 680, w: 180, d: 6, c: "#E3132B" },
  { x: 840, w: 120, d: 4, c: BRAND_RED },
  { x: 940, w: 140, d: 1, c: "#8E000C" },
];

const Bell: React.FC<{ ring: number }> = ({ ring }) => (
  <svg width={38} height={38} viewBox="0 0 24 24" style={{ transform: `rotate(${18 * Math.sin(ring * 6 * Math.PI) * (1 - ring)}deg)`, transformOrigin: "50% 10%" }}>
    <path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z" fill="white" />
    <circle cx="12" cy="20.5" r="1.8" fill="white" />
  </svg>
);

const Tap: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => {
  if (t < -10 || t > 18) return null;
  const inP = prog(t, -10, 0, easeOut);
  const ring = prog(t, 0, 14);
  return (
    <>
      <div style={{ position: "absolute", left: x - 40, top: y - 40, width: 80, height: 80, borderRadius: 40, border: "4px solid white", transform: `scale(${0.4 + 1.4 * ring})`, opacity: t >= 0 ? 1 - ring : 0 }} />
      <div style={{ position: "absolute", left: x - 26, top: y - 26 + (1 - inP) * 120, width: 52, height: 52, borderRadius: 26, background: "rgba(255,255,255,.85)", boxShadow: "0 6px 20px rgba(0,0,0,.4)", transform: `scale(${t >= 0 && t < 4 ? 0.82 : 1})`, opacity: inP * (1 - prog(t, 10, 18)) }} />
    </>
  );
};

export const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const cover = (r: (typeof RIBBONS)[number]) => {
    const up = prog(f, r.d, r.d + 14, easeOut);
    const out = prog(f, 22 + r.d, 36 + r.d);
    return { top: 1920 * (1 - up) - 1920 * out * 1.05, h: 1920 };
  };
  const bg = prog(f, 14, 18);
  const icon = prog(f, 22, 46, easeOut);
  const word = prog(f, 36, 56, easeOut);
  const sweep = prog(f, 44, 70);
  const follow = spring({ frame: f - 72, fps: 30, config: { damping: 12, stiffness: 170 } });
  const sub = spring({ frame: f - 78, fps: 30, config: { damping: 12, stiffness: 170 } });
  const tapF = 96;
  const tapS = 112;
  const followed = f >= tapF;
  const subbed = f >= tapS;
  const push = 1 + 0.035 * prog(f, 20, 144, (x) => x);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: bg, background: "radial-gradient(ellipse 70% 45% at 50% 38%, #3A0006 0%, #12030A 55%, #050205 100%)" }}>
        <AbsoluteFill style={{ transform: `translateY(70px) scale(${push})` }}>
          {/* glow behind the mark */}
          <div style={{ position: "absolute", left: 540 - 420, top: 600 - 420, width: 840, height: 840, borderRadius: "50%", background: `radial-gradient(circle, ${BRAND_RED}88 0%, transparent 62%)`, opacity: icon }} />
          <div style={{ position: "absolute", left: 0, width: 1080, top: 470, display: "flex", justifyContent: "center" }}>
            <Img
              src={staticFile("brand/logo_brain.png")}
              style={{ height: 280, transform: `scale(${1.5 - 0.5 * icon})`, filter: `blur(${(1 - icon) * 18}px) drop-shadow(0 0 ${30 * icon}px rgba(255,80,90,.6))`, opacity: icon }}
            />
          </div>
          <div style={{ position: "absolute", left: 0, width: 1080, top: 800, display: "flex", justifyContent: "center" }}>
            <div style={{ position: "relative", clipPath: `inset(0 ${100 - word * 100}% 0 0)` }}>
              <Img src={staticFile("brand/logo_word.png")} style={{ height: 98 }} />
              <div style={{ position: "absolute", top: -20, bottom: -20, left: `${-30 + 140 * sweep}%`, width: "18%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent)", transform: "skewX(-18deg)", mixBlendMode: "overlay" }} />
            </div>
          </div>
          <div style={{ position: "absolute", left: 540 - 260 * word, width: 520 * word, top: 925, height: 3, background: `linear-gradient(90deg, transparent, ${BRAND_RED}, transparent)`, boxShadow: `0 0 16px ${BRAND_RED}` }} />
          <div style={{ position: "absolute", top: 990, width: "100%" }}>
            <Kinetic text="Aisi aur jaankari ke liye" t={f - 58} size={50} weight={600} font={SANS} stagger={0.7} />
          </div>
          {/* buttons */}
          <div style={{ position: "absolute", top: 1110, width: "100%", display: "flex", justifyContent: "center", gap: 34 }}>
            <div
              style={{
                width: 400,
                height: 112,
                borderRadius: 56,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 14,
                fontFamily: DISPLAY,
                fontWeight: 800,
                fontSize: 44,
                color: followed ? "#160307" : "white",
                background: followed ? "white" : "rgba(255,255,255,.06)",
                border: "3px solid white",
                transform: `scale(${follow * (f >= tapF && f < tapF + 4 ? 0.93 : 1)})`,
                opacity: clamp01(follow * 1.5),
              }}
            >
              {followed ? "✓ Following" : "+ Follow"}
            </div>
            <div
              style={{
                width: 440,
                height: 112,
                borderRadius: 56,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 14,
                fontFamily: DISPLAY,
                fontWeight: 800,
                fontSize: 44,
                color: "white",
                background: subbed ? "#3A3A40" : `linear-gradient(160deg, #E8172E, ${BRAND_RED})`,
                boxShadow: subbed ? "none" : `0 0 40px ${BRAND_RED}AA`,
                transform: `scale(${sub * (f >= tapS && f < tapS + 4 ? 0.93 : 1)})`,
                opacity: clamp01(sub * 1.5),
              }}
            >
              <Bell ring={prog(f, tapS, tapS + 30)} />
              {subbed ? "Subscribed" : "Subscribe"}
            </div>
          </div>
          <Tap x={540 - 17 - 200} y={1166} t={f - tapF} />
          <Tap x={540 + 17 + 220} y={1166} t={f - tapS} />
          <div style={{ position: "absolute", top: 1270, width: "100%", textAlign: "center", fontFamily: SANS, fontWeight: 600, fontSize: 34, letterSpacing: "0.3em", color: "rgba(255,255,255,.55)", opacity: prog(f, 118, 132) }}>
            JUST KNOWIT
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
      {RIBBONS.map((r, i) => {
        const c = cover(r);
        return <div key={i} style={{ position: "absolute", left: r.x, top: c.top, width: r.w, height: c.h, background: `linear-gradient(90deg, ${r.c}, ${r.c}DD 60%, rgba(0,0,0,.35))`, boxShadow: "0 0 40px rgba(0,0,0,.6)" }} />;
      })}
    </AbsoluteFill>
  );
};
