import React from "react";
import { interpolate, spring } from "remotion";
import { COL, DISPLAY, MONO, SANS } from "../sms/theme";
import { clamp01, easeOut, prog } from "./three";

const FPS = 30;
const sp = (t: number, damping = 15, stiffness = 150) => spring({ frame: t, fps: FPS, config: { damping, stiffness } });

/* ---------------- icons (drawn, no emoji) ---------------- */
export type IconKind = "msg" | "parcel" | "calendar" | "check" | "lock" | "warn" | "tag";
export const Icon: React.FC<{ kind: IconKind; size?: number; color?: string; draw?: number }> = ({ kind, size = 44, color = "white", draw = 1 }) => {
  const p = { fill: "none", stroke: color, strokeWidth: 2, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - draw };
  return (
    <svg width={size} height={size} viewBox="0 0 24 24">
      {kind === "msg" && <path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z" fill={color} />}
      {kind === "parcel" && (
        <>
          <path {...p} d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z" />
          <path {...p} d="M3 7.5 12 12l9-4.5M12 12v9M7.5 5.2l9 4.6" />
        </>
      )}
      {kind === "calendar" && (
        <>
          <rect {...p} x="3" y="5" width="18" height="16" rx="2" />
          <path {...p} d="M3 10h18M8 3v4M16 3v4M8 14h2M14 14h2M8 17h2" />
        </>
      )}
      {kind === "check" && (
        <>
          <circle {...p} cx="12" cy="12" r="9" />
          <path {...p} d="m8 12.5 2.8 2.8L16.5 9.5" />
        </>
      )}
      {kind === "lock" && (
        <>
          <rect {...p} x="4" y="10.5" width="16" height="10.5" rx="2" />
          <path {...p} d="M8 10.5V7a4 4 0 0 1 8 0v3.5M12 14.5v3" />
        </>
      )}
      {kind === "warn" && (
        <>
          <path {...p} d="M12 3 2 20h20z" />
          <path {...p} d="M12 9.5v5M12 17.5v.01" />
        </>
      )}
      {kind === "tag" && (
        <>
          <path {...p} d="M3 12V4h8l10 10-8 8z" />
          <circle {...p} cx="7.5" cy="8.5" r="1.5" />
        </>
      )}
    </svg>
  );
};

/* ---------------- notification card with staged elements ---------------- */
export const CARD2 = { pad: 32, icon: 86, gap: 26, sender: 38, body: 33 };
export const cardSuffix = (sender: string) => ({
  x: CARD2.pad + CARD2.icon + CARD2.gap + (sender.length - 0.5) * 0.6 * CARD2.sender,
  y: CARD2.pad + 0.6 * CARD2.sender,
});

export type Mark = { word: string; color?: string; underline?: boolean; bold?: boolean; roll?: boolean; hl?: number; hlColor?: string };

export const NotifCard: React.FC<{
  sender: string;
  body: string;
  t: number; // frames since the card started
  exitT?: number; // local frame the exit starts
  width?: number;
  icon?: IconKind;
  iconBg?: string;
  marks?: Mark[];
  suffixColor?: string; // override (defaults to category colour)
  border?: string;
  extra?: React.ReactNode;
  time?: string;
  tilt?: number; // entrance tilt (deg)
  from?: "below" | "above" | "front";
}> = ({ sender, body, t, exitT, width = 940, icon = "msg", iconBg, marks = [], suffixColor, border, extra, time = "now", tilt = 28, from = "below" }) => {
  if (t < 0) return null;
  const e = sp(t, 16, 140);
  const out = exitT !== undefined ? prog(t, exitT, exitT + 10) : 0;
  const cat = sender.includes("-") ? sender.slice(-1) : "";
  const sc = suffixColor ?? (cat in COL ? (COL as Record<string, string>)[cat] : COL.text);
  const typed = Math.floor(clamp01((t - 5) / 13) * sender.length);
  const snap = t - 5 - 13; // frames since suffix appeared
  const words = body.split(" ");
  const enterY = from === "below" ? 90 : from === "above" ? -90 : 0;
  const sweep = interpolate(t, [4, 26], [-40, 140], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ perspective: 1200, width }}>
      <div
        style={{
          width,
          boxSizing: "border-box",
          borderRadius: 40,
          position: "relative",
          overflow: "hidden",
          background: "linear-gradient(160deg, rgba(44,47,58,0.96), rgba(22,24,31,0.96))",
          border: border ?? "1px solid rgba(255,255,255,0.10)",
          boxShadow: `0 ${40 - 20 * e}px ${90}px rgba(0,0,0,${0.35 + 0.3 * e}), inset 0 1px 0 rgba(255,255,255,.10)`,
          padding: CARD2.pad,
          display: "flex",
          gap: CARD2.gap,
          alignItems: "flex-start",
          transformOrigin: "50% 100%",
          transform: `translateY(${(1 - e) * enterY - out * 40}px) translateZ(${(1 - e) * -260 + out * 160}px) rotateX(${(1 - e) * tilt - out * 18}deg) scale(${from === "front" ? 1.25 - 0.25 * e : 1})`,
          opacity: clamp01(e * 2) * (1 - out),
          filter: out > 0 ? `blur(${out * 10}px)` : undefined,
        }}
      >
        {/* glass sweep */}
        <div style={{ position: "absolute", top: -40, bottom: -40, left: `${sweep}%`, width: "28%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.10), transparent)", transform: "skewX(-18deg)" }} />
        <div
          style={{
            width: CARD2.icon,
            height: CARD2.icon,
            borderRadius: CARD2.icon / 2,
            flexShrink: 0,
            background: iconBg ?? "linear-gradient(160deg,#5AA9FF 0%,#2563EB 100%)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "inset 0 2px 0 rgba(255,255,255,.35), 0 6px 16px rgba(0,0,0,.45)",
            transform: `scale(${sp(t - 2, 9, 220)})`,
          }}
        >
          <Icon kind={icon} size={CARD2.icon * 0.5} draw={clamp01((t - 4) / 12)} />
        </div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: CARD2.sender, whiteSpace: "pre", color: COL.text }}>
              {sender.slice(0, Math.min(typed, cat ? sender.length - 1 : sender.length))}
              {cat && typed >= sender.length && (
                <span
                  style={{
                    display: "inline-block",
                    color: sc,
                    transform: `scale(${1 + 0.7 * (1 - prog(snap, 0, 8, easeOut))})`,
                    textShadow: `0 0 ${16 + 30 * (1 - prog(snap, 0, 14))}px ${sc}, 0 0 4px ${sc}`,
                  }}
                >
                  {cat}
                </span>
              )}
              {typed < sender.length && <span style={{ color: "#7D8699" }}>▍</span>}
            </span>
            <span style={{ fontFamily: SANS, fontSize: 25, color: COL.sub, opacity: prog(t, 8, 16) }}>{time}</span>
          </div>
          <div style={{ fontFamily: SANS, fontSize: CARD2.body, lineHeight: 1.36, color: "#DCE0E8", marginTop: 10 }}>
            {words.map((w, i) => {
              const wt = t - 10 - i * 0.9;
              const m = marks.find((mk) => w.replace(/[.,!:]$/, "") === mk.word);
              return (
                <span
                  key={i}
                  style={{
                    display: "inline-block",
                    marginRight: "0.28em",
                    opacity: clamp01(wt / 5),
                    transform: `translateY(${(1 - prog(wt, 0, 7, easeOut)) * 14}px)`,
                    color: m?.color,
                    fontWeight: m?.bold ? 800 : undefined,
                    textDecoration: m?.underline ? "underline" : undefined,
                    borderRadius: 8,
                    padding: m?.hl !== undefined ? "0 6px" : undefined,
                    background: m?.hl !== undefined ? `linear-gradient(${m.hlColor ?? "#FF3B3B"}55, ${m.hlColor ?? "#FF3B3B"}55) no-repeat 0 0 / ${m.hl * 100}% 100%` : undefined,
                    boxShadow: m?.hl ? `0 0 0 ${3 * Math.min(1, m.hl)}px ${m.hlColor ?? "#FF3B3B"}` : undefined,
                  }}
                >
                  {m?.roll
                    ? w.split("").map((ch, k) => (
                        <span key={k} style={{ display: "inline-block", minWidth: "0.6em", textAlign: "center" }}>
                          {wt > 6 + k * 2.2 ? ch : String((k * 7 + Math.floor(t * 1.7)) % 10)}
                        </span>
                      ))
                    : w}
                </span>
              );
            })}
          </div>
          {extra}
        </div>
      </div>
    </div>
  );
};

