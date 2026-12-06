// 2D motion-graphics layer: data pills, ticks/crosses, data bars, watermark.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { CYAN, OK_GREEN, RED_GLOW } from "./tex";
import { HI, IN, MONO } from "./fonts";
import { H, W, clamp01, easeOut } from "./timeline";

type PillProps = {
  text: string;
  tag?: string;
  x: number;
  y: number;
  t: number; // 0..1 appear
  color?: string;
  scale?: number;
  strike?: number; // 0..1 strike-through + dim
  badge?: "ok" | "no";
  badgeT?: number;
};
/** rounded glowing data pill, like the reference's card-number / code tags */
export const Pill: React.FC<PillProps> = ({ text, tag, x, y, t, color = RED_GLOW, scale = 1, strike = 0, badge, badgeT = 1 }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  const dim = 1 - 0.55 * strike;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%,-50%) scale(${(0.85 + 0.15 * k) * scale})`,
        opacity: k * dim,
        display: "flex",
        alignItems: "center",
        gap: 16,
      }}
    >
      <div
        style={{
          position: "relative",
          display: "flex",
          alignItems: "center",
          gap: 14,
          padding: "12px 30px",
          borderRadius: 999,
          border: `4px solid ${color}`,
          background: "rgba(20,14,14,0.82)",
          boxShadow: `0 0 26px ${color}aa, inset 0 0 14px ${color}55`,
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 46,
          color: strike > 0.5 ? "#b9b9b9" : color === RED_GLOW ? "#ff8f84" : "#c9f6fc",
          whiteSpace: "nowrap",
          letterSpacing: 2,
        }}
      >
        {tag && <span style={{ fontSize: 22, opacity: 0.75, letterSpacing: 1 }}>{tag}</span>}
        {scramble(text, clamp01(t * 1.15))}
        {strike > 0 && (
          <div style={{ position: "absolute", left: 22, right: 22, top: "50%", height: 4, background: "#d0d0d0", transform: `scaleX(${clamp01(strike * 1.4)})`, transformOrigin: "left" }} />
        )}
      </div>
      {badge && <Badge kind={badge} t={badgeT} size={58} />}
    </div>
  );
};

export const Badge: React.FC<{ kind: "ok" | "no"; t: number; size?: number; x?: number; y?: number }> = ({ kind, t, size = 64, x, y }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  const col = kind === "ok" ? OK_GREEN : "#e0463a";
  const pos: React.CSSProperties = x !== undefined ? { position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) scale(${0.6 + 0.4 * k})` } : { transform: `scale(${0.6 + 0.4 * k})` };
  return (
    <div style={{ ...pos, width: size, height: size, borderRadius: "50%", background: col, opacity: k, boxShadow: `0 0 24px ${col}`, display: "flex", alignItems: "center", justifyContent: "center", border: "3px solid rgba(255,255,255,0.85)" }}>
      <svg width={size * 0.55} height={size * 0.55} viewBox="0 0 20 20">
        {kind === "ok" ? (
          <path d="M3 10.5 L8 15 L17 4.5" stroke="#fff" strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        ) : (
          <path d="M4 4 L16 16 M16 4 L4 16" stroke="#fff" strokeWidth={3.2} strokeLinecap="round" />
        )}
      </svg>
    </div>
  );
};

/** callout label with a leader line (reference: "PHYSICAL CARD") */
export const Callout: React.FC<{ text: string; hi?: string; x: number; y: number; toX: number; toY: number; t: number }> = ({ text, hi, x, y, toX, toY, t }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <line x1={x} y1={y + 30} x2={x + (toX - x) * k} y2={y + 30 + (toY - y - 30) * k} stroke="#fff" strokeWidth={3} opacity={0.9} />
        <circle cx={toX} cy={toY} r={9} fill="none" stroke="#fff" strokeWidth={3} opacity={k} />
      </svg>
      <div style={{ position: "absolute", left: x - 10, top: y - 34, opacity: k, display: "flex", alignItems: "center", gap: 14, background: "rgba(18,18,20,0.78)", padding: "8px 20px 8px 0", borderRadius: 8 }}>
        <div style={{ width: 8, height: 54, background: RED_GLOW, boxShadow: `0 0 12px ${RED_GLOW}` }} />
        <div>
          <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 40, color: "#fff", letterSpacing: 3 }}>{text}</div>
          {hi && <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 30, color: "rgba(255,255,255,0.8)", marginTop: -4 }}>{hi}</div>}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** red magnetic "data bars" scanning across the stripe (macro shot) */
