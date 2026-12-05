import React, { useEffect, useState } from "react";
import { AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { H, T, W, smooth } from "./timeline";
import { RailWorld } from "./world";
import { CutawayWorld, CUT_LEN } from "./cutaway";
import { CutawayOverlay, Disclaimer, Grade, MacroDOF, SideBufferCallout, TopTag } from "./overlays";
import { loadLocalFonts } from "./fonts";

// 3D render resolution relative to the 1080×1920 output (software WebGL is CPU-bound)
const DPR = Number(process.env.REMOTION_RB_DPR ?? 1);

/** cheap streak blur for the high-speed hook: a horizontally smeared copy over the frame edges */
const SpeedBlur: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, 80, 110], [1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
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
      <Html5Audio src={staticFile("railbuffer/sfx.wav")} volume={0.9} />
    </AbsoluteFill>
  );
};
