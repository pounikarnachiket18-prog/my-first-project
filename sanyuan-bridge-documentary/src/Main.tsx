import React from "react";
import { AbsoluteFill, Audio, Freeze, OffthreadVideo, Sequence, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import { useFonts } from "./fonts";
import { CARDS } from "./data/cards";
import { Card } from "./components/Card";
import { Captions } from "./components/Captions";
import { Timeline } from "./components/Timeline";
import { Logo } from "./components/Logo";
import { RewindFX, rewindAmount } from "./components/RewindFX";

export type MainProps = { plate: string; sfx: boolean };
const PLATE_FRAMES = 1914;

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

export const Main: React.FC<MainProps> = ({ plate, sfx }) => {
  useFonts();
  const hasSfx = sfx && getStaticFiles().some((f) => f.name === "audio/sfx_bed.wav");
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Plate src={plate} />
      <RewindFX />
      {CARDS.map((c) => (
        <Card key={c.id} spec={c} />
      ))}
      <Timeline />
      <Captions />
      <Logo />
      {/* original narration / music / SFX mix, unchanged */}
      <Audio src={staticFile("audio/original_audio.wav")} />
      {hasSfx ? (
        <Sequence from={0}>
          <Audio src={staticFile("audio/sfx_bed.wav")} volume={1} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
