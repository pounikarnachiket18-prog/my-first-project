// 56-second cut of the side-buffer explainer (1080×1920, 30 fps).
// Cold-open hook on the buffer → the 40 s cut replayed through a time-warp
// (cut60.ts) → "now you know" → JUST KNOW IT end card.
import React from "react";
import { AbsoluteFill, Freeze, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { H, W, smooth } from "./timeline";
import { RailWorld } from "./world";
import { HeroWorld, heroComp } from "./exploded";
import { MacroDOF } from "./overlays";
import { Picture40, useFontsReady } from "./RailBuffer40";
import { D60, HOOK60, S60, hookRail, warp60, unwarp60 } from "./cut60";
import { DipToBlack, EndCard40, Grade40 } from "./ui40";
import { CHAPTERS, CH_LEN, ChapterMarker, Disclaimer60, FlashCut, HookGrade, HookOverlay, Letterbox, Takeaway, hookCam } from "./ui60";

const DPR = Number(process.env.REMOTION_RB_DPR ?? 1);
const GL = { antialias: true, preserveDrawingBuffer: true } as const;
const LOOK = "contrast(1.08) saturate(0.9) brightness(1.02)";
const clampO = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---------------- cold open ----------------
const HookShot: React.FC = () => {
  const h = useCurrentFrame();
  const fadeIn = smooth((h - 2) / 16);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeIn, filter: `${LOOK} brightness(0.94) saturate(0.86)` }}>
        <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={GL} camera={{ fov: 34 }}>
          <RailWorld f={hookRail(h)} cam={hookCam(h)} />
        </ThreeCanvas>
      </AbsoluteFill>
      {/* macro lens: soft edges, opening up as the camera pulls out */}
      <MacroDOF amount={0.6 - 0.45 * smooth((h - 118) / 50)} />
      <Grade40 />
      <HookGrade />
      <HookOverlay />
    </AbsoluteFill>
  );
};

// ---------------- the 40 s cut, time-warped ----------------
const Warped: React.FC = () => {
  const f = useCurrentFrame();
  if (f < HOOK60 || f >= S60.takeaway) return null;
  return (
    <Freeze frame={warp60(f)}>
      <Picture40 />
    </Freeze>
  );
};

// ---------------- takeaway + end card (one continuous hero shot) ----------------
const HERO_LEN = D60 - S60.takeaway;
const END_L = S60.endcard - S60.takeaway;
const HeroShot60: React.FC = () => {
  const L = useCurrentFrame();
  const comp = Math.max(heroComp(L), heroComp(L - END_L));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #2a1214 0%, #120809 45%, #050405 100%)", filter: LOOK }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, rgba(192,1,15,${0.26 + 0.08 * Math.sin(L / 14)}) 0%, rgba(0,0,0,0) 38%)` }} />
      <ThreeCanvas width={W} height={H} dpr={DPR} shadows gl={{ ...GL, alpha: true }} camera={{ fov: 36 }}>
        <HeroWorld L={L} len={HERO_LEN} comp={comp} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// ---------------- sound ----------------
const v = (f: number, xs: number[], ys: number[]) => interpolate(f, xs, ys, clampO);
const AMB = "railbuffer/train_inside_ambience.mp3";
const Sound60: React.FC = () => {
  const q = unwarp60(302);
  const push = unwarp60(640);
  const split = S60.compare;
  const splitLen = S60.takeaway + 16 - split;
  return (
    <>
      <Sequence durationInFrames={HOOK60 + 6} name="hook: distant ambience">
        <Html5Audio src={staticFile(AMB)} trimBefore={30 * 12} volume={(f) => v(f, [0, 20, 150, HOOK60, HOOK60 + 6], [0, 0.1, 0.12, 0.05, 0])} />
      </Sequence>
      <Sequence from={HOOK60} durationInFrames={170} name="pass-by clatter">
        <Html5Audio src={staticFile("railbuffer/train_passby_clatter.mp3")} trimBefore={36} volume={(f) => 0.85 * v(f, [0, 3, 130, 170], [0, 1, 1, 0])} />
      </Sequence>
      <Sequence from={HOOK60} durationInFrames={330} name="ambience: train + buffer">
        <Html5Audio src={staticFile(AMB)} trimBefore={300} volume={(f) => v(f, [0, 10, 140, 190, 300, 326], [0, 0.5, 0.45, 0.2, 0.2, 0])} />
      </Sequence>
      <Sequence from={q} durationInFrames={346} name="ambience: what if">
        <Html5Audio
          src={staticFile(AMB)}
          trimBefore={30 * 40}
          volume={(f) => {
            const o = f + 302;
            return v(o, [302, 316, 370, 380, 440, 448, 515, 525, 580, 588, 612, 618, 648], [0, 0.18, 0.18, 0.42, 0.42, 0.08, 0.08, 0.26, 0.26, 0.03, 0.03, 0, 0]);
          }}
        />
      </Sequence>
      <Sequence from={push} durationInFrames={60} name="ambience: back in the gap">
        <Html5Audio src={staticFile(AMB)} trimBefore={30 * 25} volume={(f) => v(f, [0, 6, 34, 50], [0, 0.32, 0.3, 0])} />
      </Sequence>
      <Sequence from={split} durationInFrames={splitLen} name="ambience: split">
        <Html5Audio src={staticFile(AMB)} trimBefore={30 * 60} volume={(f) => v(f, [0, 12, 54, 80, splitLen - 30, splitLen], [0, 0.34, 0.34, 0.16, 0.16, 0])} />
      </Sequence>
      <Html5Audio src={staticFile("railbuffer/sfx60.wav")} volume={0.92} />
    </>
  );
};

export const RailBuffer60: React.FC = () => {
  const ready = useFontsReady();
  if (!ready) return null;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={HOOK60 + 1} name="0 cold open: the buffer">
        <HookShot />
      </Sequence>
      <Warped />
      <Sequence from={S60.takeaway - 2} name="hero: takeaway + end card">
        <HeroShot60 />
        <Grade40 studio />
        <Sequence from={2} durationInFrames={END_L + 4} name="now you know">
          <Takeaway />
        </Sequence>
        <Sequence from={END_L + 2} name="end card">
          <EndCard40 />
          <Disclaimer60 />
        </Sequence>
      </Sequence>

      {/* chapter markers over the replayed cut */}
      {CHAPTERS.map((c) => (
        <Sequence key={c.n} from={Math.round(c.at)} durationInFrames={CH_LEN} name={`chapter ${c.n}`}>
          <ChapterMarker n={c.n} en={c.en} hi={c.hi} />
        </Sequence>
      ))}
      <Letterbox />
      <FlashCut at={HOOK60} len={12} />
      <DipToBlack at={S60.takeaway} len={18} />
      <Sound60 />
    </AbsoluteFill>
  );
};
