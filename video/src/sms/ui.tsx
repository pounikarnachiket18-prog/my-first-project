import React from "react";
import { interpolate, spring, useVideoConfig } from "remotion";
import { COL, Cat, DISPLAY, MONO, SANS } from "./theme";

export const catOf = (sender: string): Cat | null => {
  const l = sender.trim().slice(-1) as Cat;
  return "GPST".includes(l) && sender.includes("-") ? l : null;
};

// Generic messages-app icon (not any real brand).
export const AppIcon: React.FC<{ size?: number }> = ({ size = 84 }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size / 2,
      flexShrink: 0,
      background: "linear-gradient(160deg,#5AA9FF 0%,#2563EB 100%)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      boxShadow: "inset 0 2px 0 rgba(255,255,255,.35), 0 4px 12px rgba(0,0,0,.4)",
    }}
  >
    <svg width={size * 0.52} height={size * 0.52} viewBox="0 0 24 24">
      <path
        d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"
        fill="white"
      />
    </svg>
  </div>
);

// Sender ID in mono so every character has a predictable width (0.6em).
export const SenderId: React.FC<{
  id: string;
  size: number;
  glow?: number; // 0..1 suffix glow
  dim?: number; // opacity of the part before the suffix
  colorOverride?: string;
}> = ({ id, size, glow = 0, dim = 1, colorOverride }) => {
  const cat = catOf(id);
  const head = cat ? id.slice(0, -1) : id;
  const c = colorOverride ?? (cat ? COL[cat] : COL.text);
  return (
    <span style={{ fontFamily: MONO, fontSize: size, fontWeight: 700, whiteSpace: "nowrap", letterSpacing: 0 }}>
      <span style={{ color: COL.text, opacity: dim }}>{head}</span>
      {cat && (
        <span
          style={{
            color: glow > 0 ? c : COL.text,
            textShadow: glow > 0 ? `0 0 ${10 + 30 * glow}px ${c}, 0 0 ${4 * glow}px ${c}` : undefined,
          }}
        >
          {cat}
        </span>
      )}
    </span>
  );
};

export const CARD = { pad: 30, icon: 80, gap: 24, sender: 34 };

// Notification-style SMS card. Suffix position (for rings/callouts):
// x = pad + icon + gap + (index + 0.5) * 0.6 * sender, y ≈ pad + 0.62 * sender
export const SmsCard: React.FC<{
  sender: string;
  body: React.ReactNode;
  time?: string;
  width?: number;
  glow?: number;
  dim?: number;
  border?: string;
  bodySize?: number;
}> = ({ sender, body, time = "now", width = 920, glow = 1, dim = 1, border, bodySize = 31 }) => (
  <div
    style={{
      width,
      boxSizing: "border-box",
      borderRadius: 38,
      background: COL.card,
      border: border ?? "1px solid rgba(255,255,255,0.09)",
      boxShadow: "0 30px 80px rgba(0,0,0,.6), inset 0 1px 0 rgba(255,255,255,.08)",
      padding: CARD.pad,
      display: "flex",
      gap: CARD.gap,
      alignItems: "flex-start",
    }}
  >
    <AppIcon size={CARD.icon} />
    <div style={{ flex: 1, minWidth: 0 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
        <SenderId id={sender} size={CARD.sender} glow={glow} dim={dim} />
        <span style={{ fontFamily: SANS, fontSize: 24, color: COL.sub }}>{time}</span>
      </div>
      <div style={{ fontFamily: SANS, fontSize: bodySize, lineHeight: 1.35, color: "#D7DBE3", marginTop: 8 }}>
        {body}
      </div>
    </div>
  </div>
);

export const suffixPos = (sender: string, size = CARD.sender) => ({
  x: CARD.pad + CARD.icon + CARD.gap + (sender.length - 0.5) * 0.6 * size,
  y: CARD.pad + 0.62 * size,
});

// Glass key with a letter.
export const LetterTile: React.FC<{ letter: string; color: string; size?: number; glow?: number }> = ({
  letter,
  color,
  size = 200,
  glow = 0.6,
}) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size * 0.24,
      position: "relative",
      background: `linear-gradient(150deg, ${color}55 0%, ${color}22 45%, #0B0E16 100%)`,
      border: `2px solid ${color}AA`,
      boxShadow: `inset 0 3px 0 rgba(255,255,255,.35), inset 0 -14px 40px rgba(0,0,0,.55), 0 30px 60px rgba(0,0,0,.7), 0 0 ${
        20 + 90 * glow
      }px ${color}${Math.round(40 + 140 * glow).toString(16).padStart(2, "0")}`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      overflow: "hidden",
    }}
  >
    <div
      style={{
        position: "absolute",
        left: "-20%",
        top: "-55%",
        width: "140%",
        height: "90%",
        borderRadius: "50%",
        background: "radial-gradient(ellipse at center, rgba(255,255,255,.28), rgba(255,255,255,0) 70%)",
      }}
    />
    <span
      style={{
        fontFamily: DISPLAY,
        fontWeight: 900,
        fontSize: size * 0.64,
        color: "white",
        lineHeight: 1,
        textShadow: `0 0 ${18 + 30 * glow}px ${color}, 0 4px 10px rgba(0,0,0,.5)`,
        position: "relative",
      }}
    >
      {letter}
    </span>
  </div>
);

