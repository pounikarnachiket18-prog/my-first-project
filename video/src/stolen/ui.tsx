/**
 * Motion-graphics UI kit for the reel: background, logo bug, word-by-word
 * captions with highlighted keywords, step chip, phone mockup, icons and
 * glowing animated paths.
 */
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";
import { evolvePath, getLength, getPointAtLength } from "@remotion/paths";
import { BEATS, DIM, FONT, PANEL, RED, RED_DEEP, STROKE, clamp, easeOut, pop, useT, Word } from "./lib";

/* ---------------------------------------------------------------- fonts */
const FACES: [string, string][] = [
  ["JKI Sans", "InterTight.woff2"],
  ["JKI Mono", "JetBrainsMono.woff2"],
];
let fontsReady = false;
export function useFonts() {
  const [handle] = useState(() => (fontsReady ? null : delayRender("fonts")));
  useEffect(() => {
    if (handle === null) return;
    Promise.all(
      FACES.map(([family, file]) => {
        const f = new FontFace(family, `url(${staticFile(`jki/fonts/${file}`)}) format('woff2')`, { weight: "100 900" });
        document.fonts.add(f);
        return f.load();
      }),
    ).then(() => {
      fontsReady = true;
      continueRender(handle);
    });
  }, [handle]);
}

/* ----------------------------------------------------------- background */
export const Background: React.FC<{ alarm?: number }> = ({ alarm = 0 }) => {
  const t = useT();
  const gx = 540 + Math.sin(t * 0.21) * 220;
  const gy = 980 + Math.cos(t * 0.17) * 260;
  return (
    <AbsoluteFill style={{ background: "#09090b" }}>
      <AbsoluteFill
        style={{
          backgroundImage: "radial-gradient(circle, rgba(255,255,255,0.075) 1.6px, transparent 1.8px)",
          backgroundSize: "38px 38px",
          backgroundPosition: `0px ${(t * 6) % 38}px`,
          maskImage: "radial-gradient(ellipse 75% 60% at 50% 52%, #000 30%, transparent 85%)",
          WebkitMaskImage: "radial-gradient(ellipse 75% 60% at 50% 52%, #000 30%, transparent 85%)",
        }}
      />
      <AbsoluteFill style={{ background: `radial-gradient(circle 620px at ${gx}px ${gy}px, rgba(192,1,15,${0.16 + alarm * 0.3}) 0%, rgba(192,1,15,0) 70%)` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.75) 100%)" }} />
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------- logo bug */
export const LogoBug: React.FC = () => {
  const t = useT();
  const a = easeOut(t / 0.6);
  return (
    <Img
      src={staticFile("jki/logo/justknowit-white.png")}
      style={{ position: "absolute", left: 50, top: 74, height: 96, opacity: 0.95 * a, filter: "drop-shadow(0 2px 10px rgba(0,0,0,0.7))" }}
    />
  );
};

/* ------------------------------------------------------------- captions */
type Chunk = { words: Word[]; start: number; end: number };
const CHUNKS: Chunk[] = (() => {
  const out: Chunk[] = [];
  for (const b of BEATS) {
    let cur: Word[] = [];
    let chars = 0;
    const flush = () => {
      if (cur.length) out.push({ words: cur, start: cur[0].t, end: 0 });
      cur = [];
      chars = 0;
    };
    for (const w of b.words) {
      if (chars + w.w.length > 24 && cur.length) flush();
      cur.push(w);
      chars += w.w.length + 1;
      if (/[.?!,:]$/.test(w.w) && chars > 9) flush();
    }
    flush();
    // don't leave a lone trailing word: fold it into the previous chunk
    const last = out[out.length - 1];
    const prev = out[out.length - 2];
    if (last && prev && last.words.length === 1 && b.words.includes(prev.words[0]) && prev.words.reduce((n, w) => n + w.w.length + 1, 0) + last.words[0].w.length <= 34) {
      prev.words.push(...last.words);
      out.pop();
    }
    // a beat's last chunk stays until the beat's speech ends (+ a breath)
    out[out.length - 1].end = b.speechEnd + 0.45;
  }
  for (let i = 0; i < out.length; i++) {
    if (!out[i].end) out[i].end = out[i + 1].start - 0.02;
  }
  return out;
})();

export const Captions: React.FC = () => {
  const t = useT();
  const c = CHUNKS.find((k) => t >= k.start - 0.06 && t < k.end);
  if (!c) return null;
  const fadeOut = 1 - clamp((t - (c.end - 0.12)) / 0.12);
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 236,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignItems: "center",
        gap: "6px 16px",
        opacity: fadeOut,
      }}
    >
      {c.words.map((w, i) => {
        const p = pop(t, w.t - 0.04, 1.6);
        const shown = t >= w.t - 0.04;
        if (!shown) return null;
        const txt = w.w;
        const base: React.CSSProperties = {
          fontFamily: FONT.sans,
          fontWeight: 800,
          fontSize: 60,
          lineHeight: 1.18,
          letterSpacing: -0.5,
          color: "#fff",
          display: "inline-block",
          transform: `translateY(${(1 - Math.min(p, 1)) * 18}px) scale(${0.86 + 0.14 * p})`,
          opacity: Math.min(1, p * 1.6),
          textShadow: "0 3px 18px rgba(0,0,0,0.9)",
        };
        if (!w.hl) return <span key={i} style={base}>{txt}</span>;
        const m = txt.match(/^(.*?)([.?!,:]?)$/)!;
        return (
          <span key={i} style={{ ...base, textShadow: "none" }}>
            <span
              style={{
                background: `linear-gradient(180deg, ${RED} 0%, ${RED_DEEP} 100%)`,
                borderRadius: 12,
                padding: "0px 14px 4px",
                boxShadow: `0 0 ${24 * clamp(p)}px ${RED}88`,
              }}
            >
              {m[1]}
            </span>
            {m[2] ? <span style={{ marginLeft: 3, textShadow: "0 3px 18px rgba(0,0,0,0.9)" }}>{m[2]}</span> : null}
          </span>
        );
      })}
    </div>
  );
};

