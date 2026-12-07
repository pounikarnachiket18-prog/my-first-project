import React from "react";
import { AbsoluteFill, Sequence, Audio, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import { FrameSeq, Grade, Logo, Callout, TitleChip, Pulse, Note, DemoTag } from "../components/Overlays";
import { SectionCount, Evaluator } from "../components/Counting";
import { loadFonts, clamp01 } from "../theme";
import sh01 from "../../public/data/sh01.json";
import sh02 from "../../public/data/sh02.json";
import sh03 from "../../public/data/sh03.json";
import sh04 from "../../public/data/sh04.json";
import sh05 from "../../public/data/sh05.json";

type A3 = [number, number, number];
const at = (track: number[][], f: number) => track[Math.max(0, Math.min(track.length - 1, f))] as A3;

// Edit decision list (absolute frames @30 fps). See documentation/storyboard.md.
export const EDL = {
  sh01: [0, 300], sh02: [300, 60], sh03: [360, 120], sh04: [480, 150], sh05: [630, 270],
  hudA: [900, 150], sh06g: [1050, 60], hudB: [1110, 90], sh06r: [1200, 60], sh07: [1260, 150], sh08: [1410, 210],
} as const;
export const TOTAL = 1620;

const Fade: React.FC<{ n: number; children: React.ReactNode }> = ({ n, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: clamp01(f / n) }}>{children}</AbsoluteFill>;
};

/** Shot = rendered frames, optionally overlapping the previous shot for a crossfade of `xf` frames. */
let STEP = 1;
const Shot: React.FC<{ id: keyof typeof EDL; dir: string; xf?: number; children?: React.ReactNode }> = ({ id, dir, xf = 0, children }) => {
  const [from, dur] = EDL[id];
  return (
    <Sequence from={from - xf} durationInFrames={dur + xf} name={id}>
      <Fade n={Math.max(1, xf)}>
        <FrameSeq dir={dir} shot={id} frames={dur} offset={-xf} step={STEP} />
      </Fade>
      <Sequence from={xf}>{children}</Sequence>
    </Sequence>
  );
};

const Anchored: React.FC<{ track: number[][]; render: (a: A3) => React.ReactNode }> = ({ track, render }) => {
  const f = useCurrentFrame();
  return <>{render(at(track, f))}</>;
};

export const AxleCounter: React.FC<{ frames?: string; step?: number }> = ({ frames = "renders", step = 1 }) => {
  loadFonts();
  STEP = step;
  const hasVO = getStaticFiles().some((s) => s.name === "audio/vo.mp3");
  const dir = frames;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* 01 — introducing the equipment + train passing */}
      <Shot id="sh01" dir={dir}>
        <Anchored
          track={sh01.anchors.cabinet}
          render={(a) => (
            <Callout anchor={a} title="TRACKSIDE ELECTRONIC UNIT" sub="Part of the axle-counter system" start={24} end={160} dy={-330} dx={40} />
          )}
        />
      </Shot>
      <Sequence from={262} durationInFrames={92}>
        <TitleChip text="Axle Counter System" start={0} end={92} top={760} />
      </Sequence>
      {/* 02 — cable from the cabinet to the rail */}
      <Shot id="sh02" dir={dir}>
        <Anchored
          track={sh02.anchors.cable}
          render={(a) => <Callout anchor={a} title="CABLE TO THE RAIL" sub="Links the trackside unit to the axle detector" start={2} end={60} dy={-420} dx={-60} />}
        />
      </Shot>
      {/* 03 — rail-mounted detector, wheels rolling over */}
      <Shot id="sh03" dir={dir}>
        <Anchored
          track={sh03.anchors.detector}
          render={(a) => (
            <Callout anchor={a} title="AXLE DETECTOR" sub="Clamped to the rail · senses every passing wheel" start={8} end={118} dy={-520} dx={-80} />
          )}
        />
      </Shot>
      {/* 04 — tracking the bogie, speed ramp, detection */}
      <Shot id="sh04" dir={dir}>
        <Anchored track={sh04.anchors.detector} render={(a) => <Pulse anchor={a} at={sh04.detect_frame - 1} />} />
        <Anchored
          track={sh04.anchors.detector}
          render={(a) => <Callout anchor={a} title="AXLE DETECTED  +1" sub="Each wheelset is registered once" start={sh04.detect_frame + 2} end={150} dy={-470} dx={-40} />}
        />
        <Note text="SLOW MOTION" start={70} end={140} top={1650} />
      </Shot>
      {/* 05 — monitored section, entry/exit counting */}
      <Shot id="sh05" dir={dir}>
        <SectionCount A={sh05.anchors.A as A3[]} B={sh05.anchors.B as A3[]} counts={sh05.counts} total={sh05.total_axles} />
        <DemoTag text="SIMPLIFIED VISUALISATION" top={1720} />
      </Shot>
      {/* 06 — safety logic */}
      <Sequence from={EDL.hudA[0]} durationInFrames={EDL.hudA[1]} name="hudA">
        <Evaluator inTarget={48} outTarget={48} dur={EDL.hudA[1]} />
        <DemoTag />
      </Sequence>
      <Shot id="sh06g" dir={dir}>
        <Note text="Signal aspects are set by the interlocking, which uses this track-occupancy information" start={4} end={60} top={1500} />
      </Shot>
      <Sequence from={EDL.hudB[0]} durationInFrames={EDL.hudB[1]} name="hudB">
        <Evaluator inTarget={48} outTarget={47} dur={EDL.hudB[1]} />
        <DemoTag />
      </Sequence>
      <Shot id="sh06r" dir={dir}>
        <Note text="Section not clear → the interlocking keeps the signal at danger" start={4} end={60} top={1500} />
      </Shot>
      {/* 07 — passenger, 08 — aerial */}
      <Shot id="sh07" dir={dir} />
      <Shot id="sh08" dir={dir} xf={12} />
      <Grade />
      <Logo />
      {/* audio */}
      <Audio src={staticFile("audio/music.wav")} volume={hasVO ? 0.55 : 0.9} />
      <Audio src={staticFile("audio/sfx.wav")} volume={1} />
      {hasVO ? <Audio src={staticFile("audio/vo.mp3")} volume={1} /> : null}
    </AbsoluteFill>
  );
};
