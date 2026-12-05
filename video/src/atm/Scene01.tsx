import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BRAND, DEVA, FilmFinish, LogoBug, SANS, useBrandFonts } from "./brand";

const pad = (n: number) => String(n).padStart(4, "0");

/** Blender render of scene 01 (frames 1..240). */
export const Plate: React.FC<{ dir: string; frames: number }> = ({ dir, frames }) => {
  const f = useCurrentFrame();
  const i = Math.min(frames, Math.max(1, f + 1));
  return <Img src={staticFile(`${dir}/f_${pad(i)}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
};

const ease = Easing.bezier(0.22, 1, 0.36, 1);

/** Cold-open title over the AC macro. */
const ColdOpenTitle: React.FC = () => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [26, 50], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const out = interpolate(f, [100, 118], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const o = inn * out;
  const rule = interpolate(f, [30, 62], [0, 220], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <div style={{ position: "absolute", left: 120, bottom: 150, opacity: o, transform: `translateY(${(1 - inn) * 18}px)` }}>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 22, letterSpacing: 6, color: BRAND.orange }}>
        JUST KNOW IT · EXPLAINED
      </div>
      <div style={{ height: 3, width: rule, background: BRAND.orange, margin: "16px 0 22px" }} />
      <div style={{ fontFamily: DEVA, fontSize: 64, color: BRAND.white, lineHeight: 1.15, textShadow: "0 4px 24px rgba(0,0,0,.6)" }}>
        ATM के कमरे में AC क्यों?
      </div>
      <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 28, color: "rgba(245,245,240,.72)", marginTop: 10 }}>
        Why every ATM room has an AC
      </div>
    </div>
  );
};

/** Reference-style 'AC' callout, re-designed: dot on the unit, elbow line, label card. */
const ACCallout: React.FC<{ x: number; y: number }> = ({ x, y }) => {
  const f = useCurrentFrame();
  const s = 176;
  const p = (a: number, b: number) =>
    interpolate(f, [s + a, s + b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const dot = p(0, 10);
  const l1 = p(6, 20);
  const l2 = p(16, 30);
  const card = p(24, 40);
  const dx = 150, dy = 120, run = 120;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <circle cx={x} cy={y} r={9 * dot} fill={BRAND.white} />
      <circle cx={x} cy={y} r={20 * dot} fill="none" stroke={BRAND.orange} strokeWidth={2} opacity={dot} />
      <line x1={x} y1={y} x2={x + dx * l1} y2={y + dy * l1} stroke={BRAND.white} strokeWidth={3} />
      <line x1={x + dx} y1={y + dy} x2={x + dx + run * l2} y2={y + dy} stroke={BRAND.white} strokeWidth={3} opacity={l2 > 0 ? 1 : 0} />
      <g opacity={card} transform={`translate(${x + dx + run + 14}, ${y + dy - 40 + (1 - card) * 10})`}>
        <rect width={250} height={80} rx={6} fill="rgba(23,25,35,.86)" stroke="rgba(249,115,22,.9)" strokeWidth={1.5} />
        <rect width={6} height={80} fill={BRAND.orange} />
        <text x={26} y={50} fontFamily={SANS} fontWeight={900} fontSize={40} fill={BRAND.white}>
          AC
        </text>
        <text x={90} y={36} fontFamily={SANS} fontWeight={600} fontSize={16} fill="rgba(245,245,240,.75)">
          AIR
        </text>
        <text x={90} y={58} fontFamily={SANS} fontWeight={600} fontSize={16} fill="rgba(245,245,240,.75)">
          CONDITIONER
        </text>
      </g>
    </svg>
  );
};

export const ATMScene01: React.FC = () => {
  useBrandFonts();
  const f = useCurrentFrame();
  const fadeIn = interpolate(f, [0, 14], [1, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate dir="atm/s01" frames={240} />
      <FilmFinish />
      <ColdOpenTitle />
      <ACCallout x={1000} y={96} />
      <LogoBug delay={6} />
      <AbsoluteFill style={{ background: "#000", opacity: fadeIn }} />
      <Audio src={staticFile("atm/audio/scene01_sfx.wav")} />
    </AbsoluteFill>
  );
};