export const DataBars: React.FC<{ y: number; h: number; t: number; scan: number }> = ({ y, h, t, scan }) => {
  if (t <= 0.001) return null;
  const bars: React.ReactNode[] = [];
  let x = 0, i = 0;
  while (x < W) {
    const w = 3 + ((i * 7919) % 11);
    const on = ((i * 104729) % 7) > 2;
    if (on) bars.push(<div key={i} style={{ position: "absolute", left: x, top: 0, width: w, height: h, background: "#ff3b2e", opacity: 0.55 + ((i * 31) % 5) * 0.08 }} />);
    x += w + 3 + ((i * 13) % 6);
    i++;
  }
  return (
    <div style={{ position: "absolute", left: 0, top: y - h / 2, width: W, height: h, opacity: t, mixBlendMode: "screen", filter: "blur(0.6px)", WebkitMaskImage: `linear-gradient(90deg, #000 ${scan * 100}%, transparent ${scan * 100 + 6}%)` }}>
      {bars}
      <div style={{ position: "absolute", left: `${scan * 100}%`, top: -20, width: 90, height: h + 40, marginLeft: -60, background: "radial-gradient(closest-side, rgba(255,140,110,0.9), transparent)" }} />
    </div>
  );
};

/** JUST KNOW IT bug — top-left, every frame */
export const Watermark: React.FC<{ opacity?: number }> = ({ opacity = 0.9 }) => (
  <div style={{ position: "absolute", left: 46, top: 60, display: "flex", alignItems: "center", gap: 12, opacity }}>
    <div style={{ background: "#C0010F", borderRadius: 14, padding: "10px 16px 8px", display: "flex", alignItems: "center", gap: 10, boxShadow: "0 6px 18px rgba(0,0,0,0.35)" }}>
      <Img src={staticFile("debit/logo/brain-white.png")} style={{ height: 46 }} />
      <Img src={staticFile("debit/logo/wordmark-white.png")} style={{ height: 30 }} />
    </div>
  </div>
);

