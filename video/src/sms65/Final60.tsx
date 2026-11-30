import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { COL, Cat, SANS } from "../sms/theme";
import TL from "./timeline.json";

type Cap = { s: number; e: number; words: string[] };
const CAPS = TL.captions as Cap[];

const letterColor = (w: string) => {
  const bare = w.replace(/[,.?!]/g, "");
  return bare.length === 1 && "GPST".includes(bare) ? COL[bare as Cat] : null;
};

/** Captions timed to the real voiceover phrases; current word lights up as it is spoken. */
const VoCaptions: React.FC = () => {
  const t = useCurrentFrame() / 30;
  const c = CAPS.find((k) => t >= k.s && t < k.e);
  if (!c) return null;
  const total = c.words.reduce((a, w) => a + w.length + 1, 0);
  const span = Math.max(0.2, Math.min(c.e, c.s + (c.e - c.s)) - c.s);
  let acc = 0;
  const op = Math.min(1, (t - c.s) / 0.1);
  return (
    <div style={{ position: "absolute", top: 1462, left: 50, width: 980, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 60, lineHeight: 1.25, opacity: op, transform: `translateY(${(1 - op) * 8}px)` }}>
      {c.words.map((w, i) => {
        const ws = c.s + (acc / total) * span * 0.92;
        acc += w.length + 1;
        const lc = letterColor(w);
        const on = t >= ws;
        return (
          <span key={i} style={{ color: lc ?? (on ? "#FFFFFF" : "rgba(255,255,255,0.55)"), fontWeight: lc ? 900 : 700, textShadow: "0 2px 4px rgba(0,0,0,.9), 0 0 18px rgba(0,0,0,.85)" + (lc ? `, 0 0 20px ${lc}` : "") }}>
            {w}
            {i < c.words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </div>
  );
};

export const Final60: React.FC = () => (
  <AbsoluteFill style={{ background: "black" }}>
    <OffthreadVideo src={staticFile("render/sms65_nocap.mp4")} muted />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0) 9%, rgba(0,0,0,0.72) 14.5%, rgba(0,0,0,0.72) 25%, rgba(0,0,0,0) 30.5%)" }} />
    <VoCaptions />
  </AbsoluteFill>
);
