import React, { useEffect, useState } from "react";
import { AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { H, T, W, smooth } from "./timeline";
import { RailWorld } from "./world";
import { CutawayWorld, CUT_LEN } from "./cutaway";
import { CutawayOverlay, Disclaimer, Grade, MacroDOF, SideBufferCallout, TopTag } from "./overlays";
import { loadLocalFonts } from "./fonts";
import { X } from "./story";
import { EndCard, Flash, OutroCanvas, RewindOverlay, SplitCanvas, SplitOverlay, StoryCanvas, StoryOverlay } from "./storyUI";

// 3D render resolution relative to the 1080×1920 output (software WebGL is CPU-bound)
const DPR = Number(process.env.REMOTION_RB_DPR ?? 1);

/** cheap streak blur for the high-speed hook: a horizontally smeared copy over the frame edges */
export const SpeedBlur: React.FC<{ children: React.ReactNode; hold?: number; end?: number }> = ({ children, hold = 80, end = 110 }) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, hold, end], [1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      {children}
      <AbsoluteFill
        style={{
          backdropFilter: `blur(${(5 * k).toFixed(1)}px)`,
          WebkitMaskImage: "linear-gradient(180deg, transparent 0%, transparent 58%, black 80%), linear-gradient(90deg, black 0%, transparent 22%, transparent 78%, black 100%)",
          maskImage: "linear-gradient(180deg, transparent 0%, transparent 58%, black 80%), linear-gradient(90deg, black 0%, transparent 22%, transparent 78%, black 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

const World3D: React.FC<{ offset: number }> = ({ offset }) => {
  const f = useCurrentFrame() + offset;
  return (
    <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ antialias: true, preserveDrawingBuffer: true }} camera={{ fov: 40 }}>
      <RailWorld f={f} />
    </ThreeCanvas>
  );
};

const Cutaway3D: React.FC = () => {
  const lf = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #f6f3ec 0%, #e6e1d6 60%, #cfc8ba 100%)" }}>
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }} camera={{ fov: 34 }}>
        <CutawayWorld lf={lf} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** DOF strength over the macro sections of the continuous 3D shot */
const dofAt = (f: number) => {
  const inA = smooth((f - 120) / 30) * smooth((470 - f) / 25);
  const inF = smooth((f - 715) / 30);
  return Math.max(inA, inF) * (f < T.fEnd ? 1 : 0);
};

/** cut to the cutaway: push into the buffer head, flash, reveal */
const CutFlash: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8, 10, 22], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fbf8f2", opacity: o }} />;
};

/** DOF on the story's macro beats (X1, X3, start of X7) */
const StoryLenses: React.FC = () => {
  const f = useCurrentFrame();
  const a = f >= X.x1 && f < X.x2 ? smooth((f - X.x1) / 10) : 0;
  const b = f >= X.x3 && f < X.x4 ? 1 : 0;
  const c = f >= X.x7 && f < X.x7 + 120 ? smooth((X.x7 + 120 - f) / 40) : 0;
  return <MacroDOF amount={Math.max(a, b, c)} />;
};

const Lenses: React.FC = () => {
  const f = useCurrentFrame();
  return <MacroDOF amount={dofAt(f)} />;
};