/* ---------------- connector line between two screen points ---------------- */
export const Connector: React.FC<{ a: { x: number; y: number }; b: { x: number; y: number }; p: number; color: string; bend?: number; o?: number }> = ({ a, b, p, color, bend = 0.5, o = 1 }) => {
  if (p <= 0) return null;
  const my = a.y + (b.y - a.y) * bend;
  const d = `M ${a.x} ${a.y} C ${a.x} ${my}, ${b.x} ${my}, ${b.x} ${b.y}`;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity: o }}>
      <defs>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="5" />
        </filter>
      </defs>
      <path d={d} stroke={color} strokeWidth={8} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} filter="url(#glow)" opacity={0.7} />
      <path d={d} stroke="white" strokeWidth={3} fill="none" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      <circle cx={a.x} cy={a.y} r={10} fill={color} />
      {p >= 1 && <circle cx={b.x} cy={b.y} r={12} fill="white" stroke={color} strokeWidth={4} />}
    </svg>
  );
};

/* ---------------- kinetic typography ---------------- */
export const Kinetic: React.FC<{ text: string; t: number; size: number; color?: string; glow?: string; weight?: number; font?: string; stagger?: number; spacing?: number }> = ({
  text,
  t,
  size,
  color = "white",
  glow,
  weight = 900,
  font = DISPLAY,
  stagger = 1.6,
  spacing = 0.02,
}) => (
  <div style={{ display: "flex", justifyContent: "center", fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: 1.05, color, letterSpacing: `${spacing}em` }}>
    {text.split("").map((c, i) => {
      const lt = t - i * stagger;
      const k = prog(lt, 0, 12, easeOut);
      return (
        <span key={i} style={{ display: "inline-block", overflow: "hidden", padding: "0.06em 0" }}>
          <span
            style={{
              display: "inline-block",
              transform: `translateY(${(1 - k) * 105}%) rotate(${(1 - k) * 8}deg)`,
              filter: k < 1 ? `blur(${(1 - k) * 6}px)` : undefined,
              textShadow: glow ? `0 0 30px ${glow}, 0 6px 18px rgba(0,0,0,.7)` : "0 6px 18px rgba(0,0,0,.7)",
              whiteSpace: "pre",
            }}
          >
            {c}
          </span>
        </span>
      );
    })}
  </div>
);

