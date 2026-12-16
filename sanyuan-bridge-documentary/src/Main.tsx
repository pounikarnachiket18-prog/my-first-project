import React from "react";
import { AbsoluteFill, Audio, Freeze, OffthreadVideo, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import { useFonts } from "./fonts";
import { CARDS } from "./data/cards";
import { Card } from "./components/Card";
import { MindsetCard } from "./components/MindsetCard";
import { Captions } from "./components/Captions";
import { Timeline } from "./components/Timeline";
import { Logo } from "./components/Logo";
import { RewindFX, rewindAmount } from "./components/RewindFX";
import { EDIT_FRAMES, TIMELAPSE_FROM, srcSec } from "./edl";

export type MainProps = { plate: string; sfx: boolean; labels?: "mindset" | "classic"; captions?: boolean };
const PLATE_FRAMES = EDIT_FRAMES;
// labels in edit time (cards.ts holds source times)
const EDIT_CARDS = CARDS.flatMap((c) => {
  const a = srcSec(c.in);
  const b = srcSec(c.out);
  return a === null || b === null ? [] : [{ ...c, in: a, out: b }];
});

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
  const hasSfx = sfx && files.some((f) => f.name === "audio/sfx_edit.wav");
  const hasVo = files.some((f) => f.name === "audio/vo_hindi.mp3");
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
      {/* the user's Hindi voiceover (the edit is retimed to it) over the SFX beds, retimed with the
          picture (tools/make_edit_sfx.py). The original English mix is no longer used. */}
      {hasVo ? <Audio src={staticFile("audio/vo_hindi.mp3")} /> : null}
      {hasSfx ? <Audio src={staticFile("audio/sfx_edit.wav")} /> : null}
    </AbsoluteFill>
  );
};
