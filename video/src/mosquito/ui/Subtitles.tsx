/**
 * Burned-in subtitles in streaming-docuseries style: the Hindi/Hinglish line
 * as spoken, with a smaller English translation beneath. Timed in VIDEO
 * seconds to the recorded narration (timeline.json → subtitles).
 */
import React from "react";
import { useCurrentFrame } from "remotion";
import TIMELINE from "../config/timeline.json";
import { FPS, smoothstep } from "../core/anim";
import { FONT, SAFE } from "./Typography";

type Sub = { start: number; end: number; hi: string; en: string };
const SUBS: Sub[] = (TIMELINE as any).subtitles ?? [];

/** Render "CO₂" with a real subscript inside subtitle text. */
const withCO2 = (s: string) =>
  s.split("CO₂").flatMap((part, i) => (i === 0 ? [part] : [<span key={i}>CO<span style={{ fontSize: "0.62em", verticalAlign: "-0.25em" }}>2</span></span>, part]));

export const Subtitles: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const cur = SUBS.find((s) => t >= s.start - 0.05 && t <= s.end + 0.12);
  if (!cur) return null;
  const a = smoothstep(cur.start - 0.05, cur.start + 0.08, t) * (1 - smoothstep(cur.end, cur.end + 0.12, t));
  const shadow = "0 2px 4px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.75)";
  return (
    <div style={{ position: "absolute", left: SAFE.left - 20, right: 1080 - SAFE.right - 20, top: 1352, textAlign: "center", opacity: a }}>
      <div style={{ fontFamily: `${FONT.deva}, ${FONT.sans}`, fontWeight: 700, fontSize: 44, lineHeight: 1.28, color: "#ffffff", textShadow: shadow }}>{withCO2(cur.hi)}</div>
      {cur.en ? (
        <div style={{ fontFamily: FONT.sans, fontWeight: 500, fontSize: 29, lineHeight: 1.25, color: "rgba(235,235,235,0.88)", marginTop: 6, textShadow: shadow }}>{withCO2(cur.en)}</div>
      ) : null}
    </div>
  );
};