/** Mono label with typewriter + rule line. */
export const Label: React.FC<{ text: string; t: number; color: string; size?: number; line?: boolean }> = ({ text, t, color, size = 28, line = true }) => {
  const n = Math.floor(clamp01(t / (text.length * 0.9)) * text.length);
  const l = prog(t, 2, 18);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 18, justifyContent: "center" }}>
      {line && <div style={{ width: 90 * l, height: 2, background: `linear-gradient(90deg, transparent, ${color})` }} />}
      <span style={{ fontFamily: MONO, fontSize: size, letterSpacing: "0.42em", color, whiteSpace: "pre", textShadow: `0 0 18px ${color}88` }}>
        {text.slice(0, n)}
        <span style={{ opacity: 0 }}>{text.slice(n)}</span>
      </span>
      {line && <div style={{ width: 90 * l, height: 2, background: `linear-gradient(90deg, ${color}, transparent)` }} />}
    </div>
  );
};

/** Chapter title block: label + kinetic word + underline. */
export const ChapterTitle2: React.FC<{ t: number; num: string; word: string; color: string; size?: number }> = ({ t, num, word, color, size }) => {
  if (t < 0) return null;
  const s = size ?? (word.length > 11 ? 98 : word.length > 8 ? 112 : 124);
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
      <Label text={`CATEGORY ${num}`} t={t} color={color} />
      <Kinetic text={word} t={t - 4} size={s} glow={`${color}AA`} />
      <div style={{ width: 520 * prog(t, 14, 34), height: 4, borderRadius: 2, background: `linear-gradient(90deg, transparent, ${color}, transparent)`, boxShadow: `0 0 18px ${color}` }} />
    </div>
  );
};

/** Rubber stamp with weight. */
export const Stamp2: React.FC<{ t: number; text: string; rot?: number; color?: string }> = ({ t, text, rot = -7, color = COL.red }) => {
  if (t < 0) return null;
  const k = prog(t, 0, 5, (x) => x * x);
  const settle = sp(t - 5, 10, 300);
  const scale = t < 5 ? 2.6 - 1.6 * k : 1 + 0.06 * (1 - settle);
  return (
    <div
      style={{
        transform: `rotate(${rot}deg) scale(${scale})`,
        opacity: clamp01(t / 3),
        border: `7px solid ${color}`,
        borderRadius: 16,
        padding: "12px 28px",
        fontFamily: DISPLAY,
        fontWeight: 900,
        fontSize: 52,
        letterSpacing: "0.04em",
        color,
        background: "rgba(14,0,0,.78)",
        boxShadow: `0 0 ${50 * (1 - prog(t, 5, 25)) + 20}px ${color}88, 0 20px 40px rgba(0,0,0,.6)`,
        whiteSpace: "nowrap",
        maskImage: "radial-gradient(circle at 30% 40%, black 70%, rgba(0,0,0,0.82) 100%)",
      }}
    >
      {text}
    </div>
  );
};
