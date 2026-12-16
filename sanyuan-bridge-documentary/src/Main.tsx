import React from "react";
import { AbsoluteFill, Audio, Freeze, OffthreadVideo, Sequence, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import { useFonts } from "./fonts";
import { CARDS } from "./data/cards";
import { Card } from "./components/Card";
import { MindsetCard } from "./components/MindsetCard";
import { Captions } from "./components/Captions";
import { Timeline } from "./components/Timeline";
import { Logo } from "./components/Logo";
import { RewindFX, rewindAmount } from "./components/RewindFX";
import { EDIT_FRAMES, SEGMENTS, TIMELAPSE_FROM, srcSec } from "./edl";

export type MainProps = { plate: string; sfx: boolean; labels?: "mindset" | "classic"; captions?: boolean };
const PLATE_FRAMES = EDIT_FRAMES;
// labels in edit time (cards.ts holds source times)
const EDIT_CARDS = CARDS.flatMap((c) => {
  const a = srcSec(c.in);
  const b = srcSec(c.out);
  return a === null || b === null ? [] : [{ ...c, in: a, out: b }];
});
// the original audio and SFX bed belong to the original timeline: play them only under the
// segments cut from it, each from its own source point (the re-cut shots get the new voiceover)
const ORIGINAL_SEGS = SEGMENTS.filter((s) => s.to < 1914);

// a short dip at the cut from the night pull-back into the timelapse
const CutDip: React.FC = () => {
  const frame = useCurrentFrame();
  const d = frame - TIMELAPSE_FROM;
  const a = d < 0 ? Math.max(0, 1 + d / 5) : Math.max(0, 1 - d / 9);
  if (a <= 0) return null;
  return <AbsoluteFill style={{ backgroundColor: "black", opacity: 0.9 * a }} />;
};

const Plate: React.FC<{ src: string }> = ({ src }) => {
  const frame = useCurrentFrame();
  const k = rewindAmount(frame);
  const jitter = k > 0 ? Math.sin(frame * 2.3) * 3 * k : 0;
  const video = <OffthreadVideo src={staticFile(src)} muted />;
  return (
    <AbsoluteFill
      style={{
        transform: `translateX(${jitter}px)`,
        filter: k > 0 ? `contrast(${1 + 0.12 * k}) saturate(${1 - 0.15 * k}) sepia(${0.12 * k})` : undefined,
      }}
    >
      {frame < PLATE_FRAMES ? video : <Freeze frame={PLATE_FRAMES - 1}>{video}</Freeze>}
    </AbsoluteFill>
  );
};

export const Main: React.FC<MainProps> = ({ plate, sfx, labels = "mindset", captions = false }) => {
  useFonts();
  const files = getStaticFiles();
  const hasSfx = sfx && files.some((f) => f.name === "audio/sfx_bed.wav");
  const hasTail = files.some((f) => f.name === "audio/timelapse_tail.wav");
  const hasRecut = files.some((f) => f.name === "audio/recut_sfx.wav");
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Plate src={plate} />
      <RewindFX />
      <CutDip />
      {EDIT_CARDS.map((c) => (
        labels === "mindset" ? <MindsetCard key={c.id} spec={c} /> : <Card key={c.id} spec={c} />
      ))}
      <Timeline />
      {/* subtitles off at the user's request (labels only); pass captions: true to bring them back */}
      {captions ? <Captions /> : null}
      <Logo />
      {/* original narration / music / SFX mix, unchanged, under the segments taken from it */}
      {ORIGINAL_SEGS.map((g) => (
        <Sequence key={g.name} from={g.out} durationInFrames={g.to - g.from + 1}>
          <Audio src={staticFile("audio/original_audio.wav")} trimBefore={g.from} />
          {hasSfx ? <Audio src={staticFile("audio/sfx_bed.wav")} trimBefore={g.from} volume={1} /> : null}
        </Sequence>
      ))}
      {hasRecut ? (
        <Sequence from={SEGMENTS[1].out} durationInFrames={SEGMENTS[2].out + (SEGMENTS[2].to - SEGMENTS[2].from + 1) - SEGMENTS[1].out}>
          <Audio src={staticFile("audio/recut_sfx.wav")} />
        </Sequence>
      ) : null}
      {/* the timelapse plays after the narration: its own sound, built from the same SFX set */}
      {hasTail ? (
        <Sequence from={TIMELAPSE_FROM}>
          <Audio src={staticFile("audio/timelapse_tail.wav")} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
