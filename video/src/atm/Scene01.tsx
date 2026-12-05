import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { BRAND, LogoBug, SANS, useBrandFonts } from "./brand";
import { ChannelIdent, DocuFinish, DocuTitle, gradeFilter, RED_ON_DARK } from "./Docu";

const pad = (n: number) => String(n).padStart(4, "0");

/** Blender render of scene 01 (frames 1..240). */
export const Plate: React.FC<{ dir: string; frames: number }> = ({ dir, frames }) => {
  const f = useCurrentFrame();
  const i = Math.min(frames, Math.max(1, f + 1));
  return <Img src={staticFile(`${dir}/f_${pad(i)}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: gradeFilter }} />;
};

const ease = Easing.bezier(0.22, 1, 0.36, 1);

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
      <circle cx={x} cy={y} r={20 * dot} fill="none" stroke={RED_ON_DARK} strokeWidth={2} opacity={dot} />
      <line x1={x} y1={y} x2={x + dx * l1} y2={y + dy * l1} stroke={BRAND.white} strokeWidth={3} />
      <line x1={x + dx} y1={y + dy} x2={x + dx + run * l2} y2={y + dy} stroke={BRAND.white} strokeWidth={3} opacity={l2 > 0 ? 1 : 0} />
      <g opacity={card} transform={`translate(${x + dx + run + 14}, ${y + dy - 40 + (1 - card) * 10})`}>
        <rect width={250} height={80} rx={6} fill="rgba(23,25,35,.86)" stroke="rgba(227,18,31,.9)" strokeWidth={1.5} />
        <rect width={6} height={80} fill={RED_ON_DARK} />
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

export const SCENE01_FRAMES = 240;
export const IDENT_FRAMES = 96;

export const ATMScene01: React.FC = () => {
  useBrandFonts();
  const f = useCurrentFrame();
  const fadeIn = interpolate(f, [0, 14], [1, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={SCENE01_FRAMES}>
        <Plate dir="atm/s01" frames={SCENE01_FRAMES} />
        <DocuFinish />
        <DocuTitle start={26} end={118} eyebrow="A JUST KNOWIT DOCUMENTARY" hi="ATM के कमरे में AC क्यों?" en="Why every ATM room has an AC" />
        <ACCallout x={1000} y={96} />
        <AbsoluteFill style={{ background: "#000", opacity: fadeIn }} />
        <Audio src={staticFile("atm/audio/scene01_sfx.wav")} />
      </Sequence>
      <Sequence from={SCENE01_FRAMES} durationInFrames={IDENT_FRAMES}>
        <ChannelIdent episode="EPISODE 1" title="ATM और AC का राज़" />
      </Sequence>
      {/* channel logo on every frame */}
      <LogoBug />
    </AbsoluteFill>
  );
};
