/**
 * Streaming-docuseries presentation layer for JUST KNOW IT:
 * brand-red accents, logo bug on every frame, cold-open card, chapter cards,
 * filmic frame gradients and a logo end card. Uses the channel's own logo
 * (public/jki/logo/*, extracted by scripts/extract_logo.py).
 */
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { FPS, clamp, easeOut, smoothstep, cine, storyAt } from "../core/anim";
import { FONT, SAFE } from "./Typography";

/** Brand red sampled from the logo artwork (#C0010F) + a brighter screen-red for glows. */
export const BRAND_RED = "#c0010f";
export const BRAND_RED_HOT = "#ff2d3a";

/** Story-time clock (overlays are cued in story time). */
const useT = () => storyAt(useCurrentFrame() / FPS);

/** The channel logo, top-left, on every frame. */
export const LogoBug: React.FC = () => {
  const t = useT();
  const intro = easeOut(clamp((t - 0.05) / 0.5));
  return (
    <Img
      src={staticFile("jki/logo/justknowit-white.png")}
      style={{
        position: "absolute",
        left: SAFE.left - 8,
        top: 88,
        height: 122,
        opacity: 0.92 * intro,
        filter: "drop-shadow(0 2px 10px rgba(0,0,0,0.65))",
      }}
    />
  );
};

/** Cold open: "A JUST KNOW IT DOCUMENTARY". */
export const PresentsCard: React.FC<{ at?: number; until?: number }> = ({ at = 0.35, until = 1.75 }) => {
  const t = useT();
  if (t < at - 0.05 || t > until + 0.5) return null;
  const a = smoothstep(at, at + 0.45, t) * (1 - smoothstep(until, until + 0.45, t));
  const bar = cine(clamp((t - at) / 0.6));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1160, textAlign: "center", opacity: a }}>
      <div style={{ width: 120 * bar, height: 4, background: BRAND_RED_HOT, margin: "0 auto 22px", boxShadow: `0 0 18px ${BRAND_RED_HOT}` }} />
      <div style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 30, letterSpacing: 12, color: "rgba(255,255,255,0.9)", textShadow: "0 2px 16px rgba(0,0,0,0.8)" }}>
        A JUST KNOW IT DOCUMENTARY
      </div>
    </div>
  );
};

/** Chapter title: red index bar + number + title, top-left under the logo. */
export const ChapterCard: React.FC<{ n: string; title: string; at: number; until: number }> = ({ n, title, at, until }) => {
  const t = useT();
  if (t < at - 0.05 || t > until + 0.5) return null;
  const a = 1 - smoothstep(until, until + 0.4, t);
  const bar = cine(clamp((t - at) / 0.4));
  const txt = easeOut(clamp((t - at - 0.12) / 0.5));
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: 258, display: "flex", alignItems: "center", gap: 18, opacity: a }}>
      <div style={{ width: 6, height: 64 * bar, background: BRAND_RED_HOT, boxShadow: `0 0 16px ${BRAND_RED_HOT}aa`, borderRadius: 2 }} />
      <div style={{ opacity: txt, transform: `translateX(${(1 - txt) * -18}px)`, textShadow: "0 2px 14px rgba(0,0,0,0.85)" }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 24, fontWeight: 700, letterSpacing: 6, color: BRAND_RED_HOT }}>CHAPTER {n}</div>
        <div style={{ fontFamily: FONT.sans, fontSize: 40, fontWeight: 800, letterSpacing: 1, color: "#ffffff", marginTop: 2 }}>{title}</div>
      </div>
    </div>
  );
};

/** Filmic frame: gentle top/bottom darkening (also keeps UI-safe text legible). */
export const FilmFrame: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      background:
        "linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 16%, rgba(0,0,0,0) 76%, rgba(0,0,0,0.5) 100%)",
    }}
  />
);

/** End card: red light streak → channel logo resolves out of a red glow. */
export const LogoEndCard: React.FC<{ at: number }> = ({ at }) => {
  const t = useT();
  if (t < at) return null;
  const u = t - at;
  const streak = cine(clamp(u / 0.45));
  const streakFade = 1 - smoothstep(0.45, 0.9, u);
  const glow = smoothstep(0.2, 1.1, u);
  const logo = easeOut(clamp((u - 0.28) / 0.7));
  const tag = smoothstep(0.95, 1.4, u);
  const sweep = clamp((u - 0.75) / 0.7);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* deep brand-red glow */}
      <AbsoluteFill
        style={{
          opacity: glow,
          background: `radial-gradient(ellipse 70% 38% at 50% 47%, ${BRAND_RED}cc 0%, ${BRAND_RED}44 38%, rgba(0,0,0,0) 72%)`,
        }}
      />
      {/* light streak */}
      <div
        style={{
          position: "absolute",
          top: 905,
          left: 540 - 560 * streak,
          width: 1120 * streak,
          height: 6,
          opacity: streakFade,
          background: `linear-gradient(90deg, rgba(255,45,58,0) 0%, ${BRAND_RED_HOT} 25%, #ffffff 50%, ${BRAND_RED_HOT} 75%, rgba(255,45,58,0) 100%)`,
          boxShadow: `0 0 40px 10px ${BRAND_RED_HOT}88`,
          filter: "blur(1px)",
        }}
      />
      {/* logo */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 700,
          display: "flex",
          justifyContent: "center",
          opacity: logo,
          transform: `scale(${1.08 - 0.08 * logo})`,
          filter: `blur(${(1 - logo) * 14}px) drop-shadow(0 0 30px ${BRAND_RED_HOT}66)`,
        }}
      >
        <div style={{ position: "relative", width: 660 }}>
          <Img src={staticFile("jki/logo/justknowit-white.png")} style={{ width: 660, display: "block" }} />
          {/* specular sweep across the mark */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              WebkitMaskImage: `url(${staticFile("jki/logo/justknowit-white.png")})`,
              WebkitMaskSize: "100% 100%",
              maskImage: `url(${staticFile("jki/logo/justknowit-white.png")})`,
              maskSize: "100% 100%",
              background: `linear-gradient(105deg, rgba(255,255,255,0) ${sweep * 140 - 30}%, rgba(255,210,210,0.95) ${sweep * 140 - 15}%, rgba(255,255,255,0) ${sweep * 140}%)`,
              mixBlendMode: "screen",
            }}
          />
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1035,
          textAlign: "center",
          fontFamily: FONT.sans,
          fontWeight: 500,
          fontSize: 44,
          letterSpacing: 2,
          color: "rgba(255,255,255,0.92)",
          opacity: tag,
          transform: `translateY(${(1 - tag) * 14}px)`,
        }}
      >
        Curiosity starts here.
      </div>
    </AbsoluteFill>
  );
};