// Chapter title: "CATEGORY 01" + tile + big word.
export const ChapterTitle: React.FC<{ f: number; num: string; cat: Cat; word: string; tile?: number }> = ({
  f,
  num,
  cat,
  word,
  tile = 210,
}) => {
  const { fps } = useVideoConfig();
  const s = spring({ frame: f, fps, config: { damping: 13, stiffness: 160 } });
  const w = interpolate(f, [8, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const c = COL[cat];
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
      <div
        style={{
          fontFamily: MONO,
          fontSize: 28,
          letterSpacing: "0.45em",
          color: c,
          opacity: interpolate(f, [0, 10], [0, 1], { extrapolateRight: "clamp" }),
        }}
      >
        CATEGORY {num}
      </div>
      <div style={{ transform: `scale(${0.4 + 0.6 * s}) translateY(${(1 - s) * 60}px)`, opacity: Math.min(1, s * 1.5) }}>
        <LetterTile letter={cat} color={c} size={tile} glow={0.9} />
      </div>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 900,
          fontSize: word.length > 11 ? 92 : 110,
          letterSpacing: `${0.02 + 0.06 * (1 - w)}em`,
          color: "white",
          opacity: w,
          textShadow: `0 0 40px ${c}88, 0 6px 20px rgba(0,0,0,.8)`,
          transform: `translateY(${(1 - w) * 20}px)`,
        }}
      >
        {word}
      </div>
    </div>
  );
};

// Rubber-stamp style warning.
export const Stamp: React.FC<{ f: number; text: string; color?: string; rot?: number }> = ({
  f,
  text,
  color = COL.red,
  rot = -8,
}) => {
  const { fps } = useVideoConfig();
  if (f < 0) return null;
  const s = spring({ frame: f, fps, config: { damping: 12, stiffness: 260 } });
  const scale = interpolate(s, [0, 1], [2.4, 1]);
  return (
    <div
      style={{
        transform: `rotate(${rot}deg) scale(${scale})`,
        opacity: Math.min(1, f / 3),
        border: `7px solid ${color}`,
        borderRadius: 18,
        padding: "14px 30px",
        fontFamily: DISPLAY,
        fontWeight: 900,
        fontSize: 50,
        letterSpacing: "0.04em",
        color,
        background: "rgba(10,0,0,.55)",
        boxShadow: `0 0 40px ${color}66`,
        whiteSpace: "nowrap",
      }}
    >
      {text}
    </div>
  );
};

export const fade = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
