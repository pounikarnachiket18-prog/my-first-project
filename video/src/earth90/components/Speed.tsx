import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT } from "../../earth/fonts";

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const outline = (w: number) => ({ WebkitTextStroke: `${w}px #000`, paintOrder: "stroke fill" as const });

/**
 * Rotation-speed counter: counts up to New Delhi's 1,470 km/h (1,674 x cos 28.6 deg), then steps to 1,670 at the equator.
 */
export const SpeedCounter90: React.FC<{ at: number; delhi: number; eq: number; out: number }> = ({ at, delhi, eq, out }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || f > out + 8) return null;
  const s = spring({ frame: f - at, fps, config: { damping: 14, stiffness: 220 } });
  const v1 = interpolate(f, [at, delhi], [0, 1470], { ...cl, easing: Easing.bezier(0.2, 0, 0.1, 1) });
  const v = f < eq - 8 ? v1 : interpolate(f, [eq - 8, eq], [1470, 1670], cl);
  const label = f < eq - 8 ? "NEW DELHI" : "EQUATOR";
  const o = interpolate(f, [out, out + 8], [1, 0], cl);
  return (
    <div style={{ position: "absolute", top: 240, left: 0, right: 0, textAlign: "center", opacity: o, transform: `scale(${interpolate(s, [0, 1], [0.7, 1])})` }}>
      <div style={{ fontFamily: FONT.sub, fontWeight: 900, fontSize: 52, letterSpacing: 6, color: "#fff", ...outline(8) }}>{label}</div>
      <div style={{ fontFamily: FONT.title, fontSize: 200, lineHeight: 1, color: "#ffd21f", ...outline(12), textShadow: "0 10px 30px rgba(0,0,0,.5)" }}>
        {Math.round(v).toLocaleString("en-IN")}
      </div>
      <div style={{ fontFamily: FONT.sub, fontWeight: 900, fontSize: 64, letterSpacing: 6, color: "#fff", ...outline(8), marginTop: 4 }}>KM/H</div>
    </div>
  );
};

/** Location tag (documentary style), lower-left above the captions. */
export const Place: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [4, 14, dur - 10, dur], [0, 1, 1, 0], cl);
  const w = interpolate(f, [4, 18], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: 150, left: 60, opacity: o, display: "flex", alignItems: "center", gap: 18 }}>
      <div style={{ width: 8, height: 46, background: "#ffd21f", transform: `scaleY(${w})` }} />
      <div style={{ fontFamily: FONT.mono, fontWeight: 700, fontSize: 30, letterSpacing: 4, color: "#fff", textShadow: "0 2px 10px rgba(0,0,0,.9)",
        clipPath: `inset(0 ${(1 - w) * 100}% 0 0)` }}>{text}</div>
    </div>
  );
};
