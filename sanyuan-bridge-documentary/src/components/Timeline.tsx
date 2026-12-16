import React from "react";
import { interpolate, useCurrentFrame, Easing } from "remotion";
import { FONT } from "../fonts";

// Minimal 43-hour bar built only from reference facts: FRIDAY 11 PM (road closed, C7),
// SUNDAY EVENING (open again, C13), 43 HOURS. No intermediate times are shown: while the work
// runs, a light sweeps the track; it fills when the road reopens.
const T_IN = 23.9;
const T_DONE = 55.8;
const T_OUT = 58.9;
const YEL = "#E5D056";

export const Timeline: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  if (t < T_IN - 0.1 || t > T_OUT + 0.4) return null;
  const a = interpolate(t, [T_IN, T_IN + 0.5, T_OUT, T_OUT + 0.4], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const fill = interpolate(t, [T_DONE, T_DONE + 0.7], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const L = 70;
  const R = 650;
  const y = 1150;
  const sweep = ((t - T_IN) / 2.4) % 1;
  const sx = L + (R - L) * sweep;
  const label: React.CSSProperties = {
    position: "absolute",
    top: y - 30,
    fontFamily: FONT,
    fontWeight: 700,
    fontSize: 13,
    letterSpacing: 2,
    color: "rgba(255,255,255,0.9)",
    textShadow: "0 1px 4px rgba(0,0,0,0.9)",
  };
  return (
    <div style={{ position: "absolute", inset: 0, opacity: a }}>
      <div style={{ ...label, left: L - 6 }}>FRI 11 PM</div>
      <div style={{ ...label, right: 720 - R - 6, color: fill > 0.98 ? YEL : "rgba(255,255,255,0.9)" }}>SUN EVENING</div>
      <div style={{ ...label, left: 0, right: 0, textAlign: "center", opacity: 0.75 + 0.25 * fill }}>43 HOURS</div>
      <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={L} y1={y} x2={R} y2={y} stroke="rgba(255,255,255,0.35)" strokeWidth={2} />
        <line x1={L} y1={y} x2={L + (R - L) * fill} y2={y} stroke={YEL} strokeWidth={3} />
        {fill < 1 ? (
          <line x1={Math.max(L, sx - 60)} y1={y} x2={sx} y2={y} stroke="rgba(229,208,86,0.8)" strokeWidth={2.5} strokeLinecap="round" />
        ) : null}
        <circle cx={L} cy={y} r={5} fill={YEL} />
        <circle cx={R} cy={y} r={5} fill={fill > 0.98 ? YEL : "rgba(255,255,255,0.5)"} />
      </svg>
    </div>
  );
};
