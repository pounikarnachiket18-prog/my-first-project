import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { BRAND, LogoBug, SANS, useBrandFonts } from "./brand";
import { AC_TRACK_REEL } from "./acTrackReel";

/** Vertical reel: shot-for-shot copy of the reference, Just KnowIt branding and colours. */
export const REEL_FRAMES = 972;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const pad = (n: number) => String(n).padStart(4, "0");

const Plate: React.FC = () => {
  const f = useCurrentFrame();
  const i = Math.min(REEL_FRAMES, Math.max(1, f + 1));
  return <Img src={staticFile(`atm/reel/f_${pad(i)}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />;
};

/** Reference-style 'AC' label: dot on the unit, line up and to the right, 'AC' on the line. */
const ACLabel: React.FC<{ start: number; end: number }> = ({ start, end }) => {
  const f = useCurrentFrame();
  if (f < start || f > end) return null;
  const [x, y] = AC_TRACK_REEL[String(f + 1)] ?? [540, 300];
  const p = (a: number, b: number) => interpolate(f, [start + a, start + b], [0, 1], clamp);
  const dot = p(0, 6), l1 = p(4, 14), l2 = p(12, 20), txt = p(16, 24);
  const dx = 70, dy = -110, run = 110;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <g style={{ filter: "drop-shadow(0 2px 4px rgba(0,0,0,.5))" }}>
        <circle cx={x} cy={y} r={11 * dot} fill={BRAND.white} />
        <line x1={x} y1={y} x2={x + dx * l1} y2={y + dy * l1} stroke={BRAND.white} strokeWidth={5} strokeLinecap="round" />
        <line x1={x + dx} y1={y + dy} x2={x + dx + run * l2} y2={y + dy} stroke={BRAND.white} strokeWidth={5} strokeLinecap="round" opacity={l2 > 0 ? 1 : 0} />
        <text x={x + dx + 18} y={y + dy - 16} fontFamily={SANS} fontStyle="italic" fontWeight={900} fontSize={64} fill={BRAND.white} opacity={txt}>
          AC
        </text>
      </g>
    </svg>
  );
};

/** Heat: the reference washes the frame pink/red while the machine overheats. */
const heatAt = (f: number) => {
  if (f >= 510 && f < 600) return 0; // neutral studio shot of the internals
  return f < 510 ? interpolate(f, [470, 505], [0, 0.75], clamp) : interpolate(f, [600, 625], [0.6, 1], clamp);
};
const Heat: React.FC = () => {
  const h = heatAt(useCurrentFrame());
  if (h <= 0) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "#ff4d5e", mixBlendMode: "color", opacity: 0.35 * h }} />
      <AbsoluteFill style={{ background: "#ff7a80", mixBlendMode: "soft-light", opacity: 0.5 * h }} />
    </AbsoluteFill>
  );
};

/** Rising white smoke (reference 20 s on), procedural turbulence drifting upward. */
const Smoke: React.FC = () => {
  const f = useCurrentFrame();
  if (f < 598) return null;
  const o = interpolate(f, [598, 700], [0, 1], clamp);
  const layers = [
    { freq: 0.0045, seed: 3, speed: 2.2, op: 0.55, blur: 6 },
    { freq: 0.009, seed: 11, speed: 3.4, op: 0.4, blur: 3 },
  ];
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o }}>
      {layers.map((L, i) => (
        <svg key={i} width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <defs>
            <filter id={`sm${i}`} x="0" y="0" width="100%" height="100%">
              <feTurbulence type="fractalNoise" baseFrequency={L.freq} numOctaves={4} seed={L.seed} result="n" />
              <feColorMatrix
                in="n"
                type="matrix"
                values="0 0 0 0 0.93  0 0 0 0 0.93  0 0 0 0 0.94  0 0 0 2.6 -1.05"
              />
              <feGaussianBlur stdDeviation={L.blur} />
            </filter>
            <radialGradient id={`smm${i}`} cx="0.5" cy="0.62" r="0.62">
              <stop offset="0" stopColor="#fff" stopOpacity={1} />
              <stop offset="0.7" stopColor="#fff" stopOpacity={0.5} />
              <stop offset="1" stopColor="#fff" stopOpacity={0} />
            </radialGradient>
            <mask id={`smk${i}`}>
              <rect width={1080} height={1920} fill={`url(#smm${i})`} />
            </mask>
          </defs>
          <g mask={`url(#smk${i})`} opacity={L.op}>
            <g transform={`translate(${Math.sin(f / 40 + i) * 30} ${-(f - 598) * L.speed})`}>
              <rect x={-200} y={0} width={1480} height={2900} filter={`url(#sm${i})`} />
            </g>
          </g>
        </svg>
      ))}
    </AbsoluteFill>
  );
};

export const ATMReel: React.FC = () => {
  useBrandFonts();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={REEL_FRAMES}>
        <Plate />
        <Heat />
        <Smoke />
        <ACLabel start={163} end={306} />
        <Audio src={staticFile("atm/audio/reel_sfx.wav")} />
      </Sequence>
      <LogoBug />
    </AbsoluteFill>
  );
};
