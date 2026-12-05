import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BRAND, SANS, DEVA } from "./brand";

/** Netflix-style documentary layer for the Just KnowIt channel (original designs, channel red). */
export const RED = "#C0010F"; // logo red
export const RED_ON_DARK = "#E3121F"; // same hue, lifted for thin lines/text on dark
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Documentary grade applied to a 3D plate: deeper blacks, restrained saturation. */
export const gradeFilter = "contrast(1.12) saturate(0.86) brightness(0.93)";

/** Darker filmic finish: strong soft vignette, teal shadows / warm highlights, grain, faint gate weave. */
export const DocuFinish: React.FC = () => {
  const f = useCurrentFrame();
  const seed = f % 12;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{ background: "radial-gradient(ellipse 80% 75% at 50% 50%, rgba(0,0,0,0) 45%, rgba(2,3,6,.72) 100%)" }}
      />
      <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "linear-gradient(180deg, rgba(20,60,90,.28), rgba(0,0,0,0) 55%, rgba(120,40,20,.12))" }} />
      <svg width="100%" height="100%" style={{ position: "absolute", opacity: 0.085, mixBlendMode: "overlay" }}>
        <filter id={`dg${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#dg${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Documentary cold-open title: eyebrow, red rule, Hindi title, English line. */
export const DocuTitle: React.FC<{ start: number; end: number; eyebrow: string; hi: string; en: string }> = ({
  start, end, eyebrow, hi, en,
}) => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [start, start + 26], [0, 1], { ...clamp, easing: ease });
  const out = interpolate(f, [end - 18, end], [1, 0], clamp);
  const rule = interpolate(f, [start + 4, start + 40], [0, 1], { ...clamp, easing: ease });
  const track = interpolate(f, [start, end], [10, 13], clamp);
  return (
    <>
    {/* soft scrim so the title reads over busy plates */}
    <AbsoluteFill style={{ opacity: inn * out, background: "radial-gradient(ellipse 60% 50% at 18% 82%, rgba(2,3,6,.78) 0%, rgba(2,3,6,.45) 45%, rgba(0,0,0,0) 80%)" }} />
    <div style={{ position: "absolute", left: 120, bottom: 140, opacity: inn * out }}>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 20, letterSpacing: track, color: "rgba(245,245,240,.82)" }}>
        {eyebrow}
      </div>
      <div style={{ height: 3, width: 260 * rule, background: RED_ON_DARK, margin: "18px 0 24px", boxShadow: `0 0 18px ${RED_ON_DARK}` }} />
      <div style={{ fontFamily: DEVA, fontSize: 70, color: BRAND.white, lineHeight: 1.12, transform: `translateY(${(1 - inn) * 14}px)`, textShadow: "0 4px 30px rgba(0,0,0,.7)" }}>
        {hi}
      </div>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 26, letterSpacing: 4, textTransform: "uppercase", color: "rgba(245,245,240,.62)", marginTop: 14 }}>
        {en}
      </div>
    </div>
    </>
  );
};

/** Chapter card for the later scenes: black, centred, wide tracking. */
export const ChapterCard: React.FC<{ n: number; hi: string; en: string }> = ({ n, hi, en }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 14, 46, 60], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "#050507", alignItems: "center", justifyContent: "center", opacity: o }}>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 18, letterSpacing: 12, color: RED_ON_DARK }}>CHAPTER {n}</div>
      <div style={{ fontFamily: DEVA, fontSize: 64, color: BRAND.white, marginTop: 20 }}>{hi}</div>
      <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: 6, color: "rgba(245,245,240,.55)", marginTop: 12 }}>
        {en.toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};

/** Channel ident (96 f): red light streaks sweep in and resolve into the Just KnowIt logo. */
export const ChannelIdent: React.FC<{ episode: string; title: string }> = ({ episode, title }) => {
  const f = useCurrentFrame();
  const sweep = interpolate(f, [0, 22], [-0.2, 1.2], { ...clamp, easing: Easing.bezier(0.6, 0, 0.2, 1) });
  const hit = interpolate(f, [19, 23, 60], [0, 1, 0.35], clamp);
  const logoIn = interpolate(f, [18, 32], [0, 1], { ...clamp, easing: ease });
  const scale = interpolate(f, [18, 96], [1.06, 1.0], clamp);
  const sub = interpolate(f, [40, 56], [0, 1], { ...clamp, easing: ease });
  const out = interpolate(f, [82, 96], [1, 0], clamp);
  const streaks = [-180, -95, -30, 25, 80, 150, 210];
  return (
    <AbsoluteFill style={{ background: "#030304", opacity: out }}>
      {/* light streaks */}
      {streaks.map((y, i) => {
        const w = 1920 * (0.35 + 0.1 * (i % 3));
        const x = -w + (1920 + w * 2) * Math.min(1.2, sweep + (i % 2 ? 0.06 : -0.05));
        return (
          <div
            key={i}
            style={{
              position: "absolute", top: 540 + y, left: x - w, width: w, height: i % 3 === 0 ? 3 : 1.5,
              background: `linear-gradient(90deg, rgba(227,18,31,0), ${RED_ON_DARK} 70%, #fff)`,
              boxShadow: `0 0 24px 4px ${RED_ON_DARK}`, opacity: 1 - logoIn * 0.9,
            }}
          />
        );
      })}
      {/* flare on the hit */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 45% 18% at 50% 50%, rgba(227,18,31,${0.55 * hit}), rgba(0,0,0,0) 70%)` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ transform: `scale(${scale})`, opacity: logoIn, filter: `drop-shadow(0 0 ${30 * hit}px rgba(227,18,31,.9))`, display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ background: RED, padding: "34px 54px", borderRadius: 10 }}>
            <Img src={staticFile("atm/brand/jki_logo_stacked.png")} style={{ height: 230 }} />
          </div>
          <div style={{ opacity: sub, marginTop: 36, textAlign: "center" }}>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 18, letterSpacing: 12, color: "rgba(245,245,240,.6)" }}>{episode}</div>
            <div style={{ fontFamily: DEVA, fontSize: 44, color: BRAND.white, marginTop: 10 }}>{title}</div>
          </div>
        </div>
      </AbsoluteFill>
      <Audio src={staticFile("atm/audio/ident.wav")} />
    </AbsoluteFill>
  );
};