export const RailBuffer: React.FC = () => {
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender("fonts for canvas textures"));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    loadLocalFonts()
      .then(() => document.fonts.ready)
      .then(() => {
        setReady(true);
        continueRender(handle);
      });
  }, [continueRender, handle]);
  if (!ready) return null;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* ---- NEW HOOK S1 with camera motion blur ---- */}
      <Sequence durationInFrames={110} name="S1 train at speed (motion blur)">
        <SpeedBlur>
          <World3D offset={0} />
        </SpeedBlur>
      </Sequence>
      {/* ---- S2 + reference A–F: one continuous camera move ---- */}
      <Sequence from={110} durationInFrames={T.fEnd - 110} name="S2 + A–F continuous 3D">
        <World3D offset={110} />
      </Sequence>
      <Lenses />
      <Sequence from={0} durationInFrames={T.fEnd} name="grade (exterior)">
        <Grade />
      </Sequence>
      <Sequence from={T.bEnd} durationInFrames={T.cEnd - T.bEnd} name="C Side Buffer callout">
        <SideBufferCallout />
      </Sequence>
      {/* ---- G: labelled cutaway ---- */}
      <Sequence from={T.fEnd} durationInFrames={CUT_LEN} name="G cutaway">
        <Cutaway3D />
        <Grade light />
        <CutawayOverlay />
      </Sequence>
      <Sequence from={T.fEnd - 10} durationInFrames={24} name="cut flash">
        <CutFlash />
      </Sequence>
      {/* ================= STORY EXTENSION (38.5 s → 1:20) ================= */}
      <Sequence from={X.x1} durationInFrames={X.x6 - X.x1} name="X1–X5 what if no buffers">
        <StoryCanvas />
      </Sequence>
      <Sequence from={X.x6} durationInFrames={X.x7 - X.x6} name="X6 split: without vs with">
        <SplitCanvas />
      </Sequence>
      <Sequence from={X.x7} durationInFrames={X.end - X.x7} name="X7 departure + end card">
        <OutroCanvas />
      </Sequence>
      <StoryLenses />
      <Sequence from={X.x1} durationInFrames={X.end - X.x1} name="grade (story)">
        <Grade />
      </Sequence>
      <Sequence from={X.x1} durationInFrames={X.x6 - X.x1} name="story titles + impact flashes">
        <StoryOverlay />
      </Sequence>
      <Sequence from={X.x5} durationInFrames={X.x6 - X.x5} name="rewind">
        <RewindOverlay />
      </Sequence>
      <Sequence from={X.x6} durationInFrames={X.x7 - X.x6} name="split labels">
        <SplitOverlay />
      </Sequence>
      <Sequence from={X.x7} durationInFrames={X.end - X.x7} name="end card">
        <EndCard />
      </Sequence>
      <Sequence from={X.x1 - 10} durationInFrames={22} name="flash back to the train">
        <Flash len={22} />
      </Sequence>
      <Sequence from={X.x6 - 6} durationInFrames={14} name="flash into split">
        <Flash len={14} color="#ffffff" />
      </Sequence>
      <Sequence from={X.x7 - 6} durationInFrames={14} name="flash out of split">
        <Flash len={14} color="#ffffff" />
      </Sequence>
      <TopTag />
      <Disclaimer />

      {/* ---- sound ---- */}
      <Sequence durationInFrames={170} name="pass-by clatter">
        <Html5Audio src={staticFile("railbuffer/train_passby_clatter.mp3")} trimBefore={36} volume={(f) => 0.85 * interpolate(f, [0, 6, 130, 170], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      <Sequence durationInFrames={T.fEnd + 30} name="train ambience">
        <Html5Audio
          src={staticFile("railbuffer/train_inside_ambience.mp3")}
          trimBefore={300}
          volume={(f) => interpolate(f, [0, 10, 140, 200, 440, 500, 625, 660, 820, 870], [0, 0.55, 0.5, 0.22, 0.22, 0.42, 0.42, 0.32, 0.25, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
      </Sequence>
      <Sequence from={X.x1} durationInFrames={X.x5 - X.x1} name="ambience: crash run">
        <Html5Audio
          src={staticFile("railbuffer/train_inside_ambience.mp3")}
          trimBefore={30 * 40}
          volume={(f) => interpolate(f, [0, 30, 115, 125, 170, 230, 240, 500, 530], [0, 0.2, 0.2, 0.45, 0.45, 0.12, 0.12, 0.25, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
      </Sequence>
      <Sequence from={X.x6} durationInFrames={X.x7 - X.x6} name="ambience: split">
        <Html5Audio src={staticFile("railbuffer/train_inside_ambience.mp3")} trimBefore={30 * 60} volume={(f) => interpolate(f, [0, 10, 75, 140, 290, 310], [0, 0.4, 0.4, 0.15, 0.15, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      <Sequence from={X.x7} durationInFrames={X.end - X.x7} name="ambience: departure">
        <Html5Audio src={staticFile("railbuffer/train_inside_ambience.mp3")} trimBefore={30 * 75} volume={(f) => interpolate(f, [0, 60, 200, 300, 345], [0, 0.2, 0.5, 0.3, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      <Sequence from={X.x7 + 150} durationInFrames={200} name="departure horn/bell tail">
        <Html5Audio src={staticFile("railbuffer/train_passby_clatter.mp3")} trimBefore={226} volume={(f) => 0.6 * interpolate(f, [0, 4, 140, 190], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      </Sequence>
      <Html5Audio src={staticFile("railbuffer/sfx.wav")} volume={0.9} />
    </AbsoluteFill>
  );
};
