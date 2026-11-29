/**
 * 85 s cut: the v2 film rendered on a warped timeline. Each output frame shows the
 * film at a fractional source time, so slowed-down sections get real in-between
 * animation (not repeated frames). Captions follow the voiceover phrases.
 */
import React from "react";
import { AbsoluteFill, Freeze, useCurrentFrame } from "remotion";
import { COL, Cat, SANS } from "../sms/theme";
import { Film2 } from "../sms2/Film2";
import TL from "./timeline.json";

type Cap = { s: number; e: number; words: string[] };
export const CAPS = TL.captions as Cap[];
const A = TL.anchors as [number, number][];

/** new-timeline seconds -> original film seconds */
export const toOrig = (t: number) => {
  if (t <= A[0][1]) return A[0][0];
  for (let i = 1; i < A.length; i++) {
    if (t <= A[i][1]) {
      const [o0, n0] = A[i - 1];
      const [o1, n1] = A[i];
      return o0 + ((t - n0) / (n1 - n0)) * (o1 - o0);
    }
  }
  return A[A.length - 1][0];
};

export const letterColor = (w: string) => {
  const bare = w.replace(/[,.?!]/g, "");
  return bare.length === 1 && "GPST".includes(bare) ? COL[bare as Cat] : null;
};

export const VoCaptions: React.FC<{ t: number }> = ({ t }) => {
  const c = CAPS.find((k) => t >= k.s && t < k.e);
  if (!c) return null;
  const total = c.words.reduce((a, w) => a + w.length + 1, 0);
  const span = Math.max(0.2, c.e - c.s);
  let acc = 0;
  const op = Math.min(1, (t - c.s) / 0.1);
  return (
    <div style={{ position: "absolute", top: 1462, left: 50, width: 980, textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 60, lineHeight: 1.25, opacity: op, transform: `translateY(${(1 - op) * 8}px)` }}>
      {c.words.map((w, i) => {
        const ws = c.s + (acc / total) * span * 0.92;
        acc += w.length + 1;
        const lc = letterColor(w);
        return (
          <span key={i} style={{ color: lc ?? (t >= ws ? "#FFFFFF" : "rgba(255,255,255,0.55)"), fontWeight: lc ? 900 : 700, textShadow: "0 2px 4px rgba(0,0,0,.9), 0 0 18px rgba(0,0,0,.85)" + (lc ? `, 0 0 20px ${lc}` : "") }}>
            {w}
            {i < c.words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </div>
  );
};

export const Warp85: React.FC<{ captions?: boolean }> = ({ captions = true }) => {
  const t = useCurrentFrame() / 30;
  const src = Math.min(toOrig(t) * 30, 2371);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <Freeze frame={src}>
        <Film2 captions={false} />
      </Freeze>
      {captions && <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0) 9%, rgba(0,0,0,0.72) 14.5%, rgba(0,0,0,0.72) 25%, rgba(0,0,0,0) 30.5%)" }} />}
      {captions && <VoCaptions t={t} />}
    </AbsoluteFill>
  );
};
