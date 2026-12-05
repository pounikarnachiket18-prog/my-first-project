// 40-second premium cut of the side-buffer explainer (1080×1920, 30 fps).
// Shot list and remaps: cut40.ts. Studio scenes: exploded.tsx. 2D layer: ui40.tsx.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame, useDelayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { H, W, camFromKeys, shake, smooth } from "./timeline";
import { RailWorld } from "./world";
import { StoryWorld, crashModel, splitFrame, storyFrame } from "./story";
import { ExplodeWorld, HeroWorld } from "./exploded";
import { MacroDOF } from "./overlays";
import { loadLocalFonts } from "./fonts";
import { SpeedBlur } from "./RailBuffer";
import { MACRO_END, S40, exLocal, macroCam, macroRail, railA, railB, splitMap, storyMap } from "./cut40";
import {
  BrandBug,
  Chip,
  Disclaimer40,
  DipToBlack,
  EndCard40,
  ExplodeOverlay,
  FreezeCard,
  Grade40,
  QuestionCard,
  Rewind40,
  SideBufferCallout40,
  SplitDivider,
  SplitLabels40,
  dissolveIn,
  splitClip,
} from "./ui40";

const DPR = Number(process.env.REMOTION_RB_DPR ?? 1);
const GL = { antialias: true, preserveDrawingBuffer: true } as const;
const clampO = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type V3 = [number, number, number];

/** filmic look applied to every 3D plate */
const LOOK = "contrast(1.08) saturate(0.9) brightness(1.02)";

