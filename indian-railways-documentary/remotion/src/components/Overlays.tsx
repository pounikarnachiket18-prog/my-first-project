import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate } from "remotion";
import { C, FONT, W, H, easeOut, clamp01 } from "../theme";

/** Rendered Blender frame sequence: frame k of the shot -> <dir>/<k>.jpg (1-based). */
export const FrameSeq: React.FC<{ dir: string; shot: string; frames: number; offset?: number; step?: number }> = ({
  dir,
  shot,
  frames,
  offset = 0,
  step = 1,
}) => {
  const f = useCurrentFrame();
  const raw = Math.min(frames, Math.max(1, f + 1 + offset));
  const k = 1 + Math.floor((raw - 1) / step) * step;
  const name = String(k).padStart(4, "0");
  return (
    <AbsoluteFill>
      <Img
        src={staticFile(`${dir}/${shot}/${name}.jpg`)}
        style={{ width: W, height: H, objectFit: "cover" }}
      />
    </AbsoluteFill>
  );
};

/** Filmic finishing: vignette + subtle grain. */
export const Grade: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%)",
        }}
      />
      <AbsoluteFill
        style={{
          opacity: 0.06,
          mixBlendMode: "overlay",
          backgroundImage:
            "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='" +
            (f % 7) +
            "'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>\")",
        }}
      />
    </AbsoluteFill>
  );
};

/** JUST KNOW IT logo, top-left on every frame. */
export const Logo: React.FC = () => (
  <div style={{ position: "absolute", left: 44, top: 70, display: "flex", alignItems: "center" }}>
    <div
      style={{
        background: C.brand,
        borderRadius: 14,
        padding: "12px 20px",
        boxShadow: "0 6px 20px rgba(0,0,0,0.35)",
      }}
    >
      <Img src={staticFile("jki_logo.png")} style={{ height: 46, display: "block" }} />
    </div>
  </div>
);

type Anchor = [number, number, number];

/** Callout: dot on a projected 3D anchor + leader line + label card. */
export const Callout: React.FC<{
  anchor: Anchor;
  title: string;
  sub?: string;
  start: number;
  end: number;
  dx?: number;
  dy?: number;
  align?: "left" | "right";
  color?: string;
}> = ({ anchor, title, sub, start, end, dx = 0, dy = -260, align = "left", color = C.accent }) => {
  const f = useCurrentFrame();
  if (f < start || f > end) return null;
  const tin = easeOut((f - start) / 14);
  const tout = 1 - clamp01((f - (end - 10)) / 10);
  const op = tin * tout;
  const ax = anchor[0] * W;
  const ay = anchor[1] * H;
  const lx = ax + dx * tin;
  const ly = ay + dy * tin;
  return (
    <AbsoluteFill style={{ opacity: op, pointerEvents: "none" }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <circle cx={ax} cy={ay} r={11} fill="none" stroke={color} strokeWidth={3} />
        <circle cx={ax} cy={ay} r={4.5} fill={color} />
        <line x1={ax} y1={ay} x2={lx} y2={ly} stroke={C.line} strokeWidth={2.5} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: align === "left" ? lx - 8 : undefined,
          right: align === "right" ? W - lx - 8 : undefined,
          top: ly - 92,
          background: C.panel,
          borderLeft: align === "left" ? `5px solid ${color}` : undefined,
          borderRight: align === "right" ? `5px solid ${color}` : undefined,
          padding: "14px 22px 10px",
          borderRadius: 6,
          fontFamily: FONT,
          color: C.text,
          maxWidth: 640,
          backdropFilter: "blur(6px)",
        }}
      >
        <div style={{ fontWeight: 700, fontSize: 36, letterSpacing: 1.5, lineHeight: 1.1 }}>{title}</div>
        {sub ? (
          <div style={{ fontWeight: 600, fontSize: 26, color: C.dim, marginTop: 4, lineHeight: 1.15 }}>{sub}</div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** Small corner tag for simplified/illustrative graphics. */
export const DemoTag: React.FC<{ text?: string; top?: number }> = ({
  text = "SIMPLIFIED DEMONSTRATION · NOT OPERATING DATA",
  top = 1700,
}) => (
  <div
    style={{
      position: "absolute",
      top,
      left: 0,
      right: 0,
      textAlign: "center",
      fontFamily: FONT,
      fontWeight: 600,
      fontSize: 24,
      letterSpacing: 2,
      color: "rgba(255,255,255,0.78)",
    }}
  >
    <span style={{ background: "rgba(0,0,0,0.45)", padding: "8px 16px", borderRadius: 4 }}>{text}</span>
  </div>
);

/** Dashed title chip (echoes the reference's naming card). */
export const TitleChip: React.FC<{ text: string; start: number; end: number; top?: number }> = ({
  text,
  start,
  end,
  top = 820,
}) => {
  const f = useCurrentFrame();
  if (f < start || f > end) return null;
  const t = easeOut((f - start) / 12);
  const o = t * (1 - clamp01((f - (end - 8)) / 8));
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        opacity: o,
        transform: `scale(${interpolate(t, [0, 1], [0.92, 1])})`,
      }}
    >
      <div
        style={{
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 66,
          color: "#fff",
          padding: "16px 40px 8px",
          border: "4px dashed rgba(255,255,255,0.9)",
          borderRadius: 22,
          background: "rgba(10,14,20,0.55)",
          letterSpacing: 2,
          textShadow: "0 3px 12px rgba(0,0,0,0.5)",
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Restrained detection pulse: expanding thin rings at an anchor. */
export const Pulse: React.FC<{ anchor: Anchor; at: number; color?: string }> = ({ anchor, at, color = C.accent }) => {
  const f = useCurrentFrame();
  const t = f - at;
  if (t < 0 || t > 40) return null;
  const ax = anchor[0] * W;
  const ay = anchor[1] * H;
  return (
    <svg width={W} height={H} style={{ position: "absolute", pointerEvents: "none" }}>
      {[0, 8, 16].map((d) => {
        const u = clamp01((t - d) / 24);
        if (u <= 0) return null;
        return (
          <circle
            key={d}
            cx={ax}
            cy={ay}
            r={20 + u * 150}
            fill="none"
            stroke={color}
            strokeWidth={3}
            opacity={(1 - u) * 0.8}
          />
        );
      })}
    </svg>
  );
};

/** Bottom caption line (English technical note), not a subtitle. */
export const Note: React.FC<{ text: string; start: number; end: number; top?: number }> = ({
  text,
  start,
  end,
  top = 1560,
}) => {
  const f = useCurrentFrame();
  if (f < start || f > end) return null;
  const o = easeOut((f - start) / 12) * (1 - clamp01((f - (end - 8)) / 8));
  return (
    <div style={{ position: "absolute", top, left: 70, right: 70, textAlign: "center", opacity: o }}>
      <span
        style={{
          fontFamily: FONT,
          fontWeight: 600,
          fontSize: 34,
          color: C.text,
          background: C.panel,
          padding: "10px 22px 6px",
          borderRadius: 6,
          lineHeight: 1.5,
        }}
      >
        {text}
      </span>
    </div>
  );
};