/* ---------------------------------------------------------- step tracker */
/** Corner step tracker (1 · 2 · 3) shown during the steps, bottom-left of the stage. */
export const StepTracker: React.FC<{ active: number; a: number }> = ({ active, a }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: 1436, display: "flex", justifyContent: "center", gap: 18, opacity: a }}>
    {[1, 2, 3].map((n) => {
      const on = n === active;
      const done = n < active;
      return (
        <div
          key={n}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "8px 18px",
            borderRadius: 30,
            border: `1.5px solid ${on ? RED : STROKE}`,
            background: on ? "rgba(255,45,58,0.16)" : "rgba(255,255,255,0.04)",
            boxShadow: on ? `0 0 22px ${RED}55` : "none",
            fontFamily: FONT.mono,
            fontWeight: 700,
            fontSize: 22,
            letterSpacing: 3,
            color: on ? "#fff" : done ? "rgba(255,255,255,0.7)" : "rgba(255,255,255,0.35)",
          }}
        >
          {done ? <Check size={22} color="#fff" /> : null}
          STEP {n}
        </div>
      );
    })}
  </div>
);

/* ------------------------------------------------------------- phone */
export const Phone: React.FC<{
  x: number;
  y: number;
  w?: number;
  rot?: number;
  scale?: number;
  opacity?: number;
  glow?: number;
  blur?: number;
  children?: React.ReactNode;
}> = ({ x, y, w = 420, rot = 0, scale = 1, opacity = 1, glow = 0, blur = 0, children }) => {
  const h = w * 2.06;
  const r = w * 0.15;
  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - h / 2,
        width: w,
        height: h,
        transform: `rotate(${rot}deg) scale(${scale})`,
        opacity,
        filter: blur ? `blur(${blur}px)` : undefined,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: r,
          background: "linear-gradient(145deg, #2a2a30 0%, #121215 45%, #1d1d22 100%)",
          boxShadow: `0 30px 80px rgba(0,0,0,0.65), 0 0 0 2px rgba(255,255,255,0.08) inset, 0 0 ${60 * glow}px ${RED}${glow > 0 ? "88" : "00"}`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: w * 0.032,
          borderRadius: r - w * 0.03,
          background: "#0c0c0f",
          overflow: "hidden",
        }}
      >
        {children}
        <div style={{ position: "absolute", top: w * 0.03, left: "50%", width: w * 0.27, height: w * 0.075, marginLeft: -w * 0.135, borderRadius: 40, background: "#000" }} />
      </div>
    </div>
  );
};

/** Phone status bar; `signal` false shows "No service". */
export const StatusBar: React.FC<{ w: number; signal?: boolean; dark?: boolean }> = ({ w, signal = true, dark = false }) => {
  const c = dark ? "#111" : "#fff";
  const s = w / 420;
  return (
    <div style={{ position: "absolute", top: 12 * s, left: 26 * s, right: 26 * s, height: 30 * s, display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: FONT.sans, fontWeight: 700, fontSize: 17 * s, color: c }}>
      <span>9:41</span>
      <span style={{ display: "flex", alignItems: "center", gap: 6 * s }}>
        {signal ? <Bars s={s} c={c} /> : <span style={{ fontSize: 13 * s, color: RED, fontWeight: 700 }}>No service</span>}
        <span style={{ width: 26 * s, height: 12 * s, border: `2px solid ${c}`, borderRadius: 4 * s, position: "relative" }}>
          <span style={{ position: "absolute", left: 1, top: 1, bottom: 1, width: "70%", background: c, borderRadius: 2 }} />
        </span>
      </span>
    </div>
  );
};
const Bars: React.FC<{ s: number; c: string }> = ({ s, c }) => (
  <span style={{ display: "flex", alignItems: "flex-end", gap: 2 * s, height: 13 * s }}>
    {[0.4, 0.6, 0.8, 1].map((h, i) => (
      <span key={i} style={{ width: 3.5 * s, height: `${h * 100}%`, background: c, borderRadius: 1 }} />
    ))}
  </span>
);

