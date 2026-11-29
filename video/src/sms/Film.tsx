import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from "remotion";
import { Captions } from "./Captions";
import { AnatomyScene, HookScene, InboxScene, TilesScene } from "./scenes1";
import { CtaScene, GScene, PScene, RecapScene, SScene, TScene, WarningScene } from "./scenes2";
import { SEG } from "./theme";

// Short dip-in so hard cuts feel like an edit, not a glitch.
const In: React.FC<{ children: React.ReactNode; d?: number }> = ({ children, d = 5 }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(f, [0, d], [0, 1], { extrapolateRight: "clamp" }) }}>{children}</AbsoluteFill>;
};

const S = (k: keyof typeof SEG) => ({ from: SEG[k][0], durationInFrames: SEG[k][1] - SEG[k][0] });

export const Film: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence {...S("hook")}><HookScene /></Sequence>
    <Sequence from={140} durationInFrames={310}><InboxScene /></Sequence>
    <Sequence from={SEG.tiles[0]} durationInFrames={SEG.question[1] - SEG.tiles[0]}><In><TilesScene /></In></Sequence>
    <Sequence {...S("anatomy")}><In><AnatomyScene /></In></Sequence>
    <Sequence {...S("G")}><In d={3}><GScene /></In></Sequence>
    <Sequence {...S("P")}><In d={3}><PScene /></In></Sequence>
    <Sequence {...S("S")}><In><SScene /></In></Sequence>
    <Sequence {...S("T")}><In d={3}><TScene /></In></Sequence>
    <Sequence {...S("recap")}><In><RecapScene /></In></Sequence>
    <Sequence {...S("warning")}><In d={2}><WarningScene /></In></Sequence>
    <Sequence {...S("cta")}><In d={10}><CtaScene /></In></Sequence>
    {/* cinematic vignette */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none" }} />
    {/* shade so captions stay readable over any shot */}
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0) 10%, rgba(0,0,0,0.7) 15.5%, rgba(0,0,0,0.7) 25.5%, rgba(0,0,0,0) 31%)", pointerEvents: "none" }} />
    <Captions />
  </AbsoluteFill>
);
