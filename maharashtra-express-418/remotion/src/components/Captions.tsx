import React from "react";
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";
import {FONT} from "../fonts";
import {SCHEDULE, wordTimes} from "../data/timing";

const YELLOW = "#FFD21F";
const clean = (w: string) => w.replace(/[…।?,—.!]/g, "");

// Hindi narration: word-by-word, in phrases of up to four words (a phrase also ends at punctuation).
const phrases = (ws: ReturnType<typeof wordTimes>) => {
  const out: typeof ws[] = [];
  let cur: typeof ws = [];
  for (const w of ws) {
    cur.push(w);
    if (cur.length >= 4 || /[…।?,—.!]$/.test(w.word)) { out.push(cur); cur = []; }
  }
  if (cur.length) out.push(cur);
  return out;
};

const PLANNED = SCHEDULE.filter((b) => b.lang === "hi" && b.id !== "N23")   // N23 is the end title itself
.map((b) => ({b, ph: phrases(wordTimes(b))}));

export const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  for (const {b, ph} of PLANNED) {
    if (t < b.start || t > b.start + b.dur + 0.35) continue;
    const cur = ph.find((p, i) => t < (ph[i + 1]?.[0].start ?? Infinity)) ?? ph[ph.length - 1];
    const tail = b.start + b.dur + 0.35;
    const out = interpolate(t, [tail - 0.25, tail], [1, 0], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
    return (
      <AbsoluteFill style={{justifyContent: "flex-end", alignItems: "center", paddingBottom: 420, opacity: out}}>
        <div style={{display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 22px", maxWidth: 900,
          fontFamily: FONT, fontWeight: 800, fontSize: 82, lineHeight: 1.25, textAlign: "center"}}>
          {cur.map((w) => {
            if (t < w.start) return null;
            const k = spring({frame: Math.round((t - w.start) * fps), fps, config: {damping: 14, stiffness: 220}});
            const key = (b.key || []).some((x) => clean(w.word).startsWith(x));
            return (
              <span key={w.start} style={{
                color: key ? YELLOW : "#fff", display: "inline-block",
                transform: `scale(${0.82 + 0.18 * k}) translateY(${(1 - k) * 18}px)`, opacity: k,
                textShadow: "0 4px 18px rgba(0,0,0,0.85), 0 0 3px rgba(0,0,0,0.9)",
                WebkitTextStroke: "2px rgba(0,0,0,0.55)", paintOrder: "stroke fill",
              }}>{w.word}</span>
            );
          })}
        </div>
      </AbsoluteFill>
    );
  }
  return null;
};

// Marathi dialogue: the line itself as a subtitle, one sentence at a time.
const sentences = (text: string) => text.match(/[^.?!]+[.?!…]*\s*/g)?.map((s) => s.trim()).filter(Boolean) ?? [text];

export const Subtitles: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  for (const b of SCHEDULE) {
    if (b.lang !== "mr" || t < b.start - 0.1 || t > b.start + b.dur + 0.4) continue;
    const ss = b.text.length > 46 ? sentences(b.text) : [b.text];
    const tot = ss.reduce((a, s) => a + s.length, 0);
    let s0 = b.start, line = ss[0];
    for (const s of ss) { const d = (s.length / tot) * b.dur; if (t >= s0) line = s; s0 += d; }
    const op = interpolate(t, [b.start - 0.1, b.start + 0.15, b.start + b.dur + 0.2, b.start + b.dur + 0.4], [0, 1, 1, 0],
      {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
    return (
      <AbsoluteFill style={{justifyContent: "flex-end", alignItems: "center", paddingBottom: 380, opacity: op}}>
        <div style={{maxWidth: 900, padding: "14px 30px", borderRadius: 14, background: "rgba(0,0,0,0.42)",
          fontFamily: FONT, fontWeight: 500, fontSize: 52, lineHeight: 1.35, color: "#fff", textAlign: "center",
          textShadow: "0 2px 10px rgba(0,0,0,0.8)"}}>{line}</div>
      </AbsoluteFill>
    );
  }
  return null;
};