/* ------------------------------------------------------------- pieces */
export const Card: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div style={{ position: "absolute", background: PANEL, border: `1.5px solid ${STROKE}`, borderRadius: 28, boxShadow: "0 24px 70px rgba(0,0,0,0.55)", ...style }}>{children}</div>
);

export const Label: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontFamily: FONT.mono, fontSize: 22, fontWeight: 600, letterSpacing: 3, color: DIM, ...style }}>{children}</div>
);

/** Expanding ring(s) – taps, pings, alarms. */
export const Rings: React.FC<{ x: number; y: number; t: number; at: number; color?: string; n?: number; size?: number; period?: number; stroke?: number }> = ({
  x,
  y,
  t,
  at,
  color = RED,
  n = 1,
  size = 140,
  period = 0.9,
  stroke = 4,
}) => (
  <>
    {Array.from({ length: n }).map((_, i) => {
      const u = (t - at - i * period * 0.5) / period;
      if (u < 0 || (n === 1 && u > 1)) return null;
      const k = n === 1 ? u : u % 1;
      const d = size * (0.3 + k);
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: x - d / 2,
            top: y - d / 2,
            width: d,
            height: d,
            borderRadius: "50%",
            border: `${stroke}px solid ${color}`,
            opacity: (1 - k) * 0.9,
            boxShadow: `0 0 20px ${color}66`,
          }}
        />
      );
    })}
  </>
);

/** Glowing path that draws itself (progress 0→1) with an optional travelling spark. */
export const GlowPath: React.FC<{ d: string; p: number; color?: string; width?: number; dashed?: boolean; spark?: boolean; opacity?: number }> = ({
  d,
  p,
  color = RED,
  width = 5,
  dashed = false,
  spark = true,
  opacity = 1,
}) => {
  const pp = clamp(p);
  const ev = evolvePath(pp, d);
  const len = getLength(d);
  const pt = pp > 0 && pp < 1 ? getPointAtLength(d, len * pp) : null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity }}>
      <path d={d} stroke="rgba(255,255,255,0.08)" strokeWidth={width} fill="none" strokeLinecap="round" strokeDasharray={dashed ? "2 14" : undefined} />
      {dashed ? (
        <path d={d} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeDasharray="2 14" style={{ clipPath: undefined }} opacity={pp} />
      ) : (
        <>
          <path d={d} stroke={color} strokeWidth={width * 3.2} fill="none" strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} opacity={0.22} />
          <path d={d} stroke={color} strokeWidth={width} fill="none" strokeLinecap="round" strokeDasharray={ev.strokeDasharray} strokeDashoffset={ev.strokeDashoffset} />
        </>
      )}
      {spark && pt ? (
        <>
          <circle cx={pt.x} cy={pt.y} r={16} fill={color} opacity={0.35} />
          <circle cx={pt.x} cy={pt.y} r={7} fill="#fff" />
        </>
      ) : null}
    </svg>
  );
};