// ---------------- 3D shots (all take the absolute output frame) ----------------
const RailShot: React.FC<{ from: number; map: (o: number) => number; fadeIn?: number }> = ({ from, map, fadeIn = 0 }) => {
  const o = useCurrentFrame() + from;
  return (
    <AbsoluteFill style={{ opacity: fadeIn ? dissolveIn(o, from, fadeIn) : 1 }}>
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={GL} camera={{ fov: 40 }}>
        <RailWorld f={map(o)} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** opening: slow macro push on the buffer pair, out of black */
const MacroShot: React.FC = () => {
  const o = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: dissolveIn(o, 0, 12), filter: "brightness(0.95) saturate(0.9)" }}>
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={GL} camera={{ fov: 34 }}>
        <RailWorld f={macroRail(o)} cam={macroCam(o)} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** closer, receding 3/4 tracking angle for the crash (reads in portrait) */
const crashCam = (o: number, shk: number) => {
  const c = camFromKeys(
    [
      // low, strongly receding 3/4 along coach A towards the joint (x≈0)
      { f: S40.crash, pos: [15.5, 1.55, 8.2], tgt: [-1.2, 1.9, 0], fov: 38 },
      { f: S40.slowmo, pos: [13.2, 1.4, 7.4], tgt: [-1.4, 2.0, 0], fov: 38, ease: "io" },
    ],
    o,
  );
  return shake(c, o, shk + 0.004);
};

/** slow-motion replay: close and slightly high on the headstocks meeting */
const slowCam = (o: number, shk: number) => {
  const c = camFromKeys(
    [
      // in line with the gap (coach ends at x≈±0.65), so no side wall hides the impact
      { f: S40.slowmo, pos: [0.55, 1.75, 4.6], tgt: [0, 1.1, 0.6], fov: 50 },
      { f: S40.override, pos: [0.35, 1.55, 3.6], tgt: [0, 1.12, 0.7], fov: 48, ease: "io" },
    ],
    o,
  );
  return shake(c, o, shk * 0.5 + 0.004);
};

const StoryShot: React.FC<{ from: number }> = ({ from }) => {
  const o = useCurrentFrame() + from;
  const F = storyMap(o);
  const st = storyFrame(F);
  const shk = crashModel(st.E, false).shake;
  const cam = o >= S40.crash && o < S40.slowmo ? crashCam(o, shk) : o >= S40.slowmo && o < S40.override ? slowCam(o, shk) : st.cam;
  const freeze = F >= 1665 && F < 1685 ? smooth((F - 1665) / 4) : 0;
  return (
    <AbsoluteFill style={{ opacity: dissolveIn(o, from, 8), filter: freeze > 0 ? `grayscale(${0.85 * freeze}) contrast(${1 + 0.12 * freeze})` : undefined }}>
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={GL} camera={{ fov: 45 }}>
        <StoryWorld E={st.E} buffers={st.buffers} cam={cam} bufScale={st.bufScale} ghost={st.ghost} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** both halves share the brake clock; tighter on the joint than the master's split */
const SplitShot: React.FC<{ from: number }> = ({ from }) => {
  const o = useCurrentFrame() + from;
  const { E } = splitFrame(splitMap(o));
  const t = smooth((o - from) / (S40.outro + 12 - from));
  const cam = { pos: [1.6 - 0.6 * t, 2.5 - 0.2 * t, 10.6 - 1.2 * t] as V3, tgt: [-0.6, 1.85, 0] as V3, fov: 38 };
  const half = (buffers: boolean) => (
    <ThreeCanvas width={W} height={H / 2} dpr={DPR} shadows gl={GL} camera={{ fov: 38 }}>
      <StoryWorld E={E} buffers={buffers} cam={shake(cam, o + (buffers ? 0 : 7), buffers ? 0.004 : crashModel(E, false).shake * 0.6 + 0.004)} />
    </ThreeCanvas>
  );
  return (
    <AbsoluteFill style={{ clipPath: splitClip(o) }}>
      <div style={{ position: "absolute", top: 0, left: 0, width: W, height: H / 2, overflow: "hidden" }}>{half(false)}</div>
      <div style={{ position: "absolute", top: H / 2, left: 0, width: W, height: H / 2, overflow: "hidden" }}>{half(true)}</div>
    </AbsoluteFill>
  );
};

const STUDIO_BG = "radial-gradient(ellipse at 50% 40%, #2c2e33 0%, #17181b 45%, #08080a 100%)";
const ExplodeShot: React.FC = () => {
  const o = useCurrentFrame() + S40.explode;
  return (
    <AbsoluteFill style={{ opacity: dissolveIn(o, S40.explode, 8), background: STUDIO_BG }}>
      {/* faint floor glow under the part */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 18% at 50% 74%, rgba(255,90,60,0.10) 0%, rgba(0,0,0,0) 100%)" }} />
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ ...GL, alpha: true }} camera={{ fov: 36 }}>
        <ExplodeWorld L={exLocal(o)} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

const HeroShot: React.FC = () => {
  const L = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #2a1214 0%, #120809 45%, #050405 100%)" }}>
      {/* red key glow behind the buffer */}
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, rgba(192,1,15,${0.28 + 0.08 * Math.sin(L / 14)}) 0%, rgba(0,0,0,0) 38%)` }} />
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ ...GL, alpha: true }} camera={{ fov: 36 }}>
        <HeroWorld L={L} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** depth of field by shot (macro shots soft at the edges, wides crisp) */
const dof40 = (o: number) => {
  if (o < MACRO_END) return 0.6;
  if (o < S40.question) {
    const f = railA(o);
    return smooth((f - 120) / 30) * smooth((470 - f) / 25);
  }
  if (o < S40.crash) return 0.6;
  if (o < S40.slowmo) return 0;
  if (o < S40.override) return 1;
  if (o < S40.rewind) return 0.2;
  if (o < S40.push) return 0;
  if (o < S40.explode + 8) return 0.3 + 0.7 * smooth((o - S40.push) / 30);
  if (o < S40.compare) return 0.35;
  if (o < S40.outro + 6) return 0;
  return 0.45;
};
const Lens: React.FC = () => <MacroDOF amount={dof40(useCurrentFrame())} />;

// ---------------- sound bed ----------------
const v = (f: number, xs: number[], ys: number[]) => interpolate(f, xs, ys, clampO);
const Sound: React.FC = () => (
  <>
    <Sequence from={MACRO_END} durationInFrames={170} name="pass-by clatter">
      <Html5Audio src={staticFile("railbuffer/train_passby_clatter.mp3")} trimBefore={36} volume={(f) => 0.85 * v(f, [0, 6, 130, 170], [0, 1, 1, 0])} />
    </Sequence>
    <Sequence durationInFrames={330} name="ambience: hook + buffer">
      <Html5Audio src={staticFile("railbuffer/train_inside_ambience.mp3")} trimBefore={300} volume={(f) => v(f, [0, 10, 140, 190, 300, 326], [0, 0.5, 0.45, 0.2, 0.2, 0])} />
    </Sequence>
    <Sequence from={S40.question - 8} durationInFrames={S40.push + 8 - (S40.question - 8)} name="ambience: what if">
      <Html5Audio
        src={staticFile("railbuffer/train_inside_ambience.mp3")}
        trimBefore={30 * 40}
        volume={(f) => {
          const o = f + S40.question - 8;
          return v(o, [302, 316, 370, 380, 440, 448, 515, 525, 580, 588, 612, 618, 648], [0, 0.18, 0.18, 0.42, 0.42, 0.08, 0.08, 0.26, 0.26, 0.03, 0.03, 0, 0]);
        }}
      />
    </Sequence>
    <Sequence from={S40.push} durationInFrames={60} name="ambience: back in the gap">
      <Html5Audio src={staticFile("railbuffer/train_inside_ambience.mp3")} trimBefore={30 * 25} volume={(f) => v(f, [0, 6, 34, 50], [0, 0.32, 0.3, 0])} />
    </Sequence>
    <Sequence from={S40.compare} durationInFrames={S40.outro + 14 - S40.compare} name="ambience: split">
      <Html5Audio src={staticFile("railbuffer/train_inside_ambience.mp3")} trimBefore={30 * 60} volume={(f) => v(f, [0, 10, 40, 60, 150, 184], [0, 0.34, 0.34, 0.16, 0.16, 0])} />
    </Sequence>
    <Html5Audio src={staticFile("railbuffer/sfx40.wav")} volume={0.92} />
  </>
);

export const RailBuffer40: React.FC = () => {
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
      {/* ===== picture ===== */}
      <AbsoluteFill style={{ filter: LOOK }}>
        <Sequence durationInFrames={MACRO_END} name="0 macro: the buffer">
          <MacroShot />
        </Sequence>
        <Sequence from={MACRO_END} durationInFrames={142 - MACRO_END} name="1 hook (speed blur)">
          <SpeedBlur hold={26} end={42}>
            <RailShot from={MACRO_END} map={railA} />
          </SpeedBlur>
        </Sequence>
        <Sequence from={142} durationInFrames={S40.question + 8 - 142} name="1–2 push-in → buffer">
          <RailShot from={142} map={railA} />
        </Sequence>
        <Sequence from={S40.question - 8} durationInFrames={S40.push + 6 - (S40.question - 8)} name="3 what if: removed, crash, slow-mo, override, rewind">
          <StoryShot from={S40.question - 8} />
        </Sequence>
        <Sequence from={S40.push} durationInFrames={S40.explode + 8 - S40.push} name="4a back in the gap">
          <RailShot from={S40.push} map={railB} fadeIn={6} />
        </Sequence>
        <Sequence from={S40.explode} durationInFrames={S40.compare + 10 - S40.explode} name="4b exploded view">
          <ExplodeShot />
        </Sequence>
        <Sequence from={S40.compare} durationInFrames={S40.outro + 12 - S40.compare} name="5 with vs without">
          <SplitShot from={S40.compare} />
        </Sequence>
        <Sequence from={S40.outro} durationInFrames={S40.end - S40.outro} name="6 hero end card">
          <HeroShot />
        </Sequence>
      </AbsoluteFill>
      <Lens />
      <Sequence durationInFrames={S40.explode + 4} name="grade: exterior">
        <Grade40 />
      </Sequence>
      <Sequence from={S40.explode + 4} durationInFrames={S40.compare + 4 - (S40.explode + 4)} name="grade: studio">
        <Grade40 studio />
      </Sequence>
      <Sequence from={S40.compare + 4} durationInFrames={S40.outro + 4 - (S40.compare + 4)} name="grade: split">
        <Grade40 />
      </Sequence>
      <Sequence from={S40.outro + 4} name="grade: end card">
        <Grade40 studio />
      </Sequence>

      {/* ===== type + graphics ===== */}
      <Sequence from={S40.callout} durationInFrames={S40.question + 4 - S40.callout} name="Side Buffer callout">
        <SideBufferCallout40 />
      </Sequence>
      <Sequence from={S40.question} durationInFrames={S40.crash + 4 - S40.question} name="question">
        <QuestionCard />
      </Sequence>
      <Sequence from={S40.slowmo} durationInFrames={S40.override - S40.slowmo} name="slow-motion chip">
        <Chip from={S40.slowmo} to={S40.override} text="SLOW MOTION" />
      </Sequence>
      <Sequence from={S40.freeze} durationInFrames={S40.rewind + 4 - S40.freeze} name="freeze verdict">
        <FreezeCard />
      </Sequence>
      <Sequence from={S40.rewind} durationInFrames={S40.push - S40.rewind} name="rewind">
        <Rewind40 />
      </Sequence>
      <Sequence from={S40.explode} durationInFrames={S40.compare + 6 - S40.explode} name="exploded labels">
        <ExplodeOverlay />
      </Sequence>
      <Sequence from={S40.compare} durationInFrames={S40.outro + 8 - S40.compare} name="split labels">
        <SplitDivider />
        <SplitLabels40 />
      </Sequence>
      <DipToBlack at={S40.outro + 6} len={14} />
      <Sequence from={S40.outro} name="end card">
        <EndCard40 />
      </Sequence>
      <BrandBug />
      <Disclaimer40 />

      <Sound />
    </AbsoluteFill>
  );
};
