// v5 = shot-for-shot remake of the reference (same shots, angles, timing, look), machine in JCB yellow.
// Overlay layer copies the reference: one capitalised word at a time in the centre, and the two on-screen
// instructions on the start button (in English instead of Chinese).  Plus the small Just KnowIt logo and a
// short "not training" line at the very end.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { usePoppins } from "./KineticJcb";
import { Watermark } from "./JcbDocV2";
import captions from "../../public/jcb5/captions.json";

const FPS = 30;
const LAST_SHOT = 3177; // frames_v5 f_00000 .. f_03177 (105.93 s, the reference length)
const FILM = (LAST_SHOT + 1) / FPS;
const DISC = 3.5;
export const V5_FRAMES = LAST_SHOT + 1 + Math.round(DISC * FPS);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Word = { w: string; a: number; b: number };
const WORDS = captions as Word[];

const Caption: React.FC<{ t: number }> = ({ t }) => {
  const w = WORDS.find((x) => t >= x.a && t < x.b);
  if (!w) return null;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: "Poppins", fontWeight: 700, fontSize: 30, color: "#fff", letterSpacing: 0.5,
          textShadow: "0 0 3px #000, 0 0 3px #000, 0 2px 6px rgba(0,0,0,0.8)",
        }}
      >
        {w.w}
      </div>
    </AbsoluteFill>
  );
};

// the reference's start-button instructions (先按一下 / 再长按3-5秒), in English
const STEPS: Array<[number, number, string]> = [
  [30.55, 32.65, "Press once"],
  [33.45, 35.35, "Then hold 3–5 sec"],
];
const StepText: React.FC<{ t: number }> = ({ t }) => {
  const s = STEPS.find(([a, b]) => t >= a && t < b);
  if (!s) return null;
  const o = interpolate(t, [s[0], s[0] + 0.12, s[1] - 0.12, s[1]], [0, 1, 1, 0], clamp);
  return (
    <div
      style={{
        position: "absolute", left: 0, right: 0, top: 790, textAlign: "center", opacity: o,
        fontFamily: "Poppins", fontWeight: 600, fontSize: 84, color: "#fff",
        textShadow: "0 0 4px #000, 0 0 8px rgba(0,0,0,0.85), 0 4px 14px rgba(0,0,0,0.6)",
      }}
    >
      {s[2]}
    </div>
  );
};

const Disclaimer: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(t, [FILM, FILM + 0.3, FILM + DISC - 0.4, FILM + DISC], [0, 1, 1, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill style={{ opacity: o, background: "#0d0e10", alignItems: "center", justifyContent: "center", padding: 110 }}>
      <Img src={staticFile("jcb/logo_white.png")} style={{ width: 230, marginBottom: 54 }} />
      <div style={{ fontFamily: "Poppins", fontWeight: 700, fontSize: 52, color: "#fff", textAlign: "center", lineHeight: 1.2 }}>
        This video is an introduction, not training.
      </div>
      <div style={{ fontFamily: "Poppins", fontWeight: 500, fontSize: 28, color: "#b9bcc3", textAlign: "center", lineHeight: 1.45, marginTop: 30 }}>
        Operate heavy machinery only after certified training, under supervision, following your machine's JCB operator's manual.
        Shown: ISO control pattern. Control colours are a teaching aid.
      </div>
    </AbsoluteFill>
  );
};

export const JcbDocV5: React.FC = () => {
  usePoppins();
  const frame = useCurrentFrame();
  const { width: size } = useVideoConfig();
  const t = frame / FPS;
  const fi = Math.min(frame, LAST_SHOT);
  const covered = t >= FILM + 0.31;
  const pad = String(fi).padStart(5, "0");
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {covered ? null : (
        <>
          <Img src={staticFile(`jcb5/frames/f_${pad}.jpg`)} style={{ width: size, height: size }} />
          <Caption t={t} />
          <StepText t={t} />
          <Watermark size={size} o={1} />
        </>
      )}
      <Disclaimer t={t} />
    </AbsoluteFill>
  );
};