/* ------------------------------------------------------------- icons */
type IP = { size?: number; color?: string; sw?: number };
const Svg: React.FC<{ size: number; children: React.ReactNode; vb?: string }> = ({ size, children, vb = "0 0 24 24" }) => (
  <svg width={size} height={size} viewBox={vb} fill="none" style={{ display: "block", overflow: "visible" }}>
    {children}
  </svg>
);
export const Check: React.FC<IP> = ({ size = 40, color = "#fff", sw = 2.6 }) => (
  <Svg size={size}>
    <path d="M4.5 12.5l5 5L19.5 7" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" />
  </Svg>
);
export const Cross: React.FC<IP> = ({ size = 40, color = RED, sw = 2.6 }) => (
  <Svg size={size}>
    <path d="M6 6l12 12M18 6L6 18" stroke={color} strokeWidth={sw} strokeLinecap="round" />
  </Svg>
);
export const LockIcon: React.FC<IP & { open?: number }> = ({ size = 60, color = "#fff", sw = 2, open = 0 }) => (
  <Svg size={size}>
    <rect x="4.5" y="10.5" width="15" height="10.5" rx="2.5" stroke={color} strokeWidth={sw} />
    <g style={{ transform: `translate(${open * 5}px, ${-open * 2.5}px)`, transformOrigin: "16px 10px" }}>
      <path d="M8 10.5V7.5a4 4 0 018 0v3" stroke={color} strokeWidth={sw} strokeLinecap="round" />
    </g>
    <circle cx="12" cy="15.5" r="1.5" fill={color} />
  </Svg>
);
export const ShieldIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.8 }) => (
  <Svg size={size}>
    <path d="M12 2.8l7.5 3v5.6c0 4.7-3.2 8.3-7.5 9.8-4.3-1.5-7.5-5.1-7.5-9.8V5.8l7.5-3z" stroke={color} strokeWidth={sw} strokeLinejoin="round" />
    <path d="M12 7.5l1.3 2.7 3 .4-2.2 2.1.5 3-2.6-1.4-2.6 1.4.5-3-2.2-2.1 3-.4L12 7.5z" fill={color} />
  </Svg>
);
export const TowerIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.7 }) => (
  <Svg size={size}>
    <path d="M12 9l-4.5 12M12 9l4.5 12M8.8 17.5h6.4M10 13.5h4" stroke={color} strokeWidth={sw} strokeLinecap="round" />
    <circle cx="12" cy="7.5" r="1.6" fill={color} />
    <path d="M8.3 4.2a5.2 5.2 0 000 6.6M15.7 4.2a5.2 5.2 0 010 6.6M5.6 2a8.6 8.6 0 000 11M18.4 2a8.6 8.6 0 010 11" stroke={color} strokeWidth={sw} strokeLinecap="round" />
  </Svg>
);
export const DbIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.7 }) => (
  <Svg size={size}>
    <ellipse cx="12" cy="5.5" rx="7.5" ry="2.8" stroke={color} strokeWidth={sw} />
    <path d="M4.5 5.5v13c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8v-13M4.5 12c0 1.5 3.4 2.8 7.5 2.8s7.5-1.3 7.5-2.8" stroke={color} strokeWidth={sw} />
  </Svg>
);
export const LaptopIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.7 }) => (
  <Svg size={size}>
    <rect x="4.5" y="5" width="15" height="10.5" rx="1.6" stroke={color} strokeWidth={sw} />
    <path d="M2.5 19h19" stroke={color} strokeWidth={sw} strokeLinecap="round" />
  </Svg>
);
export const BookmarkIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.8 }) => (
  <Svg size={size}>
    <path d="M6.5 3.5h11v17l-5.5-4-5.5 4v-17z" stroke={color} strokeWidth={sw} strokeLinejoin="round" />
  </Svg>
);
export const SendIcon: React.FC<IP> = ({ size = 60, color = "#fff", sw = 1.8 }) => (
  <Svg size={size}>
    <path d="M21 3L3 10.5l7.2 2.6L21 3zM21 3l-6.8 18-4-7.9" stroke={color} strokeWidth={sw} strokeLinejoin="round" />
  </Svg>
);

/** SIM card shape (chamfered corner) with contact chip. */
export const SimCard: React.FC<{ x: number; y: number; w?: number; tint?: string; opacity?: number; scale?: number; rot?: number; children?: React.ReactNode }> = ({
  x,
  y,
  w = 300,
  tint = "#1b1b20",
  opacity = 1,
  scale = 1,
  rot = 0,
  children,
}) => {
  const h = w * 1.3;
  const cut = w * 0.22;
  const clip = `polygon(0 0, ${w - cut}px 0, ${w}px ${cut}px, ${w}px ${h}px, 0 ${h}px)`;
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity, transform: `scale(${scale}) rotate(${rot}deg)`, filter: "drop-shadow(0 24px 40px rgba(0,0,0,0.6))" }}>
      <div style={{ position: "absolute", inset: 0, clipPath: clip, background: "rgba(255,255,255,0.22)" }} />
      <div style={{ position: "absolute", inset: 2.5, clipPath: `polygon(0 0, ${w - cut - 1}px 0, ${w - 5}px ${cut + 1}px, ${w - 5}px ${h - 5}px, 0 ${h - 5}px)`, background: `linear-gradient(160deg, ${tint} 0%, #0e0e11 100%)` }} />
      <div
        style={{
          position: "absolute",
          left: w * 0.24,
          top: h * 0.4,
          width: w * 0.52,
          height: w * 0.4,
          borderRadius: w * 0.06,
          background: "linear-gradient(135deg, #d8d8dc 0%, #8d8d94 100%)",
          boxShadow: "0 0 0 2px rgba(0,0,0,0.25) inset",
        }}
      >
        <svg width="100%" height="100%" viewBox="0 0 52 40" style={{ position: "absolute", inset: 0 }}>
          <path d="M0 13h17v14H0M52 13H35v14h17M17 0v40M35 0v40M17 20h18" stroke="rgba(40,40,46,0.55)" strokeWidth="1.6" fill="none" />
        </svg>
      </div>
      {children}
    </div>
  );
};
