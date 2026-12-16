import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONT } from "../fonts";
import captions from "../data/captions.json";

type Word = { w: string; t: number };
type Group = { start: number; end: number; text: string; words: Word[] };
const GROUPS = captions as Group[];
const YELLOW = "#E5D056";

// Reference style: 1-3 heavy uppercase words, white with a thick black outline, the word being
// spoken in yellow; centred at y ~ 925 px.
export const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const g = GROUPS.find((c) => t >= c.start && t < c.end);
  if (!g) return null;
  let active = -1;
  g.words.forEach((w, i) => {
    if (t >= w.t) active = i;
  });
  const local = frame - Math.round(g.start * 30);
  const pop = interpolate(local, [0, 3], [1.05, 1], { extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        left: 30,
        right: 30,
        top: 925,
        transform: `translateY(-50%) scale(${pop})`,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: 46,
        lineHeight: 1.1,
        letterSpacing: 0.5,
      }}
    >
      {g.words.map((w, i) => (
        <span
          key={i}
          style={{
            color: i === active ? YELLOW : "#FFFFFF",
            WebkitTextStroke: "9px #000",
            paintOrder: "stroke fill",
            textShadow: "0 3px 6px rgba(0,0,0,0.55)",
            marginRight: i < g.words.length - 1 ? 13 : 0,
            display: "inline-block",
          }}
        >
          {w.w}
        </span>
      ))}
    </div>
  );
};
