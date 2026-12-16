import React from "react";
import { interpolate, useCurrentFrame, Easing } from "remotion";
import { KFONT } from "../fonts";
import { srcSec, TIMELAPSE_FROM } from "../edl";

// Minimal 43-hour bar built only from reference facts: FRIDAY 11 PM (road closed, C7),
// SUNDAY EVENING (open again, C13), 43 HOURS. No intermediate times are shown: while the work
// runs, a light sweeps the track; it fills when the road reopens.
// closes with the road (S06R, 3.0 s in), fills when it reopens (55.8 s on the original timeline)
const T_IN = srcSec((2200 + 2.6 * 30) / 30)!;
const T_DONE = srcSec(55.8)!;
const T_OUT = srcSec(58.9)!;
const YEL = "#E8331F"; // mindset-mode red
// timelapse after the narration (S15, starts at frame 1914): the same 43 hours, run as a clock
const TL0 = TIMELAPSE_FROM / 30;
const TLS = (x: number) => srcSec(1914 / 30 + x)!; // seconds into the timelapse shot -> edit time
const TL_IN = TLS(2.2);
const TL_CLOSE = TLS(2.6);
const TL_OPEN = TLS(8.2);
const TL_OUT = TLS(8.99);

export const Timeline: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const lapse = t >= TL0;
  if (!lapse && (t < T_IN - 0.1 || t > T_OUT + 0.4)) return null;
  if (lapse && t < TL_IN) return null;
  const a = lapse
    ? interpolate(t, [TL_IN, TL_IN + 0.3, TL_OUT - 0.5, TL_OUT], [0, 1, 1, 0.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : interpolate(t, [T_IN, T_IN + 0.5, T_OUT, T_OUT + 0.4], [0, 1, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      });
  const fill = lapse
    ? interpolate(t, [TL_CLOSE, TL_OPEN], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : interpolate(t, [T_DONE, T_DONE + 0.7], [0, 1], {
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
    fontFamily: KFONT,
    fontWeight: 800,
    fontSize: 17,
    letterSpacing: 0,
    color: "rgba(255,255,255,0.9)",
    textShadow: "0 1px 4px rgba(0,0,0,0.9)",
  };
  return (
    <div style={{ position: "absolute", inset: 0, opacity: a }}>
      <div style={{ ...label, left: L - 6 }}>fri 11 pm</div>
      <div style={{ ...label, right: 720 - R - 6, color: fill > 0.98 ? YEL : "rgba(255,255,255,0.9)" }}>sun evening</div>
      <div style={{ ...label, left: 0, right: 0, textAlign: "center", opacity: 0.75 + 0.25 * fill }}>43 hours</div>
      <svg width={720} height={1280} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={L} y1={y} x2={R} y2={y} stroke="rgba(230,231,235,0.55)" strokeWidth={6} strokeLinecap="round" />
        <line x1={L} y1={y} x2={L + (R - L) * fill} y2={y} stroke={YEL} strokeWidth={6} strokeLinecap="round" />
        {fill < 1 && !lapse ? (
          <line x1={Math.max(L, sx - 60)} y1={y} x2={sx} y2={y} stroke="rgba(232,51,31,0.85)" strokeWidth={6} strokeLinecap="round" />
        ) : null}
        <circle cx={L} cy={y} r={5} fill={YEL} />
        <circle cx={R} cy={y} r={5} fill={fill > 0.98 ? YEL : "rgba(255,255,255,0.5)"} />
      </svg>
    </div>
  );
};
