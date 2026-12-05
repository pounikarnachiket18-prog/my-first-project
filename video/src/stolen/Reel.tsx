/**
 * JUST KNOW IT — "Phone chori ho gaya? Ye 3 kaam karo."
 * 1080×1920 · 30 fps motion-graphics reel. Timing: timeline.json
 * (scripts/stolen_timeline.py). Audio: public/stolen/sfx.wav (generated) and,
 * once recorded, public/stolen/vo.mp3.
 */
import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { BEATS, TIMELINE, beat, clamp, cue, easeOut, useT } from "./lib";
import { Background, Captions, LogoBug, StepTracker, useFonts } from "./ui";
import { BrickScene, HookScene, InsideScene, OutroScene, PoliceScene, PortalScene, SimScene, TipScene, TraceScene, UnblockScene } from "./scenes";

const SCENES: Record<string, React.FC<{ t: number }>> = {
  hook: HookScene,
  brick: BrickScene,
  s1: SimScene,
  s2: PoliceScene,
  s3: PortalScene,
  inside: InsideScene,
  trace: TraceScene,
  unblock: UnblockScene,
  tip: TipScene,
  outro: OutroScene,
};

const STEP_OF: Record<string, number> = { s1: 1, s2: 2, s3: 3, inside: 3, trace: 3, unblock: 3 };

/** Scene with a quick push-in / push-out transition around its beat. */
const SceneSlot: React.FC<{ id: string; t: number }> = ({ id, t }) => {
  const b = beat(id);
  const i = BEATS.indexOf(b);
  const from = i === 0 ? 0 : b.start - 0.12;
  const to = i === BEATS.length - 1 ? Infinity : BEATS[i + 1].start - 0.05;
  if (t < from - 0.01 || t > to + 0.22) return null;
  const inA = i === 0 ? 1 : easeOut((t - from) / 0.28);
  const outA = clamp((t - to) / 0.22);
  const S = SCENES[id];
  return (
    <AbsoluteFill style={{ opacity: inA * (1 - outA), transform: `scale(${(1.04 - 0.04 * inA) * (1 - 0.05 * outA)})`, filter: outA > 0 ? `blur(${outA * 8}px)` : undefined }}>
      <S t={t - b.start} />
    </AbsoluteFill>
  );
};

export const StolenReel: React.FC<{ vo?: boolean }> = ({ vo = TIMELINE.hasVO }) => {
  useFonts();
  const t = useT();
  const cur = [...BEATS].reverse().find((b) => t >= b.start - 0.12) ?? BEATS[0];
  const step = STEP_OF[cur.id] ?? 0;
  const stepA = step ? clamp((t - beat("s1").start) / 0.3) * (1 - clamp((t - (beat("tip").start - 0.1)) / 0.25)) : 0;
  const hook = beat("hook");
  const alarm = t > cue("hook", "chori") + 0.3 && t < hook.end ? 0.6 + 0.4 * Math.sin(t * 12) : 0;
  const endCard = t > cue("outro", "JUST") - 0.2;
  return (
    <AbsoluteFill style={{ background: "#09090b" }}>
      <Background alarm={alarm} />
      {BEATS.map((b) => (
        <SceneSlot key={b.id} id={b.id} t={t} />
      ))}
      <StepTracker active={step || 3} a={stepA} />
      <Captions />
      {!endCard ? <LogoBug /> : null}
      <Audio src={staticFile("stolen/sfx.wav")} volume={vo ? 0.55 : 0.9} />
      {vo ? <Audio src={staticFile("stolen/vo.mp3")} /> : null}
    </AbsoluteFill>
  );
};