/** small chapter tag under the pills (bilingual) */
export const Tag: React.FC<{ en: string; hi: string; x: number; y: number; t: number; color?: string }> = ({ en, hi, x, y, t, color = CYAN }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - k) * 14}px)`, opacity: k, textAlign: "center" }}>
      <div style={{ fontFamily: IN, fontWeight: 700, fontSize: 40, color: "#fff", letterSpacing: 4, textShadow: "0 3px 12px rgba(0,0,0,0.6)" }}>{en}</div>
      <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 36, color, marginTop: 2, textShadow: "0 3px 12px rgba(0,0,0,0.6)" }}>{hi}</div>
    </div>
  );
};

// ------------------------------------------------------------------ premium annotation kit
/** technical callout: dot on the 3D anchor, elbow leader, label block (draws on with t) */
export const Anno: React.FC<{ at: [number, number]; to: [number, number]; en: string; hi?: string; t: number; color?: string; align?: "left" | "right" }> = ({ at, to, en, hi, t, color = "#7fe3f0", align }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  const right = align ? align === "right" : to[0] >= at[0];
  const elbow: [number, number] = [at[0] + (to[0] - at[0]) * 0.35, to[1]];
  const segA = Math.min(1, k * 2), segB = Math.max(0, k * 2 - 1);
  const e1: [number, number] = [at[0] + (elbow[0] - at[0]) * segA, at[1] + (elbow[1] - at[1]) * segA];
  const e2: [number, number] = [elbow[0] + (to[0] - elbow[0]) * segB, to[1]];
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        <circle cx={at[0]} cy={at[1]} r={7} fill={color} opacity={k} />
        <circle cx={at[0]} cy={at[1]} r={16 * k} fill="none" stroke={color} strokeWidth={2} opacity={0.6 * k} />
        <polyline points={`${at[0]},${at[1]} ${e1[0]},${e1[1]} ${segB > 0 ? `${e2[0]},${e2[1]}` : ""}`} fill="none" stroke={color} strokeWidth={2.5} />
      </svg>
      <div
        style={{
          position: "absolute",
          bottom: H - to[1] + 8,
          ...(right ? { right: W - to[0] } : { left: to[0] }),
          opacity: segB,
          transform: `translateX(${(right ? -1 : 1) * (1 - segB) * 12}px)`,
          textAlign: right ? "right" : "left",
        }}
      >
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 30, color: "#fff", letterSpacing: 3, textShadow: "0 2px 10px rgba(0,0,0,0.7)" }}>{en}</div>
        {hi && <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 28, color, marginTop: -2, textShadow: "0 2px 10px rgba(0,0,0,0.7)" }}>{hi}</div>}
      </div>
    </AbsoluteFill>
  );
};

/** four corner brackets around a screen-space box */
export const Brackets: React.FC<{ x: number; y: number; w: number; h: number; t: number; color?: string }> = ({ x, y, w, h, t, color = "#7fe3f0" }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  const L = Math.min(w, h) * 0.18 * k;
  const pad = 14 * (1 - k) + 6;
  const X0 = x - pad, Y0 = y - pad, X1 = x + w + pad, Y1 = y + h + pad;
  const d = `M${X0},${Y0 + L} L${X0},${Y0} L${X0 + L},${Y0} M${X1 - L},${Y0} L${X1},${Y0} L${X1},${Y0 + L} M${X1},${Y1 - L} L${X1},${Y1} L${X1 - L},${Y1} M${X0 + L},${Y1} L${X0},${Y1} L${X0},${Y1 - L}`;
  return (
    <svg width={W} height={H} style={{ position: "absolute", pointerEvents: "none" }}>
      <path d={d} fill="none" stroke={color} strokeWidth={4} opacity={k} />
    </svg>
  );
};

/** editorial chapter header: index number, rule, bilingual title */
export const Chapter: React.FC<{ n: string; en: string; hi: string; t: number; y?: number; dark?: boolean }> = ({ n, en, hi, t, y = 250, dark = false }) => {
  if (t <= 0.001) return null;
  const k = easeOut(t);
  const ink = dark ? "#151515" : "#fff";
  return (
    <div style={{ position: "absolute", left: 70, top: y, opacity: k, transform: `translateY(${(1 - k) * 20}px)` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 26, color: "#ff8a3d", letterSpacing: 3 }}>{n}</span>
        <div style={{ width: 120 * k, height: 3, background: "#ff8a3d" }} />
      </div>
      <div style={{ fontFamily: IN, fontWeight: 800, fontSize: 64, color: ink, letterSpacing: 1, marginTop: 6, lineHeight: 1.05 }}>{en}</div>
      <div style={{ fontFamily: HI, fontWeight: 700, fontSize: 44, color: dark ? "#333" : "rgba(255,255,255,0.82)", marginTop: 4 }}>{hi}</div>
    </div>
  );
};

/** soft foreground bokeh (shop practicals / forecourt lights) for depth layering */
export const Bokeh: React.FC<{ seed: number; color: string; drift: number; n?: number; opacity?: number }> = ({ seed, color, drift, n = 9, opacity = 0.5 }) => {
  let s = seed;
  const R = () => {
    s = (s * 16807) % 2147483647;
    return s / 2147483647;
  };
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen", opacity }}>
      {Array.from({ length: n }).map((_, i) => {
        const x = R() * W, y = R() * H, r = 60 + R() * 170, z = 0.5 + R();
        return <div key={i} style={{ position: "absolute", left: x + drift * 120 * z - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: `radial-gradient(circle, ${color} 0%, ${color}55 45%, transparent 70%)`, filter: "blur(6px)" }} />;
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ motion graphics (v4)
const GLYPHS = "0123456789ABCDEF#%/";
/** characters resolve from random glyphs, left to right (deterministic per t) */
export const scramble = (text: string, t: number) => {
  if (t >= 1) return text;
  const tick = Math.floor(t * 40);
  return text
    .split("")
    .map((c, i) => {
      if (c === " " || c === "/" || t > (i + 1) / (text.length + 2)) return c;
      return GLYPHS[(i * 7 + tick * 13) % GLYPHS.length];
    })
    .join("");
};

type Pt = [number, number];
/** circuit traces drawing outward from a point, with data pulses running along them */
export const Traces: React.FC<{ from: Pt; t: number; flow: number; color?: string; n?: number; reach?: number; seed?: number }> = ({ from, t, flow, color = CYAN, n = 8, reach = 300, seed = 3 }) => {
  if (t <= 0.001) return null;
  let sd = seed * 9301 + 49297;
  const R = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  const paths = Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2 + R() * 0.4;
    const hx = Math.cos(a) >= 0 ? 1 : -1, vy = Math.sin(a) >= 0 ? 1 : -1;
    const horiz = Math.abs(Math.cos(a)) > 0.5;
    const l1 = 40 + R() * 50, l2 = 40 + R() * 60, l3 = reach * (0.45 + R() * 0.55);
    const p0: Pt = [from[0] + hx * 22, from[1] + vy * 14];
    const p1: Pt = horiz ? [p0[0] + hx * l1, p0[1]] : [p0[0], p0[1] + vy * l1];
    const p2: Pt = [p1[0] + hx * l2 * 0.7, p1[1] + vy * l2 * 0.7];
    const p3: Pt = horiz ? [p2[0] + hx * l3, p2[1]] : [p2[0], p2[1] + vy * l3];
    return [p0, p1, p2, p3];
  });
  const at = (pts: Pt[], u: number): Pt => {
    const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
    let d = u * seg.reduce((a, b) => a + b, 0);
    for (let i = 0; i < seg.length; i++) {
      if (d <= seg[i]) return [pts[i][0] + ((pts[i + 1][0] - pts[i][0]) * d) / seg[i], pts[i][1] + ((pts[i + 1][1] - pts[i][1]) * d) / seg[i]];
      d -= seg[i];
    }
    return pts[pts.length - 1];
  };
  const k = easeOut(clamp01(t));
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {paths.map((pts, i) => {
          const end = pts[pts.length - 1];
          const u = (flow * 0.9 + i * 0.137) % 1;
          const dot = at(pts, u);
          return (
            <g key={i} opacity={0.9}>
              <polyline points={pts.map((p) => p.join(",")).join(" ")} fill="none" stroke={color} strokeWidth={2.2} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} opacity={0.65} />
              {k > 0.98 && <circle cx={end[0]} cy={end[1]} r={5} fill="none" stroke={color} strokeWidth={2} />}
              {k > 0.98 && <circle cx={dot[0]} cy={dot[1]} r={4.5} fill="#ffffff" style={{ filter: `drop-shadow(0 0 6px ${color})` }} />}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** expanding signal rings from a point; phase is a free-running time value */
export const Ripple: React.FC<{ at: Pt; t: number; phase: number; color?: string; r?: number; n?: number }> = ({ at, t, phase, color = CYAN, r = 200, n = 3 }) => {
  if (t <= 0.001) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: clamp01(t) }}>
      <svg width={W} height={H} style={{ position: "absolute" }}>
        {Array.from({ length: n }, (_, i) => {
          const u = (phase + i / n) % 1;
          return <circle key={i} cx={at[0]} cy={at[1]} r={12 + r * u} fill="none" stroke={color} strokeWidth={3 * (1 - u) + 0.5} opacity={(1 - u) * 0.8} />;
        })}
        <circle cx={at[0]} cy={at[1]} r={6} fill={color} />
      </svg>
    </AbsoluteFill>
  );
};

/** precise scan line across a screen-space box, with a soft trailing band and tick ruler */
export const Scan: React.FC<{ x: number; y: number; w: number; h: number; u: number; color?: string }> = ({ x, y, w, h, u, color = CYAN }) => {
  if (u <= 0.001 || u >= 0.999) return null;
  const sx = x + w * easeOut(u);
  const fade = Math.sin(Math.PI * u);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: fade }}>
      <div style={{ position: "absolute", left: x, top: y, width: Math.max(0, sx - x), height: h, background: `linear-gradient(90deg, transparent, ${color}22 70%, ${color}55)`, mixBlendMode: "screen" }} />
      <div style={{ position: "absolute", left: sx - 1.5, top: y - 18, width: 3, height: h + 36, background: "#fff", boxShadow: `0 0 18px 4px ${color}` }} />
      <div style={{ position: "absolute", left: sx + 10, top: y - 34, fontFamily: MONO, fontSize: 20, color: "#fff", letterSpacing: 2 }}>{String(Math.round(u * 100)).padStart(3, "0")}%</div>
    </AbsoluteFill>
  );
};
