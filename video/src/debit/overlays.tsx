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
        {text}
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
