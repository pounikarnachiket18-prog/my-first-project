import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { SEG } from "../sms/theme";
import { Captions } from "./Captions2";
import { CtaScene2, RecapScene2, WarningScene2 } from "./finale";
import { GScene2, PScene2, TScene2 } from "./chapters";
import { SScene3 } from "./service";
import { AnatomyScene2, LettersScene } from "./letters";
import { HookScene2, InboxScene2, LiftCard } from "./opening";
import C from "./cues.json";
import { BrandBug, OUTRO_LEN, OUTRO_START, Outro } from "./brand";

const S = (k: keyof typeof SEG) => ({ from: SEG[k][0], durationInFrames: SEG[k][1] - SEG[k][0] });

// Scenes hand off through objects (card lift-off, letters lifting out, keycap dive,
// card rush, tilt-down, whip-pan, power-down), so no generic cross-fades here.
export const Film2: React.FC<{ captions?: boolean }> = ({ captions = true }) => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence {...S("hook")}>
      <HookScene2 />
    </Sequence>
    <Sequence from={C.inbox.start} durationInFrames={SEG.inbox[1] - C.inbox.start}>
      <InboxScene2 />
    </Sequence>
    <Sequence from={C.hook.lift} durationInFrames={156 - C.hook.lift}>
      <LiftCard />
    </Sequence>
    <Sequence from={SEG.tiles[0]} durationInFrames={SEG.question[1] - SEG.tiles[0]}>
      <LettersScene />
    </Sequence>
    <Sequence {...S("anatomy")}>
      <AnatomyScene2 />
    </Sequence>
    <Sequence {...S("G")}>
      <GScene2 />
    </Sequence>
    <Sequence {...S("P")}>
      <PScene2 />
    </Sequence>
    <Sequence {...S("S")}>
      <SScene3 />
    </Sequence>
    <Sequence {...S("T")}>
      <TScene2 />
    </Sequence>
    <Sequence {...S("recap")}>
      <RecapScene2 />
    </Sequence>
    <Sequence {...S("warning")}>
      <WarningScene2 />
    </Sequence>
    <Sequence {...S("cta")}>
      <CtaScene2 />
    </Sequence>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none" }} />
    {captions && <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0) 9%, rgba(0,0,0,0.72) 14.5%, rgba(0,0,0,0.72) 25%, rgba(0,0,0,0) 30.5%)", pointerEvents: "none" }} />}
    {captions && <Captions />}
    {/* branded outro: red ribbons resolve into the logo + follow/subscribe */}
    <Sequence from={OUTRO_START} durationInFrames={OUTRO_LEN}>
      <Outro />
    </Sequence>
    <BrandBug />
  </AbsoluteFill>
);
