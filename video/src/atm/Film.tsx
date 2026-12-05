import React from "react";
import { AbsoluteFill, Audio, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { BRAND, DEVA, LogoBug, SANS, useBrandFonts } from "./brand";
import { ChannelIdent, DocuFinish, DocuTitle, RED_ON_DARK } from "./Docu";
import { Plate } from "./Scene01";
import { AC_TRACK } from "./acTrack";

export const FILM_FRAMES = 960;
export const FILM_IDENT = 96;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 'AC' callout that follows the unit on screen (position from Blender). */
const ACCallout: React.FC<{ start: number; end: number }> = ({ start, end }) => {
  const f = useCurrentFrame();
  if (f < start || f > end) return null;
  const [x, y] = AC_TRACK[String(f + 1)] ?? [960, 100];
  const p = (a: number, b: number) => interpolate(f, [start + a, start + b], [0, 1], { ...clamp, easing: ease });
  const out = interpolate(f, [end - 8, end], [1, 0], clamp);
  const dot = p(0, 10), l1 = p(6, 20), l2 = p(16, 30), card = p(24, 40);
  const dx = 150, dy = 120, run = 120;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: out }}>
      <circle cx={x} cy={y} r={9 * dot} fill={BRAND.white} />
      <circle cx={x} cy={y} r={20 * dot} fill="none" stroke={RED_ON_DARK} strokeWidth={2} opacity={dot} />
      <line x1={x} y1={y} x2={x + dx * l1} y2={y + dy * l1} stroke={BRAND.white} strokeWidth={3} />
      <line x1={x + dx} y1={y + dy} x2={x + dx + run * l2} y2={y + dy} stroke={BRAND.white} strokeWidth={3} opacity={l2 > 0 ? 1 : 0} />
      <g opacity={card} transform={`translate(${x + dx + run + 14}, ${y + dy - 40 + (1 - card) * 10})`}>
        <rect width={250} height={80} rx={6} fill="rgba(23,25,35,.86)" stroke="rgba(227,18,31,.9)" strokeWidth={1.5} />
        <rect width={6} height={80} fill={RED_ON_DARK} />
        <text x={26} y={50} fontFamily={SANS} fontWeight={900} fontSize={40} fill={BRAND.white}>AC</text>
        <text x={90} y={36} fontFamily={SANS} fontWeight={600} fontSize={16} fill="rgba(245,245,240,.75)">AIR</text>
        <text x={90} y={58} fontFamily={SANS} fontWeight={600} fontSize={16} fill="rgba(245,245,240,.75)">CONDITIONER</text>
      </g>
    </svg>
  );
};

/** Heat look (reference R7, R9–R13): red/pink wash + hot vignette, by frame. */
const heatAt = (f: number) => {
  if (f >= 525 && f < 600) return 0; // studio hero of the internals stays neutral
  const a = interpolate(f, [480, 524], [0, 0.55], clamp);
  const b = interpolate(f, [600, 640, 860, 959], [0.7, 0.95, 0.95, 0.65], clamp);
  return f < 525 ? a : b;
};

const HeatGrade: React.FC = () => {
  const f = useCurrentFrame();
  const h = heatAt(f);
  if (h <= 0) return null;
  const flick = 0.92 + 0.08 * Math.sin(f * 0.9) * Math.sin(f * 0.37);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "#ff2a2a", mixBlendMode: "color", opacity: 0.32 * h }} />
      <AbsoluteFill style={{ background: "#ff5a4a", mixBlendMode: "soft-light", opacity: 0.55 * h }} />
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse 70% 70% at 50% 60%, rgba(0,0,0,0) 40%, rgba(120,8,4,.65) 100%)",
          opacity: h * flick,
        }}
      />
    </AbsoluteFill>
  );
};

/** Netflix-style kicker: small caps label + red tick, bottom-left. */
const Kicker: React.FC<{ start: number; end: number; text: string; hi: string }> = ({ start, end, text, hi }) => {
  const f = useCurrentFrame();
  if (f < start - 1 || f > end) return null;
  const i = interpolate(f, [start, start + 14], [0, 1], { ...clamp, easing: ease });
  const o = interpolate(f, [end - 10, end], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 120, bottom: 120, opacity: i * o, transform: `translateX(${(1 - i) * -16}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <div style={{ width: 4, height: 54, background: RED_ON_DARK, boxShadow: `0 0 14px ${RED_ON_DARK}` }} />
        <div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 18, letterSpacing: 8, color: "rgba(245,245,240,.7)" }}>{text}</div>
          <div style={{ fontFamily: DEVA, fontSize: 34, color: BRAND.white, marginTop: 4, textShadow: "0 3px 18px rgba(0,0,0,.8)" }}>{hi}</div>
        </div>
      </div>
    </div>
  );
};

/** Very short dip at each hard cut (3 frames) — reads as an edit, not a glitch. */
const CUTS = [166, 211, 301, 361, 421, 481, 526, 601, 721, 781, 841];
const CutDip: React.FC = () => {
  const f = useCurrentFrame() + 1;
  let o = 0;
  for (const c of CUTS) {
    if (f >= c - 1 && f <= c + 2) o = Math.max(o, interpolate(f, [c - 1, c, c + 2], [0.25, 0.35, 0], clamp));
  }
  return o > 0 ? <AbsoluteFill style={{ background: "#000", opacity: o }} /> : null;
};

export const ATMFilm: React.FC = () => {
  useBrandFonts();
  const f = useCurrentFrame();
  const fadeIn = interpolate(f, [0, 14], [1, 0], { extrapolateRight: "clamp" });
  const fadeOut = interpolate(f, [FILM_FRAMES - 12, FILM_FRAMES], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={FILM_FRAMES}>
        <Plate dir="atm/film" frames={FILM_FRAMES} />
        <HeatGrade />
        <DocuFinish />
        <CutDip />
        <DocuTitle start={20} end={150} eyebrow="A JUST KNOWIT DOCUMENTARY" hi="ATM के कमरे में AC क्यों?" en="Why every ATM room has an AC" />
        <ACCallout start={170} end={298} />
        <Kicker start={425} end={515} text="INSIDE THE ATM" hi="मशीन के अंदर" />
        <Kicker start={540} end={598} text="EVERY PART MAKES HEAT" hi="हर पुर्ज़ा गर्मी पैदा करता है" />
        <Kicker start={630} end={715} text="NO COOLING" hi="ठंडक नहीं, तो खतरा" />
        <Kicker start={784} end={808} text="AC OFF" hi="AC बंद" />
        <Kicker start={812} end={838} text="AC ON" hi="AC चालू" />
        <AbsoluteFill style={{ background: "#000", opacity: Math.max(fadeIn, fadeOut) }} />
        <Audio src={staticFile("atm/audio/film_sfx.wav")} />
      </Sequence>
      <Sequence from={FILM_FRAMES} durationInFrames={FILM_IDENT}>
        <ChannelIdent episode="EPISODE 1" title="ATM और AC का राज़" />
      </Sequence>
      <LogoBug />
    </AbsoluteFill>
  );
};
